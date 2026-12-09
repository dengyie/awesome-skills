#!/bin/bash
# restore-after-replacement.sh — rebuild everything that lives on the
# ephemeral overlay (/) from persistent copies under /home/hatch.
#
# Why this exists (production lesson, 2026-12-10, muse-vm2 10.144.144.82):
# the platform replaced the overlay root filesystem WITHOUT rebooting the
# machine (boot still the old one, hatch-execd restarted, hatch-ca-trust
# ran) and wiped /etc/systemd/system, /etc/ssh/sshd_config.d, the sshd host
# keys, /root/.ssh/authorized_keys and /usr/sbin/sshd in one stroke. The
# keepalive loop, the Komari agent and sshd all died together — and the
# loop could not heal itself, because the loop's own unit file was gone too.
# A reboot is NOT the only wipe event. On overlay/ephemeral machines,
# assume /etc can disappear at any time and keep a one-command rebuild.
#
# Layout (all under the persistent home; NOTHING here lives on /):
#   $WATCH_DIR/persist-backup/   — copies of every /etc file the node needs:
#                                  authorized_keys, sshd drop-in, ssh host
#                                  keys (all three), systemd unit files
#   $WATCH_DIR/deb-cache/        — offline .debs for openssh-server
#                                  (apt main lists may not be reachable)
#   $WATCH_DIR/restore-after-replacement.sh — this script
#
# Usage (as root):
#   bash restore-after-replacement.sh snapshot   # refresh persist-backup
#                                                  # from live /etc (run
#                                                  # after any /etc change)
#   bash restore-after-replacement.sh restore    # idempotent rebuild; safe
#                                                  # to run on a healthy
#                                                  # machine (fills gaps only)
#   bash restore-after-replacement.sh            # same as restore
#
# Honest gap: this platform has no user-level boot hook, so nothing runs
# this script automatically after a replacement — sshd is down at that
# point and nobody can SSH in to trigger it either. Say that plainly in
# the runbook instead of inventing a trigger: recovery waits for the next
# operator session (or an external supervisor that can reach the box by
# another path). Do NOT claim the node self-recovers from a replacement.
set -u
export TZ=Asia/Shanghai  # <-- log timezone; unify it everywhere or timestamps mislead

WATCH_DIR=/home/hatch/.easytier-watch   # <-- persistent state dir
PB="$WATCH_DIR/persist-backup"
DEB_CACHE="$WATCH_DIR/deb-cache"
# Space-separated service names this node runs (sshd first: the restore
# itself may need it, and the mesh loop re-adds port-forwards on its
# first healthy round, so start the loop before the agent).
SERVICES="ssh easytier-watch komari-agent"  # <-- adjust per node
# sshd drop-in filename (key-only mesh access lives here, not in the
# main sshd_config which the platform may overwrite).
SSH_DROPIN="60-mesh.conf"  # <-- adjust per node

log() { echo "[restore] $*"; }

snapshot() {
  mkdir -p "$PB"
  [ -f /root/.ssh/authorized_keys ] && install -m 600 /root/.ssh/authorized_keys "$PB/authorized_keys"
  [ -f "/etc/ssh/sshd_config.d/$SSH_DROPIN" ] && install -m 644 "/etc/ssh/sshd_config.d/$SSH_DROPIN" "$PB/$SSH_DROPIN"
  # Host keys: back them up BEFORE the first replacement, or every
  # rebuild mints fresh keys and the fingerprint changes (every client
  # must then update known_hosts). Restoring the same keys keeps the
  # fingerprint stable across replacements.
  for k in /etc/ssh/ssh_host_*_key; do
    [ -f "$k" ] && install -m 600 "$k" "$PB/"
    [ -f "$k.pub" ] && install -m 644 "$k.pub" "$PB/"
  done
  for u in $SERVICES; do
    case "$u" in
      ssh) continue ;;  # ssh.service ships with the OS; nothing to back up
    esac
    [ -f "/etc/systemd/system/$u.service" ] && install -m 644 "/etc/systemd/system/$u.service" "$PB/$u.service"
  done
  log "snapshot done: $(ls "$PB" | tr '\n' ' ')"
}

restore() {
  # 1. sshd binary (offline deb cache — apt main lists may not be reachable
  #    right after a replacement, and the platform's own reconciliation
  #    may hold the dpkg lock for minutes; the cache avoids both).
  if [ ! -x /usr/sbin/sshd ]; then
    if ls "$DEB_CACHE"/openssh-*.deb >/dev/null 2>&1; then
      log "sshd missing, installing from deb cache"
      DEBIAN_FRONTEND=noninteractive dpkg --force-confdef --force-confold \
        -i "$DEB_CACHE"/openssh-*.deb || true
    else
      log "sshd missing and no deb cache at $DEB_CACHE — install openssh-server by hand"
    fi
  fi

  # 2. ssh host keys (only if missing: restoring over live keys would
  #    change the fingerprint under running sessions), drop-in, root keys.
  if [ -f "$PB/ssh_host_ed25519_key" ] && [ ! -f /etc/ssh/ssh_host_ed25519_key ]; then
    log "restoring ssh host keys"
    install -m 600 "$PB"/ssh_host_*_key /etc/ssh/ 2>/dev/null || true
    install -m 644 "$PB"/ssh_host_*_key.pub /etc/ssh/ 2>/dev/null || true
  fi
  [ -f "$PB/$SSH_DROPIN" ] && install -m 644 "$PB/$SSH_DROPIN" "/etc/ssh/sshd_config.d/$SSH_DROPIN"
  install -d -m 700 /root/.ssh
  [ -f "$PB/authorized_keys" ] && install -m 600 "$PB/authorized_keys" /root/.ssh/authorized_keys

  # 3. systemd units for the watch loop and the agent (ssh.service ships
  #    with the OS; the custom units are the ones that live on the overlay).
  for u in $SERVICES; do
    case "$u" in
      ssh) continue ;;
    esac
    [ -f "$PB/$u.service" ] && install -m 644 "$PB/$u.service" "/etc/systemd/system/$u.service"
  done
  systemctl daemon-reload

  # 4. start services (ssh first, then the loop which heals easytier
  #    itself, then the agent; the loop re-adds port-forwards on its
  #    first healthy round).
  mkdir -p /run/sshd
  for u in $SERVICES; do
    systemctl enable --now "$u.service" || systemctl enable --now "$u" || true
  done

  log "done: $(systemctl is-active $SERVICES 2>&1 | tr '\n' ' ')"
  log "watch status refreshes within ~60s: $WATCH_DIR/status.json"
}

case "${1:-restore}" in
  snapshot) snapshot ;;
  restore) restore ;;
  *) echo "usage: $0 [snapshot|restore]" >&2; exit 2 ;;
esac
