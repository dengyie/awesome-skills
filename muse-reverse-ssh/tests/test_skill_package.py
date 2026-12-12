import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import time
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
BASH_BIN = shutil.which("bash") or "bash"
SH_BIN = shutil.which("sh") or "sh"


class MuseReverseSshPackageTests(unittest.TestCase):
    def test_required_skill_files_are_present(self):
        required_paths = [
            ROOT / "SKILL.md",
            ROOT / "agents" / "openai.yaml",
            ROOT / "scripts" / "reverse-ssh-keepalive.sh",
            ROOT / "scripts" / "easytier-keepalive.sh",
            ROOT / "scripts" / "restore-after-replacement.sh",
            ROOT / "scripts" / "reverse-ssh-boot.service",
            ROOT / "scripts" / "health-watch-loop.sh",
            ROOT.parent / "docs" / "usage" / "muse-reverse-ssh.md",
        ]
        missing = [
            str(path.relative_to(ROOT.parent))
            for path in required_paths
            if not path.exists()
        ]
        self.assertEqual(missing, [])

    def test_skill_frontmatter_and_metadata_are_aligned(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"---\n(.*?)\n---", skill_text, re.DOTALL)
        self.assertIsNotNone(match)
        frontmatter = match.group(1)

        self.assertIn("name: muse-reverse-ssh", frontmatter)
        self.assertIn("reverse SSH tunnel", frontmatter)

        metadata = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Muse Reverse SSH"', metadata)
        self.assertIn("$muse-reverse-ssh", metadata)

    def test_core_safety_and_keepalive_are_documented(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for expected in [
            "GatewayPorts",
            "ExitOnForwardFailure",
            "ServerAliveInterval",
            "PasswordAuthentication no",
            "flock -n",  # still documented: as the thing NOT to use for long-lived supervisors
            "mkdir",  # atomic mkdir lockdir is the recommended single-instance guard
            "StrictHostKeyChecking",
        ]:
            self.assertIn(expected, skill_text)

    def test_easytier_keepalive_is_documented(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for expected in [
            "EasyTier Mesh Keepalive",
            "easytier-keepalive.sh",
            "process alive",  # process-alive != data-plane-alive is the v2 lesson
            "socks5h://127.0.0.1",
            "FAIL_MAX",
            "STALE_S",
            "data plane",
            # v3 pattern (2026-12-10): the standing keepalive pattern
            "The Muse Keepalive Pattern",
            "restore-after-replacement.sh",
            "persist-backup",
        ]:
            self.assertIn(expected, skill_text)

    def test_restore_after_replacement_template_is_valid_and_idempotent(self):
        script = ROOT / "scripts" / "restore-after-replacement.sh"
        content = script.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/bin/bash"))
        for expected in [
            "snapshot",  # refresh persist-backup from live /etc
            "persist-backup",  # every /etc file the node needs, on durable disk
            "ssh_host_ed25519_key",  # host keys backed up: fingerprint stays stable
            "deb-cache",  # offline sshd reinstall, no apt needed
            "dpkg --force-confdef --force-confold",  # never prompt on reinstall
            "systemctl daemon-reload",
            "enable --now",
            "no user-level boot hook",  # honest gap: no auto-trigger after a wipe
        ]:
            self.assertIn(expected, content)
        # Idempotent restore: only fill gaps, never clobber live keys.
        self.assertIn('[ ! -f /etc/ssh/ssh_host_ed25519_key ]', content)
        result = subprocess.run(
            [BASH_BIN, "-n", str(script)], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_overlay_wipe_without_reboot_is_documented(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for expected in [
            "without a reboot",  # 2026-12-10: platform replaced the overlay live
            "persist-backup",
            "restore-after-replacement.sh",
            "fingerprint",  # fresh host keys force every client to update known_hosts
            "SOCKS CONNECT",  # a CONNECT success reply is optimistic, not proof
        ]:
            self.assertIn(expected, skill_text)

    def test_easytier_keepalive_template_is_valid_and_probes_dataplane(self):
        script = ROOT / "scripts" / "easytier-keepalive.sh"
        content = script.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/bin/sh"))
        for expected in [
            "hub_reachable",
            "socks5h://127.0.0.1:",
            "/api/nodes",
            "/api/recent/",
            "FAIL_MAX=3",
            "COOLDOWN_ROUNDS=12",
            "STALE_S=180",
            'mkdir "$LOCKDIR"',  # atomic mkdir lock, not flock
            "komari_age_s",
            "check_dataplane",
            # v3: stricter verdicts + machine-readable status (2026-12-10)
            "peer_traffic_ok",  # a hub counts only if p2p AND moving bytes
            "p2p",  # relay gossip with 0 B is a dead path, not a connection
            "STATUS=$FLEET/status.json",  # atomic status JSON every round
            "write_status",
            "reapply_port_forwards",  # judged by re-listing, not exit code
            "export TZ=",  # one timezone across loop and check scripts
        ]:
            self.assertIn(expected, content)
        # Data-plane restarts kill exact PIDs only: on proot boxes pkill -f
        # matches stale proot wrappers and can kill your own session. The
        # phrase appears in a comment explaining the ban; no live code line
        # may invoke it.
        live_lines = [
            line for line in content.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        live = "\n".join(live_lines)
        self.assertNotIn("pkill -f", live)
        self.assertNotIn("pgrep -f", live)
        for cmd in ([SH_BIN, "-n"], [BASH_BIN, "-n"]):
            result = subprocess.run(
                [*cmd, str(script)], capture_output=True, text=True, timeout=30
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_boot_service_template_is_consistent(self):
        unit = ROOT / "scripts" / "reverse-ssh-boot.service"
        content = unit.read_text(encoding="utf-8")
        for expected in [
            "reverse-ssh-keepalive.sh",
            "Restart=always",
            "Environment=HOME=",
            "WantedBy=multi-user.target",
        ]:
            self.assertIn(expected, content)

    def test_boot_persistence_is_documented(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for expected in [
            "Boot Persistence",
            "reverse-ssh-boot.service",
            "@reboot",
            "Environment=HOME",
            "Layer 1",
            "Layer 2",
            "Layer 3",
            "autossh",
            "External watchdog",
            "VPS-side detection",
        ]:
            self.assertIn(expected, skill_text)

    def test_keepalive_script_is_valid_shell(self):
        script = ROOT / "scripts" / "reverse-ssh-keepalive.sh"
        content = script.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/bin/bash"))
        for expected in [
            "-R ",
            "ExitOnForwardFailure",
            "ServerAliveInterval",
            ".keepalive.lockdir",  # atomic mkdir lock, not flock (fd inheritance hazard)
            'mkdir "$LOCKDIR"',
            'ln "$LOCKDIR/claim.$$" "$LOCKDIR/info"',  # atomic claim, no clobber
            'mv -T "$LOCKDIR" "$stale"',  # atomic rename takeover, no reclaim mutex
            'lock_is_live "$stale"',  # re-verify AFTER the rename, not before
            'OWNER_CMDLINE="$(basename "$0")"',  # owner check must not hardcode the script name
            "lock ownership lost",  # main loop re-validates ownership every iteration
        ]:
            self.assertIn(expected, content)
        # No separate reclaim mutex anymore: the atomic rename IS the mutual
        # exclusion (the old mkdir mutex had a torn-claim race that let two
        # reclaimers delete a live holder's lockdir concurrently).
        self.assertNotIn(".keepalive.reclaim", content)
        self.assertNotIn("RECLAIMDIR", content)
        # bash -n: the template must at least parse.
        result = subprocess.run(
            [BASH_BIN, "-n", str(script)], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_keepalive_has_no_age_based_reclaim(self):
        # A healthy supervisor runs for weeks, so its lock timestamp is always
        # old: an age rule would let any second instance steal the lock from a
        # healthy first one. Stale means dead pid / cmdline mismatch only.
        content = (ROOT / "scripts" / "reverse-ssh-keepalive.sh").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("LOCK_MAX_AGE", content)

    def test_production_pitfalls_are_documented(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for expected in [
            "the `sshd` binary itself is gone after a reboot",  # offline deb reinstall
            "ss -tnp",  # zombie tunnel: a live process does not mean a live tunnel
            "Never silence repair diagnostics",  # keep repair stderr in the log
            "Never `set -e` in the resident loop",  # degraded exit code would kill the loop
            "clear first-pass failures",  # post-restore re-verify must not stick at failed
        ]:
            self.assertIn(expected, skill_text)

    def test_health_watch_loop_template_is_valid_and_safe(self):
        script = ROOT / "scripts" / "health-watch-loop.sh"
        content = script.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/bin/bash"))
        for expected in [
            "health-watch-loop.pid",  # supervisor verifies loop liveness via this pidfile
            "timeout 300",  # a hung check must never serialize the loop
            "tail -n 200",  # stderr stays bounded
        ]:
            self.assertIn(expected, content)
        # The check script exits 1 when degraded by design; `set -e` would let
        # the first degraded run kill the loop. `set -u` only.
        self.assertIn("set -u", content)
        self.assertNotIn("\nset -e", content)
        result = subprocess.run(
            [BASH_BIN, "-n", str(script)], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class KeepaliveLockBehaviorTests(unittest.TestCase):
    """Behavioral tests for the keepalive's mkdir lock.

    The lock functions are extracted from the real template script and driven
    by small bash drivers, so these tests verify behavior (mutual exclusion,
    stale reclaim, liveness check) rather than string presence.
    """

    DRIVER_NAME = "reverse-ssh-keepalive-test-driver.sh"  # lock_is_live greps the cmdline for basename($0)

    def _write_harness(self, tmpdir):
        script = (ROOT / "scripts" / "reverse-ssh-keepalive.sh").read_text(
            encoding="utf-8"
        )
        start = script.index('LOCKDIR="${LOCKDIR:-')
        end = script.index("# --- end single-instance lock ---")
        lockfn = pathlib.Path(tmpdir) / "lockfn.sh"
        lockfn.write_text(script[start:end], encoding="utf-8")
        driver = pathlib.Path(tmpdir) / self.DRIVER_NAME
        # Production-fidelic holder: after acquiring, re-validate ownership
        # like the real keepalive's main loop does, and step down if the
        # claim is gone. A plain "sleep N" holder would never notice a
        # ghost-kill or a displaced lock, which is exactly what the
        # exactly-one-winner test is trying to exercise.
        driver.write_text(
            "#!/bin/bash\n"
            "set -u\n"
            f'STATE_DIR="{tmpdir}"\n'
            f'LOCKDIR="{tmpdir}/lockdir"\n'
            f'source "{lockfn}"\n'
            "lock_acquire\n"
            "rc=$?\n"
            'if [ "$rc" -eq 0 ]; then\n'
            '  echo "SURVIVED $$"\n'
            "  for i in $(seq 1 40); do\n"
            '    cur=$(cut -d" " -f1 < "$LOCKDIR/info" 2>/dev/null || true)\n'
            '    if [ "${cur:-}" != "$$" ]; then\n'
            '      echo "STEPPED-DOWN $$"\n'
            "      exit 0\n"
            "    fi\n"
            "    sleep 0.1\n"
            "  done\n"
            "fi\n"
            "exit 0\n",
            encoding="utf-8",
        )
        driver.chmod(0o755)
        return driver

    def _seed_stale_lock(self, tmpdir):
        lockdir = pathlib.Path(tmpdir) / "lockdir"
        lockdir.mkdir(parents=True, exist_ok=True)
        # pid 4194304 can never exist (above the kernel pid_max); the lock is
        # unambiguously stale no matter when the test runs.
        (lockdir / "info").write_text("4194304 1000000000\n", encoding="utf-8")

    def test_stale_lock_reclaim_has_exactly_one_winner(self):
        # 16 instances racing on a stale lock: exactly one ends up holding it.
        # (Earlier designs failed here: rm -rf + mkdir reclaim produced 4-5
        # simultaneous winners; a mkdir "reclaim mutex" still produced 3,
        # because its torn-claim race let two reclaimers rm -rf a live
        # holder's lockdir concurrently. The atomic-rename design caught two
        # more: a 0-winner liveness failure (a contender yielded to its own
        # moved-aside-and-back claim, and so did everyone else), and a
        # 2-winner safety failure (a reclaimer moved aside a live holder's
        # directory, a new contender claimed the fresh path before the move
        # back, and the blocked-in-ssh ghost never stepped down).
        #
        # "Winner" means a process that acquired the lock AND still holds it
        # at the end (no STEPPED-DOWN, exit 0): a ghost that printed SURVIVED
        # and was then terminated by the reclaim path does not count.
        # Each driver gets its own output file: 16 processes sharing one
        # file descriptor can clobber each other's lines via the shared
        # file offset.
        with tempfile.TemporaryDirectory() as tmpdir:
            driver = self._write_harness(tmpdir)
            self._seed_stale_lock(tmpdir)
            procs = []
            for i in range(16):
                out = open(pathlib.Path(tmpdir) / f"driver-{i}.out", "w",
                           encoding="utf-8")
                procs.append((
                    subprocess.Popen(
                        ["bash", str(driver)],
                        stdout=out,
                        stderr=subprocess.DEVNULL,
                    ),
                    out,
                    i,
                ))
            deadline = time.time() + 90
            for proc, out, _ in procs:
                remaining = max(1, deadline - time.time())
                try:
                    proc.wait(timeout=remaining)
                finally:
                    out.close()
            holders = []
            for proc, out, i in procs:
                text = (pathlib.Path(tmpdir) / f"driver-{i}.out").read_text(
                    encoding="utf-8"
                )
                if ("SURVIVED" in text and "STEPPED-DOWN" not in text
                        and proc.returncode == 0):
                    holders.append(text.strip().splitlines())
            self.assertEqual(len(holders), 1,
                             f"expected 1 final holder, got: {holders}")

    def test_contender_reclaims_own_abandoned_claim(self):
        # Regression test for a real concurrency failure (16 contenders, 0
        # winners): a contender whose mid-claim lockdir was moved aside by a
        # reclaimer and then moved *back* (the post-rename re-verification
        # found it live) used to see its own pid as "a live other holder" and
        # yield to itself - while every other contender yielded to it too, so
        # nobody ever held the lock. A claim naming our own pid must be
        # treated as stale *for us* and reclaimed.
        with tempfile.TemporaryDirectory() as tmpdir:
            script = (ROOT / "scripts" / "reverse-ssh-keepalive.sh").read_text(
                encoding="utf-8"
            )
            start = script.index('LOCKDIR="${LOCKDIR:-')
            end = script.index("# --- end single-instance lock ---")
            lockfn = pathlib.Path(tmpdir) / "lockfn.sh"
            lockfn.write_text(script[start:end], encoding="utf-8")
            probe = pathlib.Path(tmpdir) / "own-claim-probe.sh"
            probe.write_text(
                "#!/bin/bash\n"
                "set -u\n"
                f'STATE_DIR="{tmpdir}"\n'
                f'LOCKDIR="{tmpdir}/lockdir"\n'
                f'source "{lockfn}"\n'
                'mkdir -p "$LOCKDIR"\n'
                # simulate our own claim that a reclaimer moved aside and back
                'echo "$$ 1234567890" > "$LOCKDIR/info"\n'
                "lock_acquire\n"
                "rc=$?\n"
                'if [ "$rc" -eq 0 ]; then\n'
                '  echo "SURVIVED $$"\n'
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            probe.chmod(0o755)
            result = subprocess.run(
                ["bash", str(probe)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn("SURVIVED", result.stdout)
            self.assertNotIn("another keepalive instance running", result.stdout)

    def test_ghost_holder_is_terminated_when_move_back_fails(self):
        # Deterministic test for the 2-winner safety fix: when a reclaimer
        # moves aside a live holder's directory but cannot move it back
        # (a new contender claimed the fresh path in between), the original
        # owner is a ghost - still alive, but its directory is gone. It must
        # be terminated, otherwise it keeps supervising alongside the new
        # claimant (it can sit blocked in foreground ssh for hours, never
        # reaching its main-loop ownership check).
        with tempfile.TemporaryDirectory() as tmpdir:
            script = (ROOT / "scripts" / "reverse-ssh-keepalive.sh").read_text(
                encoding="utf-8"
            )
            start = script.index('LOCKDIR="${LOCKDIR:-')
            end = script.index("# --- end single-instance lock ---")
            lockfn = pathlib.Path(tmpdir) / "lockfn.sh"
            lockfn.write_text(script[start:end], encoding="utf-8")
            probe = pathlib.Path(tmpdir) / "ghost-probe.sh"
            probe.write_text(
                "#!/bin/bash\n"
                "set -u\n"
                f'STATE_DIR="{tmpdir}"\n'
                f'LOCKDIR="{tmpdir}/lockdir"\n'
                f'source "{lockfn}"\n'
                'if [ "${GHOST_MODE:-}" = "killer" ]; then\n'
                '  lock_displace_ghost "$STALE"\n'
                '  echo "killer done"\n'
                "  exit 0\n"
                "fi\n"
                "lock_acquire\n"
                'if [ "$?" -eq 0 ]; then\n'
                '  echo "SURVIVED $$"\n'
                # blocked holder: models a supervisor sitting in foreground
                # ssh, which never reaches its ownership re-validation.
                "  sleep 30\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            probe.chmod(0o755)
            # H becomes the holder. Its cmdline contains "ghost-probe.sh",
            # which is also basename($0) for the killer probe, so the
            # cmdline liveness check matches.
            holder = subprocess.Popen(
                ["bash", str(probe)],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=1,
            )
            try:
                line = holder.stdout.readline()
                self.assertIn("SURVIVED", line)
                # Simulate the race: R moved H's directory aside, then a new
                # contender C claimed the fresh path, so the move-back fails.
                stale = pathlib.Path(tmpdir) / "lockdir.stale.99999"
                (pathlib.Path(tmpdir) / "lockdir").rename(stale)
                (pathlib.Path(tmpdir) / "lockdir").mkdir()
                killer = subprocess.run(
                    ["bash", str(probe)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    env={**dict(__import__("os").environ),
                         "GHOST_MODE": "killer",
                         "STALE": str(stale)},
                )
                self.assertEqual(killer.returncode, 0)
                self.assertIn("killer done", killer.stdout)
                self.assertIn("ghost holder", killer.stderr)
                # H (the ghost) must be gone, and its orphaned claim dir
                # must be cleaned up.
                holder.wait(timeout=10)
                self.assertIsNotNone(holder.returncode)
                self.assertFalse(stale.exists())
            finally:
                if holder.poll() is None:
                    holder.kill()
                    holder.wait(timeout=10)
                if holder.stdout:
                    holder.stdout.close()

    def test_live_lock_makes_contender_yield_quietly(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            driver = self._write_harness(tmpdir)
            holder = subprocess.Popen(
                ["bash", str(driver)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            try:
                time.sleep(1.0)  # let the holder acquire
                contender = subprocess.run(
                    ["bash", str(driver)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                self.assertEqual(contender.returncode, 0)
                self.assertIn("another keepalive instance running", contender.stdout)
                self.assertNotIn("SURVIVED", contender.stdout)
            finally:
                holder.terminate()
                holder.wait(timeout=10)
                if holder.stdout:
                    holder.stdout.close()

    def test_stale_lock_is_reclaimed_by_single_contender(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            driver = self._write_harness(tmpdir)
            self._seed_stale_lock(tmpdir)
            contender = subprocess.run(
                ["bash", str(driver)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(contender.returncode, 0)
            self.assertIn("SURVIVED", contender.stdout)
            # the winner's trap cleans up the lockdir on exit
            self.assertFalse((pathlib.Path(tmpdir) / "lockdir").exists())

    def test_tun_pattern_matches_only_real_tunnels(self):
        script = (ROOT / "scripts" / "reverse-ssh-keepalive.sh").read_text(
            encoding="utf-8"
        )
        match = re.search(r'^TUN_PATTERN="[^"]*"$', script, re.M)
        self.assertIsNotNone(match, "TUN_PATTERN assignment not found")
        bash_test = """
TUNNEL_KEY=/home/u/.ssh/tunnel-key
REMOTE_PORT=2222
VPS_USER=tunnel
@PATTERN@
pass=0; fail=0
check() {
  if [[ "$1" =~ $TUN_PATTERN ]]; then got=match; else got=nomatch; fi
  if [ "$got" = "$2" ]; then pass=$((pass+1)); else echo "FAIL: $3 (got $got)"; fail=$((fail+1)); fi
}
check 'ssh -i /home/u/.ssh/tunnel-key -o BatchMode=yes -N -R 2222:localhost:22 tunnel@203.0.113.10' match 'real tunnel'
check 'bash /home/u/.reverse-ssh/reverse-ssh-keepalive.sh' nomatch 'supervisor itself'
check 'ssh -i /home/u/.ssh/other-key mango@203.0.113.10' nomatch 'admin ssh session'
check 'ssh -i /home/u/.ssh/tunnel-key -N -R 9999:localhost:22 tunnel@203.0.113.10' nomatch 'different remote port'
[ "$fail" = 0 ]
""".replace("@PATTERN@", match.group(0))
        result = subprocess.run(
            [BASH_BIN, "-c", bash_test], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck not installed")
    def test_shellcheck_is_clean(self):
        script = ROOT / "scripts" / "reverse-ssh-keepalive.sh"
        result = subprocess.run(
            ["shellcheck", "-S", "warning", str(script)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout)


class EasytierAndRestoreBehaviorTests(unittest.TestCase):
    """Runtime behavioral regression tests using stubbed system commands."""

    @staticmethod
    def _sh_dir(path: pathlib.Path) -> str:
        s = path.as_posix()
        if os.name == "nt" and len(s) >= 2 and s[1] == ":":
            return f"/{s[0].lower()}{s[2:]}"
        return s

    @staticmethod
    def _write_exec(directory: pathlib.Path, name: str, body: str) -> pathlib.Path:
        path = directory / name
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        path.chmod(0o755)
        return path

    def _run_sh(self, script_text: str, env_extra: dict) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env.update(env_extra)
        return subprocess.run(
            [SH_BIN, "-c", script_text],
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )

    def test_peer_traffic_stall_reaches_fail_max_and_bounces_komari(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            p = root.as_posix()
            fleet = root / "fleet"
            bin_dir = fleet / "bin"
            stubs = root / "stubs"
            bin_dir.mkdir(parents=True)
            stubs.mkdir(parents=True)

            self._write_exec(
                stubs,
                "curl",
                "#!/bin/sh\n"
                "case \"$*\" in\n"
                "  *%{http_code}*) printf '200'; exit 0 ;;\n"
                "  */api/recent/*) echo '{\"updated_at\":\"2026-12-12T10:00:00Z\"}'; exit 0 ;;\n"
                "  *) exit 0 ;;\n"
                "esac\n",
            )
            self._write_exec(
                bin_dir,
                "easytier-cli",
                "#!/bin/sh\n"
                "if [ \"$3\" = \"peer\" ]; then\n"
                "  echo '| ipv4 | hostname | cost | lat | loss | rx | tx | version |'\n"
                "  echo '| 10.144.144.2 | hk-hub | relay(2) | 50ms | 0% | 0 B | 0 B | 2.6.4 |'\n"
                "fi\n",
            )
            self._write_exec(
                stubs,
                "pgrep",
                "#!/bin/sh\n"
                "if [ \"$2\" = \"easytier-core\" ]; then echo 101; exit 0; fi\n"
                "if [ \"$2\" = \"komari-agent\" ]; then echo 202; exit 0; fi\n"
                "exit 1\n",
            )
            self._write_exec(
                stubs,
                "ps",
                "#!/bin/sh\n"
                "case \"$*\" in\n"
                "  *etimes=*) echo 400 ;;\n"
                "  *comm=*-p\\ 101*|*101*) echo easytier-core ;;\n"
                "  *comm=*-p\\ 202*|*202*) echo komari-agent ;;\n"
                "esac\n",
            )
            self._write_exec(
                stubs,
                "date",
                "#!/bin/sh\n"
                "case \"$1\" in\n"
                "  -d) echo 9999999990 ;;\n"
                "  +%s) echo 10000000000 ;;\n"
                "  *) echo '2026-12-12T17:40:00+0800' ;;\n"
                "esac\n",
            )
            kill_log = root / "killed.log"
            self._write_exec(
                stubs,
                "kill",
                f"#!/bin/sh\necho \"$*\" >> \"{kill_log.as_posix()}\"\n",
            )
            keepalive = (ROOT / "scripts" / "easytier-keepalive.sh").as_posix()
            res = self._run_sh(
                f"""
                export PATH="{self._sh_dir(stubs)}:$PATH"
                export FLEET="{fleet.as_posix()}"
                export PEER_HOSTS="hk-hub"
                export EASYTIER_KEEPALIVE_LIB_ONLY=1
                . "{keepalive}"
                kill() {{ "{stubs.as_posix()}/kill" "$@"; }}
                FAIL=0; COOLDOWN=0; PF_FAILED=0; HUB_OK=0; PEER_OK=0; RECOVERED=0
                check_dataplane; write_status; echo "R1 FAIL=$FAIL COOLDOWN=$COOLDOWN STATUS=$(cat "$STATUS")"
                check_dataplane; write_status; echo "R2 FAIL=$FAIL COOLDOWN=$COOLDOWN STATUS=$(cat "$STATUS")"
                check_dataplane; write_status; echo "R3 FAIL=$FAIL COOLDOWN=$COOLDOWN STATUS=$(cat "$STATUS")"
                check_dataplane; write_status; echo "R4 FAIL=$FAIL COOLDOWN=$COOLDOWN STATUS=$(cat "$STATUS")"
                """,
                {},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            out = res.stdout
            self.assertIn("R1 FAIL=1 COOLDOWN=0", out)
            self.assertIn("R2 FAIL=2 COOLDOWN=0", out)
            self.assertIn("R3 FAIL=0 COOLDOWN=12", out)
            self.assertIn("R4 FAIL=0 COOLDOWN=11", out)
            # Even during cooldown (R4), status.json must still report failed while peer is down
            r4_line = [ln for ln in out.splitlines() if ln.startswith("R4 ")][0]
            self.assertIn('"overall":"failed"', r4_line)
            killed = kill_log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(killed, ["101", "202"], f"expected easytier (101) + komari bounce (202), got {killed}")

    def test_hub_reachable_requires_http_200(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            fleet = root / "fleet"
            stubs = root / "stubs"
            fleet.mkdir()
            stubs.mkdir()
            self._write_exec(
                stubs,
                "curl",
                "#!/bin/sh\nprintf \"%s\" \"${MOCK_CODE:-502}\"\n",
            )
            keepalive = (ROOT / "scripts" / "easytier-keepalive.sh").as_posix()
            res = self._run_sh(
                f"""
                export PATH="{self._sh_dir(stubs)}:$PATH"
                export FLEET="{fleet.as_posix()}"
                export EASYTIER_KEEPALIVE_LIB_ONLY=1
                . "{keepalive}"
                export MOCK_CODE=502
                hub_reachable; echo "RC_502=$?"
                export MOCK_CODE=200
                hub_reachable; echo "RC_200=$?"
                """,
                {},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("RC_502=1", res.stdout)
            self.assertIn("RC_200=0", res.stdout)

    def test_peer_traffic_edge_cases_and_rpc_port(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            fleet = root / "fleet"
            bin_dir = fleet / "bin"
            bin_dir.mkdir(parents=True)
            rpc_log = root / "rpc.log"
            self._write_exec(
                bin_dir,
                "easytier-cli",
                f"#!/bin/sh\n"
                f"echo \"$*\" >> \"{rpc_log.as_posix()}\"\n"
                "case \"${MOCK_CASE:-}\" in\n"
                "  prefix_only) echo '| 10.144.144.9 | hk-hub-2 | p2p | 20ms | 0% | 5 KB | 1 KB | 2.6.4 |' ;;\n"
                "  zero_nospace) echo '| 10.144.144.2 | hk-hub | p2p | 20ms | 0% | 0B | 0B | 2.6.4 |' ;;\n"
                "  empty_cols) echo '| 10.144.144.2 | hk-hub | p2p | 20ms | 0% |  |  | 2.6.4 |' ;;\n"
                "  healthy) echo '| 10.144.144.2 | hk-hub | p2p | 20ms | 0% | 1.2 KB | 0 B | 2.6.4 |' ;;\n"
                "esac\n",
            )
            keepalive = (ROOT / "scripts" / "easytier-keepalive.sh").as_posix()
            res = self._run_sh(
                f"""
                export FLEET="{fleet.as_posix()}"
                export RPC_PORT=19999
                export PEER_HOSTS="hk-hub"
                export EASYTIER_KEEPALIVE_LIB_ONLY=1
                . "{keepalive}"
                MOCK_CASE=prefix_only peer_traffic_ok; echo "PREFIX=$?"
                MOCK_CASE=zero_nospace peer_traffic_ok; echo "ZERO=$?"
                MOCK_CASE=empty_cols peer_traffic_ok; echo "EMPTY=$?"
                MOCK_CASE=healthy peer_traffic_ok; echo "HEALTHY=$?"
                """,
                {},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("PREFIX=1", res.stdout)
            self.assertIn("ZERO=1", res.stdout)
            self.assertIn("EMPTY=1", res.stdout)
            self.assertIn("HEALTHY=0", res.stdout)
            self.assertIn("-p 127.0.0.1:19999 peer", rpc_log.read_text(encoding="utf-8"))

    def test_pf_failed_resets_on_recovery_and_matches_same_line(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            fleet = root / "fleet"
            bin_dir = fleet / "bin"
            stubs = root / "stubs"
            bin_dir.mkdir(parents=True)
            stubs.mkdir()
            (fleet / "port-forward.rules").write_text(
                "tcp 127.0.0.1:80 10.144.144.1:8080\n", encoding="utf-8"
            )
            self._write_exec(
                stubs,
                "pgrep",
                "#!/bin/sh\nexit 0\n",
            )
            state_flag = root / "pf_state"
            self._write_exec(
                bin_dir,
                "easytier-cli",
                f"#!/bin/sh\n"
                f"mode=$(cat \"{state_flag.as_posix()}\" 2>/dev/null || echo fail)\n"
                "if [ \"$3\" = \"port-forward\" ] && [ \"$4\" = \"list\" ]; then\n"
                "  if [ \"$mode\" = \"crossline\" ]; then\n"
                "    echo 'tcp 127.0.0.1:8000 -> 10.144.144.2:9000'\n"
                "    echo 'udp 127.0.0.1:53 -> 10.144.144.1:8080'\n"
                "  elif [ \"$mode\" = \"ok\" ]; then\n"
                "    echo 'tcp 127.0.0.1:80 -> 10.144.144.1:8080'\n"
                "  fi\n"
                "fi\n"
                "if [ \"$3\" = \"port-forward\" ] && [ \"$4\" = \"add\" ]; then\n"
                "  exit 1\n"
                "fi\n",
            )
            keepalive = (ROOT / "scripts" / "easytier-keepalive.sh").as_posix()
            res = self._run_sh(
                f"""
                export PATH="{self._sh_dir(stubs)}:$PATH"
                export FLEET="{fleet.as_posix()}"
                export EASYTIER_KEEPALIVE_LIB_ONLY=1
                . "{keepalive}"
                HUB_OK=1; PEER_OK=1; FAIL=0; RECOVERED=0; PF_FAILED=0
                echo crossline > "{state_flag.as_posix()}"
                reapply_port_forwards; write_status; echo "R1 PF=$PF_FAILED ST=$(cat "$STATUS")"
                echo ok > "{state_flag.as_posix()}"
                reapply_port_forwards; write_status; echo "R2 PF=$PF_FAILED ST=$(cat "$STATUS")"
                """,
                {},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn('R1 PF=1 ST=', res.stdout)
            self.assertIn('"port_forward":"failed"', res.stdout.splitlines()[0])
            self.assertIn('R2 PF=0 ST=', res.stdout)
            self.assertIn('"overall":"ok"', res.stdout.splitlines()[1])
            self.assertIn('"port_forward":"ok"', res.stdout.splitlines()[1])

    def test_renamed_fleet_loop_lock_blocks_duplicate_start(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            fleet = root / "fleet"
            bin_dir = fleet / "bin"
            stubs = root / "stubs"
            bin_dir.mkdir(parents=True)
            stubs.mkdir()
            self._write_exec(stubs, "curl", "#!/bin/sh\nprintf '200'\n")
            self._write_exec(stubs, "pgrep", "#!/bin/sh\nexit 0\n")
            renamed = fleet / "fleet-loop.sh"
            renamed.write_text(
                (ROOT / "scripts" / "easytier-keepalive.sh").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            renamed.chmod(0o755)
            # Launch instance 1 & instance 2 inside one shell session so /proc/$pid/cmdline matches
            res = self._run_sh(
                f"""
                export PATH="{self._sh_dir(stubs)}:$PATH"
                export FLEET="{fleet.as_posix()}"
                "{SH_BIN}" "{renamed.as_posix()}" >/dev/null 2>&1 &
                p1=$!
                sleep 0.5
                out=$("{SH_BIN}" "{renamed.as_posix()}" 2>&1)
                rc=$?
                kill "$p1" 2>/dev/null || true
                wait "$p1" 2>/dev/null || true
                echo "RC2=$rc OUT2=$out"
                """,
                {},
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("RC2=0", res.stdout)
            self.assertIn("exiting quietly", res.stdout)

    def test_restore_after_replacement_preserves_host_keys_before_dpkg_and_reloads_ssh(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            sysroot = root / "sysroot"
            watch = root / "watch"
            pb = watch / "persist-backup"
            deb = watch / "deb-cache"
            stubs = root / "stubs"
            for d in (pb, deb, stubs, sysroot / "etc/ssh", sysroot / "root/.ssh", sysroot / "usr/sbin"):
                d.mkdir(parents=True, exist_ok=True)

            (pb / "ssh_host_ed25519_key").write_text("ORIGINAL-KEY\n", encoding="utf-8")
            (pb / "ssh_host_ed25519_key.pub").write_text("ORIGINAL-PUB\n", encoding="utf-8")
            (pb / "60-mesh.conf").write_text("PasswordAuthentication no\n", encoding="utf-8")
            (pb / "authorized_keys").write_text("ssh-ed25519 AAAATEST\n", encoding="utf-8")
            (pb / "easytier-watch.service").write_text("[Unit]\nDescription=watch\n", encoding="utf-8")
            (deb / "openssh-server.deb").write_text("deb1", encoding="utf-8")
            (deb / "libfido2-1.deb").write_text("deb2", encoding="utf-8")

            dpkg_log = root / "dpkg.log"
            systemctl_log = root / "systemctl.log"
            self._write_exec(
                stubs,
                "dpkg",
                f"#!/bin/sh\n"
                f"echo \"$*\" >> \"{dpkg_log.as_posix()}\"\n"
                f"case \"$*\" in *libfido2-1.deb*) ;; *) echo 'missing dep deb' >&2; exit 2 ;; esac\n"
                f"# Simulate postinst minting fresh key ONLY if missing!\n"
                f"if [ ! -f \"{sysroot.as_posix()}/etc/ssh/ssh_host_ed25519_key\" ]; then\n"
                f"  echo FRESH-MINTED > \"{sysroot.as_posix()}/etc/ssh/ssh_host_ed25519_key\"\n"
                f"fi\n"
                f"printf '#!/bin/sh\\nexit 0\\n' > \"{sysroot.as_posix()}/usr/sbin/sshd\"\n"
                f"chmod +x \"{sysroot.as_posix()}/usr/sbin/sshd\"\n",
            )
            self._write_exec(
                stubs,
                "systemctl",
                f"#!/bin/sh\n"
                f"if [ \"$1\" = \"is-active\" ]; then echo 'active active active'; exit 0; fi\n"
                f"echo \"$*\" >> \"{systemctl_log.as_posix()}\"\n",
            )

            raw = (ROOT / "scripts" / "restore-after-replacement.sh").read_text(encoding="utf-8")
            patched = (
                raw.replace("WATCH_DIR=/home/hatch/.easytier-watch", f'WATCH_DIR="{watch.as_posix()}"')
                .replace('SERVICES="ssh easytier-watch komari-agent"', 'SERVICES="ssh easytier-watch"')
                .replace("/etc/ssh", f"{sysroot.as_posix()}/etc/ssh")
                .replace("/root/.ssh", f"{sysroot.as_posix()}/root/.ssh")
                .replace("/etc/systemd/system", f"{sysroot.as_posix()}/etc/systemd/system")
                .replace("/run/sshd", f"{sysroot.as_posix()}/run/sshd")
                .replace("/usr/sbin/sshd", f"{sysroot.as_posix()}/usr/sbin/sshd")
            )
            test_script = root / "restore_test.sh"
            with open(test_script, "w", encoding="utf-8", newline="\n") as f:
                f.write(patched)
            test_script.chmod(0o755)

            env = dict(os.environ)
            env["PATH"] = f"{str(stubs)}{os.pathsep}{env.get('PATH', '')}"
            r1 = subprocess.run([BASH_BIN, str(test_script), "restore"], capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertEqual(
                (sysroot / "etc/ssh/ssh_host_ed25519_key").read_text(encoding="utf-8"),
                "ORIGINAL-KEY\n",
            )
            self.assertEqual(
                (sysroot / "etc/ssh/sshd_config.d/60-mesh.conf").read_text(encoding="utf-8"),
                "PasswordAuthentication no\n",
            )
            self.assertIn("libfido2-1.deb", dpkg_log.read_text(encoding="utf-8"))
            self.assertIn("reload-or-restart ssh.service", systemctl_log.read_text(encoding="utf-8"))

            # Idempotent second run: must NOT reload sshd again
            systemctl_log.write_text("", encoding="utf-8")
            r2 = subprocess.run([BASH_BIN, str(test_script), "restore"], capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertNotIn("reload-or-restart", systemctl_log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
