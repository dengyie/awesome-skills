# Muse Reverse SSH

Use `muse-reverse-ssh` when a machine without a public IP (cloud VM, container, home server) must be SSH-reachable from the internet, and its network cannot accept inbound connections.

A reverse tunnel makes the inner machine dial out to a VPS; the VPS listens on a public port and forwards it back to the inner machine's sshd. No inbound firewall rules are needed on the inner network, and the inner machine needs no public IP.

If you are still choosing among skills, use the [Skill Matrix](skill-matrix.md). For installation only, use the [Quickstart](quickstart.md).

## Best Fit

Use this skill when you need to:

- ssh into a cloud VM, container, or home machine that has no public IP
- keep the tunnel alive across network blips with automatic reconnect
- diagnose a reverse tunnel that connects but forwards nowhere, or a forwarded port that is not publicly reachable
- separate the tunnel credential from the operator login credential cleanly

Do not use it when the machine already has a public IP (run sshd directly with firewall rules), when you need HTTPS or browser access to inner services (consider Cloudflare Tunnel or an nginx reverse proxy on the VPS), or when only your own devices need access with no public exposure (consider Tailscale or WireGuard).

## Safety Boundaries

- The forwarded port is public: anyone on the internet can attempt SSH. Key-only auth (`PasswordAuthentication no`) is mandatory, and source-IP firewall restrictions are strongly recommended.
- `GatewayPorts yes` on the VPS is global; prefer `clientspecified` or firewall scoping.
- Never commit either private key to a repo, doc, or chat; reference paths only.
- `StrictHostKeyChecking=no` is acceptable for the tunnel leg when the VPS is frequently reimaged, never for the operator access leg.

## Workflow

1. Preflight both machines: confirm the VPS port is free and `GatewayPorts` state; confirm sshd listens on the inner machine.
2. On the VPS: create the tunnel user, install the tunnel public key, set `GatewayPorts yes`, reload sshd, open the port in the firewall.
3. On the inner machine: install openssh-server, create the login user, install the access public key, harden sshd (`PermitRootLogin prohibit-password`, `PasswordAuthentication no`), place the tunnel private key at mode `600`.
4. Install `scripts/reverse-ssh-keepalive.sh`, replace the placeholders, start it with `nohup`.
5. If the box also joins the EasyTier mesh, install `scripts/easytier-keepalive.sh` the same way and hook it into `start-all.sh`. It is a separate loop from the tunnel keepalive: every 10 s it checks the processes *and* probes the data plane end to end — `curl` the hub through the node's own SOCKS5 proxy, 3 consecutive failures → restart `easytier-core`; hub reachable but the node's Komari sample older than 180 s → restart `komari-agent`. A `pgrep`-only loop is blind to the real failure (2026-12-10: both processes alive, peer visible, rx/tx 0 B, SOCKS5 dead, sampling stopped). Fresh processes get a grace period and a post-restart cooldown so the loop never flaps a warming-up node; Komari only starts after a SOCKS5 probe to the hub returns HTTP, and is bounced after every `easytier` restart. The v3 loop (2026-12-10) tightens the verdicts: the hub probe is the only data-plane verdict (a third-party banner is auxiliary only), a hub counts only when `p2p` and moving bytes, port-forward rules are re-applied check-then-add and judged by re-listing, and every round writes an atomic `status.json`. See `SKILL.md` § The Muse Keepalive Pattern — the standing pattern every fleet keepalive follows.
6. Add boot persistence: install `scripts/reverse-ssh-boot.service` (or a `@reboot` cron entry) so the tunnel survives machine reboots — `nohup` alone does not. Remember `Environment=HOME=...` when the unit runs as a different user.
7. Verify from a third machine through the public endpoint; kill the tunnel ssh once and confirm it reconnects and the endpoint works again; then reboot the inner machine and confirm everything recovers without manual intervention.

## Boot Persistence

The keepalive script from step 4 only survives network drops. A machine reboot kills it silently — `nohup ... &` does not persist across boots, and without autostart the tunnel stays down after every reboot with no alert. This is the most common reason a tunnel "just stops working" days later. Do not skip this section. Protect three layers:

**Layer 1 — process supervision.** If the ssh tunnel itself drops while the machine stays up, the keepalive script (or `autossh -M 0` as an alternative) restarts it. This is step 4.

**Layer 2 — boot autostart.** For machines whose disk survives reboots, register the keepalive to start at boot:

- **systemd** (most Linux servers/VPS): copy `muse-reverse-ssh/scripts/reverse-ssh-boot.service` to `/etc/systemd/system/`, replace `OPERATOR_USER` and the `HOME` path, then `sudo systemctl daemon-reload && sudo systemctl enable --now reverse-ssh-boot.service`.
- **No systemd**: a `@reboot` cron entry (`@reboot /home/<USER>/.reverse-ssh/reverse-ssh-keepalive.sh`), an executable `/etc/rc.local`, a macOS `launchd` plist with `RunAtLoad`, or a Windows Task Scheduler "At startup" task.

