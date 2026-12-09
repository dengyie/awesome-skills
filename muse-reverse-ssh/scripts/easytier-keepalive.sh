#!/bin/sh
# easytier-keepalive.sh — EasyTier mesh node keepalive (fleet-loop v2).
#
# Supervises easytier-core (no-tun mesh node) and komari-agent on a box with
# no systemd (PID1 is sshd, proot sandbox, Docker VM, etc.). Shell + curl +
# GNU date only — no python3 required.
#
# Setup:
#   1. Copy this file somewhere durable, e.g. /root/fleet/fleet-loop.sh
#      (on an ephemeral box: on the persistent volume, next to the binaries).
#   2. Replace every ALL_CAPS placeholder below (paths, hub address, node UUID).
#   3. chmod +x, then run:  nohup ./easytier-keepalive.sh >> fleet.log 2>&1 &
#      and hook it into start-all.sh so a container/platform restart relaunches it.
#
# Why this is v2 — process-alive checks alone are NOT enough (production
# lesson, 2026-12-10, LinuxDO-VM 10.144.144.98): easytier-core (pid 357) and
# komari-agent (pid 392) both stayed alive while the mesh data plane stalled
# — peer visible, rx/tx 0 B, SOCKS5 dead, Komari sampling stopped — and the
# old pgrep-only loop saw nothing wrong, so nothing ever recovered. This loop
# therefore probes the data plane end to end every round, in addition to
# checking that the processes exist:
#   * easytier: curl the hub through the node's own SOCKS5 proxy
#     (socks5h://127.0.0.1:11080). Unreachable 3 rounds in a row -> the data
#     plane is stalled -> restart easytier-core (the loop restarts it).
#   * komari: hub reachable but this node's latest sample (hub
#     /api/recent/<UUID>, field updated_at) older than STALE_S -> its
#     WebSocket is dead -> restart komari-agent.
#   * Fresh processes get a grace period (easytier 120s, komari 300s) so a
#     normal (re)connect is never mistaken for a stall; after an easytier
#     restart there is a 12-round cooldown before another data-plane restart,
#     so the loop cannot flap a node that is still warming up.
#
# Two more production lessons baked in:
#   * Komari reports its basic-info once, at agent start. If it starts
#     before the SOCKS5 path to the hub is warm, basic-info fails and the
#     hub never advances that session's updated_at even though metrics flow.
#     So komari is only started after a real SOCKS5 probe to the hub returns
#     an HTTP response, and it is bounced after every easytier (re)start.
#   * Never `pkill -f` / `kill $(pgrep -f ...)` on these boxes: on a proot
#     sandbox the platform SSH wraps every session in a proot whose cmdline
#     embeds the full command text, so a pattern kill matches stale wrappers
#     and can kill your own session. This script kills exact PIDs only,
#     re-verified with `ps` just before the kill.
#
# Single-instance guard: atomic mkdir lock, same rule as the reverse-ssh
# keepalive — no flock (fd inheritance), no age-based reclaim (a healthy
# daemon's lock is always old; age-steal turns a second start into two
# instances fighting). Stale means dead PID / cmdline mismatch only.
FLEET=/root/fleet                    # <-- durable dir holding bin/, config, logs
BIN=$FLEET/bin                       # <-- easytier-core, komari-agent live here
LOG=$FLEET/fleet.log
HUB=http://10.144.144.2:25774        # <-- Komari hub reachable over the mesh
UUID=00000000-0000-0000-0000-000000000000  # <-- this node's Komari client UUID
SOCKS5_PORT=11080                    # <-- easytier SOCKS5 listener (127.0.0.1)
RPC_PORT=15888                       # <-- easytier --rpc-portal (127.0.0.1)
KOMARI_ENV=$FLEET/komari-agent.env   # <-- komari env file (600); empty/absent = no env
# Consecutive hub-unreachable rounds before restarting easytier (3 x 10s).
FAIL_MAX=3
# Rounds to wait after an easytier restart before another dataplane restart.
COOLDOWN_ROUNDS=12
# Komari sample older than this is treated as stale.
STALE_S=180

LOCKDIR=$FLEET/.easytier-keepalive.lockdir
PIDFILE=$FLEET/easytier-keepalive.pid

log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

# --- single-instance guard (mkdir atomic lock, no age-steal) ---
if ! mkdir "$LOCKDIR" 2>/dev/null; then
  holder=$(cat "$PIDFILE" 2>/dev/null)
  if [ -n "$holder" ] && [ -d "/proc/$holder" ] \
     && tr '\0' ' ' < "/proc/$holder/cmdline" 2>/dev/null | grep -q "easytier-keepalive"; then
    echo "another easytier-keepalive (pid $holder) is running, exiting quietly"
    exit 0
  fi
  log "stale easytier-keepalive lock (pid ${holder:-unknown}), reclaiming"
  rm -rf "$LOCKDIR"
  mkdir "$LOCKDIR" 2>/dev/null || { echo "cannot acquire lock, exiting"; exit 1; }
fi
echo $$ > "$PIDFILE"
trap 'read -r _p _ < "$LOCKDIR/info" 2>/dev/null; [ "$_p" = "$$" ] && rm -rf "$LOCKDIR"' EXIT
echo "$$ $(date +%s)" > "$LOCKDIR/info"

rotate() {
  for f in "$LOG" "$FLEET/easytier.log" "$FLEET/komari.log"; do
    if [ -f "$f" ] && [ "$(wc -c < "$f")" -gt 5242880 ]; then
      tail -c 1048576 "$f" > "$f.tmp" && mv "$f.tmp" "$f"
    fi
  done
}

pid_etimes() { # seconds since process start, 0 if not running
  ps -o etimes= -p "$1" 2>/dev/null | tr -d ' ' | grep -E '^[0-9]+$' || echo 0
}

ensure_easytier() {
  if ! pgrep -x easytier-core >/dev/null 2>&1; then
    log "easytier down, starting"
    nohup "$BIN/easytier-core" -c "$FLEET/config.toml" --rpc-portal "127.0.0.1:$RPC_PORT" --console-log-level warn >> "$FLEET/easytier.log" 2>&1 &
  fi
}

hub_reachable() {
  curl -s --max-time 5 -x "socks5h://127.0.0.1:$SOCKS5_PORT" "$HUB/api/nodes" >/dev/null 2>&1
}

ensure_komari() {
  if ! pgrep -x komari-agent >/dev/null 2>&1; then
    if hub_reachable; then
      log "komari down, hub reachable, starting"
      if [ -f "$KOMARI_ENV" ]; then
        set -a; . "$KOMARI_ENV"; set +a
      fi
      nohup "$BIN/komari-agent" >> "$FLEET/komari.log" 2>&1 &
    else
      log "komari down, hub not reachable yet, waiting"
    fi
  fi
}

# Age (seconds) of this node's latest Komari sample, read from the hub
# through the mesh SOCKS5 path. -1 on fetch/parse failure.
komari_age_s() {
  ts=$(curl -s --max-time 5 -x "socks5h://127.0.0.1:$SOCKS5_PORT" \
    "$HUB/api/recent/$UUID" 2>/dev/null \
    | grep -o '"updated_at":"[^"]*"' | tail -1 | cut -d'"' -f4)
  [ -z "$ts" ] && { echo -1; return; }
  now=$(date +%s)
  t=$(date -d "$ts" +%s 2>/dev/null) || { echo -1; return; }
  echo $((now - t))
}

# Data-plane health: hub reachable through SOCKS5 = mesh path alive.
# Hub unreachable 3 rounds in a row -> easytier data plane is stalled,
# restart easytier-core (loop restarts it). Hub reachable but our own
# sample stale -> komari-agent's WS is dead, restart komari-agent.
# Fresh processes get a grace period so a normal (re)connect is not
# mistaken for a stall.
check_dataplane() {
  if [ "$COOLDOWN" -gt 0 ]; then
    COOLDOWN=$((COOLDOWN - 1))
    return
  fi
  if hub_reachable; then
    FAIL=0
    kpid=$(pgrep -x komari-agent | head -1)
    if [ -n "$kpid" ] && [ "$(pid_etimes "$kpid")" -gt 300 ]; then
      age=$(komari_age_s)
      if [ "$age" = "-1" ] || [ "$age" -gt "$STALE_S" ]; then
        log "komari stale (age=${age}s), restarting komari-agent"
        kill "$kpid" 2>/dev/null
      fi
    fi
  else
    FAIL=$((FAIL + 1))
    if [ "$FAIL" -ge "$FAIL_MAX" ]; then
      epid=$(pgrep -x easytier-core | head -1)
      if [ -n "$epid" ] && [ "$(pid_etimes "$epid")" -gt 120 ]; then
        log "easytier data-plane stalled (hub unreachable ${FAIL} rounds), restarting easytier-core"
        kill "$epid" 2>/dev/null
      else
        log "easytier data-plane stalled but easytier too fresh to restart, waiting"
      fi
      FAIL=0
      COOLDOWN=$COOLDOWN_ROUNDS
    fi
  fi
}

log "easytier-keepalive v2 started pid=$$"
FAIL=0
COOLDOWN=0
while true; do
  ensure_easytier
  ensure_komari
  check_dataplane
  rotate
  sleep 10
done