Watch out for:

- `HOME` must point at the home holding the script, keys, and state dir. A unit running as root gets `HOME=/root` by default, which silently breaks every `$HOME`-relative path in the keepalive script. Set `Environment=HOME=...` explicitly in the unit.
- The keepalive's atomic `mkdir` single-instance lock makes boot restarts safe: a directory lock cannot be inherited by orphaned children, and stale locks are reclaimed, so a fresh instance after an unclean shutdown takes over cleanly instead of exiting as "another instance running".

**Layer 3 — ephemeral machines.** Containers, reset-on-boot VMs, and spot instances wipe the root filesystem on reboot: no unit file, no cron entry, no installed package survives. Boot autostart cannot work there because there is nothing durable left to trigger it. Worse, the wipe does not even need a reboot: on 2026-12-10 the platform replaced a node's overlay while the machine stayed up, wiping `/etc` and every daemon in one stroke — the keepalive loop could not heal itself because its own unit file was gone. Instead:

- Keep a single **idempotent restore script on the persistent disk** — one script that reinstalls packages, recreates users/keys, and restarts the keepalive, safe to run repeatedly. Template: `scripts/restore-after-replacement.sh` (`snapshot` refreshes the backup from live `/etc`; `restore` rebuilds). Keep a `persist-backup/` directory on the persistent disk with copies of every `/etc` file the node needs, **including all ssh host keys** — restoring the same keys keeps the fingerprint stable across replacements. State the honest gap in the runbook: with no user-level boot hook, nothing runs the restore automatically after a replacement, and sshd is down so nobody can SSH in to trigger it — recovery waits for the next operator session.
- Run a **two-tier watchdog**: a zero-cost resident loop on the machine (`scripts/health-watch-loop.sh`, ~every 60–90s) runs the checks, self-heals, and writes a JSON status file; an **external supervisor** polls sparsely (5 min is a calm default; production runs 2.5 min after repeated loop deaths on a churny platform) only to verify the loop process is alive — pidfile *and* `/proc/<pid>/cmdline`, never `kill -0` alone — relaunch it detached if dead, and read the status file. If the loop dies, downtime is bounded by supervisor interval + restore time; if a service dies, the loop catches it in ~1 min. This split matters most when the supervisor is an LLM/agent-driven scheduled task: a 1-minute agent poll burned ~7% of a weekly free quota on an idle machine in production (≈26M input tokens/day measured), while the resident loop does the same checks for free (5-minute supervisor ≈ 1/5 the usage, 2.5-minute ≈ 2/5). After relaunching the loop, the supervisor must *not* run the check script itself — the loop checks on start; just wait for the status file to refresh. Healthy means silent: report only degraded/failed states.
- Add **VPS-side detection**: the VPS is usually a normal persistent machine, so a tiny check there (`ss -tlnp | grep <REMOTE_PORT>`) notices the forwarded port disappearing before any human does.

## Verification

- `ssh -p <REMOTE_PORT> -i access-key.pem <INNER_USER>@<VPS_IP>` reaches the inner machine.
- For a mesh node: `curl -x socks5h://127.0.0.1:11080 <HUB>/api/nodes` succeeds through the node's own SOCKS5 proxy, and the node's Komari sample on `<HUB>/api/recent/<UUID>` is fresh (<180 s). Kill `easytier-core` once and confirm the loop restarts it and the probe passes again within ~1 min. A hub in the peer table counts only when it is `p2p` and moving bytes — a present-but-relay row with 0 B is a dead path.
- For an ephemeral box: run `restore-after-replacement.sh snapshot`, confirm `persist-backup/` holds `authorized_keys`, the sshd drop-in, all `ssh_host_*_key` files, and the unit files — then run `restore-after-replacement.sh restore` on the healthy machine and confirm it changes nothing (idempotent) and all services stay active. Do not simulate a wipe by deleting `/etc` entries by hand unless you have another way into the box.
- `ss -tlnp | grep <REMOTE_PORT>` on the VPS shows `0.0.0.0:<REMOTE_PORT>`.
- Exactly one tunnel ssh process on the inner machine; it recovers within ~10s after being killed.
- The endpoint file (`current-endpoint.txt`) contains the working access command.
- Reboot the inner machine and confirm the tunnel and endpoint recover without manual intervention — this is the test that catches missing boot persistence (layer 2).
- For ephemeral machines: simulate a full reset and confirm the external watchdog restores service within one poll interval (layer 3).

## Failure Modes

See `SKILL.md` for the full table: public-port timeouts (`GatewayPorts` / firewall), tunnels that connect but forward nowhere (`ExitOnForwardFailure`), half-open hangs (`ServerAliveInterval`), duplicate keepalive instances (atomic `mkdir` lockdir — never `flock -n`, whose fd is inherited by the ssh child), `publickey` denials on either leg, and tunnels that never come back after a reboot (missing boot persistence).
