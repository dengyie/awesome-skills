# Changelog

All notable changes to this repository should be documented in this file.

The format is intentionally lightweight and optimized for small skill releases.

## grok-search 0.3.4 - 2026-11-15

### Fixed

- fixed `grok-search` failing on Windows when a script was executed directly (double-click, `start`, or `scripts\fetch.js`): the `.js` association on Windows is `WScript.exe`, so the ES module was handed to JScript and died with `800A03F6` on the shebang line. Each script now has a `scripts/{search,fetch,map}.cmd` wrapper (`node "%~dp0<name>.js" %*` with the exit code forwarded), so `scripts\fetch.cmd <url>` is a valid Windows entry point from cmd, PowerShell and Git Bash alike
- fixed the routing bullets in `SKILL.md` and `docs/usage/grok-search.md` still reading `scripts/fetch.js` a couple of lines below a warning that says to use `node`: the examples now read `node scripts/fetch.js <url>`. The example is what an agent copies, so it now matches the warning

### Added

- added the three `scripts/*.cmd` wrappers to the required files in `tests/test_skill_package.py`, so a package that ships the prose without them fails the suite

### Changed

- `grok-search/.gitattributes` pins `*.cmd` to CRLF: batch files are parsed line by line, and a clone made with `core.autocrlf=false` should not land LF-only wrappers
- both READMEs state the real `SKILL.md` size (~6.5k chars) instead of a stale "under 5k" that had been wrong for several releases

## grok-search 0.3.3 - 2026-11-15

### Fixed

- fixed `grok-search` losing the HTTP status of an MCP tool that failed inside an HTTP 200 answer: the `isError` path built a bare `Error`, so a relay answering `HTTP 502: {"error":"all_engines_failed",...}` arrived with no `status` and fathom's cooldown policy could not tell a dead relay from its own upstream engines — the branch was unreachable on the error shape that relay actually produces
- fixed `grok-search` cooling the whole fathom channel down for an upstream engine failure: a 502 `all_engines_failed` means the server answered and its engines are rate-limited or breaker-open, and the same endpoint served a query four minutes later, so a 15-minute channel cooldown disabled a working channel. Engine-level failures now take a 3-minute cooldown (longer than the engine-cache TTL, so the retry re-probes) while relay-level failures (401/403, timeout, a 5xx with no engine error body) keep the full window
- fixed `grok-search` never clearing a fathom or MCP-Tavily cooldown after recovery: a channel that answered again stayed skipped until the window expired. Both now clear the record on a successful call, scoped to the same endpoint (`auth_mode`) so another URL's success cannot hide a broken one
- fixed `grok-search` cooldown records not matching their own endpoint when the configured URL carried surrounding whitespace: the gate compared the raw config value against the trimmed value that was recorded, so the cooldown was silently ineffective. Both sides are now normalized
- fixed `grok-search` falling back to the eight-engine fathom ladder when `list_engines` itself failed: the live relay failed the probe while its own 136-second-old engine table was still on disk, and the call spent 28.5s of its 30s budget walking the ladder where the cached single engine answered in 4.9s. A failed probe now re-plans from the last known table (up to 30 minutes old) before giving up on the probe
- fixed `grok-search` planning a `mega_search` call with a configured single-catalog engine (`arxiv`, `wikipedia`, ...): the server rejects the whole call before any web engine runs. With the mega tool such names are no longer planned (a single-engine tool still accepts them), and plan selection is now a pure exported function with its own regression test

### Added

- added `fathom_engines` to a fathom `provider_attempt`, so a run record says which engine answered instead of only that the channel did
- added `grok-search/tests/fathom-plans.test.js` to the `npm test` chain: plan selection against a stubbed `list_engines` table (only `closed` engines planned, fan-out last and never for one engine, catalog engines excluded from mega plans, a failed probe reusing its own last table) and cooldown classification (engine failure 3 minutes, relay failure 15, success clears, endpoint-scoped clear); `mcp-budget.test.js` now also proves the status is recovered from an `isError` body

## grok-search 0.3.2 - 2026-11-15

### Fixed

- fixed `grok-search` Firecrawl Search timing out past the command deadline: the search path retried a 90s timeout three times (270s) while the default deadline is 240s, so the run reported `DEADLINE_EXCEEDED` and threw away a Grok answer it had already paid for. Search no longer retries timeouts (status retries such as 429/5xx still happen), matching the scrape path
- fixed `grok-search` Firecrawl Search treating HTTP 200 with `success: false` as an empty success: it now returns `ok: false` with the upstream message, and — because no request actually ran — no longer clears a live Firecrawl cooldown on the strength of a refusal
- fixed `grok-search` Tavily official-key timeouts being retried: three 90s attempts plus the proxy attempt reached 270s, past the 240s deadline. The shared Tavily request options now set `retryOnTimeout: false` (proxy attempts already did not retry)
- fixed `grok-search` Exa cooldowns never clearing: a key that answered again after a top-up stayed cooling for the full window and every later run skipped the channel. Both `exaSearch` and `exaExtract` now clear the record on success, the way Firecrawl clears its per-key one
- fixed `grok-search` losing the Grok answer when one extras channel threw: a malformed payload or a state-file error rejected the whole `Promise.all`, discarding a billed answer. Each channel now settles into a failed-channel shape (`{provider, ok: false, error}`) and the run reports it while still returning Grok's result
- fixed `grok-search` config files with a byte-order mark being rejected as `CONFIG_FILE_INVALID`: PowerShell 5.1's `Set-Content -Encoding utf8` writes UTF-8 with BOM and `Out-File` writes UTF-16LE, both of which `JSON.parse` refuses. UTF-8/UTF-16LE/UTF-16BE BOMs are decoded before parsing; genuinely broken JSON still fails
- fixed `grok-search` MCP calls spending the timeout twice: `initialize` and `tools/call` are one caller-visible wait, but the handshake used its own full budget. The handshake is capped at 5s and the tool call gets what remains, so a slow server no longer overruns fathom's 30s total budget
- fixed `grok-search` leaking a secret fragment into an upstream error message: the body was truncated to 500 characters before redaction, so a key straddling the cut survived as an unmatchable prefix. Redaction now runs first, and the configured-key scan matches on field name (`*ApiKey`, `*Key`, `*Token`, `*Secret`, `*Password`) instead of a hand-maintained list, so a key added later is masked without anyone remembering this module
- fixed `grok-search` silently ignoring `--opt=` with an empty value: `--model=$MODEL` under an unset variable arrived as `model: ""` and the run fell back to the default as if no flag had been passed. Every `--opt=` form now fails like the space-separated form does (`--platform`, `--model`, `--responses-reasoning-effort`, `--responses-openrouter-engine`, `--responses-allowed-domains`, `--responses-excluded-domains`, `--responses-allowed-x-handles`, `--responses-excluded-x-handles`)

### Added

- added `grok-search/tests/redaction.test.js`, `config-file.test.js`, `mcp-budget.test.js` and `extras-isolation.test.js` to the `npm test` chain, plus new cases in `retry.test.js` (every retrying channel call disables timeout retries), `exa.test.js` (a successful search or extract clears the cooldown), `firecrawl.test.js` (`success: false` is a refusal and leaves the cooldown alone) and `argv.test.js` (empty `--opt=` values are argument errors)

## grok-search 0.3.1 - 2026-11-15

### Changed

- fixed `grok-search` Windows invocation: all documented command examples now call the scripts through `node` (`node scripts/search.js ...`) instead of executing the `.js` files directly, and `SKILL.md` plus `docs/usage/grok-search.md` carry an explicit warning that direct execution hands the file to Windows Script Host, which dies with a JScript compile error (`800A03F6 无效字符`) on the shebang line; normalized skill Markdown files to LF line endings so install copies stay byte-identical across Windows and macOS
- renamed the `grok-search` fathom engine preference list to the general-web set the server documents as mega-compatible, with `google` first (`FALLBACK_ENGINES` is gone), and documented the resulting plan order in `references/providers.md`
- cached the `grok-search` fathom engine table for 120s in `fathom-engines.json` (keyed by endpoint, engine names and breaker states only, mode 0600): a warm search no longer pays the `list_engines` round trip, and a changed endpoint or an expired entry re-probes

### Fixed

- fixed `grok-search` degraded-answer wording: the raw-extras fallback warning read "Grok Responses 因上游不可用不可用；..." (the failure label already carries 不可用); it now reads "Grok Responses 上游不可用；当前 answer 仅包含 ..."
- fixed `grok-search` fathom engine planning: the probe's closed-engine list was only used to filter two hardcoded favourites, so on the live server, where bing/duckduckgo/brave/ecosia/grok/baidu were all open while google and yandex stayed closed, the plan came out empty and the channel reported "Fathom 搜索失败" without sending a request. Plans are now built from the configured engines plus the general-web set the server itself documents as mega-compatible (google, bing, duckduckgo, brave, ecosia, grok, baidu, yandex), the fan-out stays inside that set (a mega call naming a single-catalog engine like arxiv fails the whole call), and a guard makes sure the plan list is never empty (defaults to the server's own routing); a total failure now names the open engines so the outage is explainable
- fixed `grok-search` fathom default budget: lowered from 45s to 30s after live measurement showed a fully-broken engine set costing the same as the whole command deadline; the shared per-plan share logic keeps a healthy engine answering in ~1s unchanged
- fixed the `grok-search` fathom fallback plan: when `list_engines` is unavailable, the fan-out now drops configured single-catalog engines (arxiv, wikipedia, ...) that the mega tools reject, instead of spending its first plan on a call that always fails

### Added

- added `grok-search/tests/cli-degrade.test.js`: a local HTTP stub drives `scripts/search.js` end to end with an isolated HOME and state dir (HTTP 500 twice → cooldown persisted, second run never reaches the upstream; text-only reply → ungrounded-answer degradation; `status: "incomplete"` → kept answer plus a truncation warning), so the degraded contract is guarded by `npm test` instead of a manual check; fathom tests additionally cover engine rotation and all-engines-open fallback routing
- extended `grok-search` fathom tests: `list_engines` stubs now answer through `structuredContent`, matching the live server, so the probe path is actually exercised instead of silently falling back to the legacy plan
- extended `grok-search/tests/cli-degrade.test.js` with a 429 scenario: a rate-limited upstream opens the durable 15-minute cooldown instead of the 60s transient one, and the follow-up command never reaches the upstream
- added `grok-search/tests/cleanup-temp.js`: the last `npm test` step removes the `grok-*` mkdtemp dirs the suite leaves behind (known test prefixes only, ~60 per run)

## Unreleased

### Changed

- fixed `huawei-cloud-gallery-publish` frontmatter YAML: wrapped `description` in double quotes so the inline `Triggers: ...` segment no longer breaks GitHub's frontmatter parser (mapping-values error at the `Triggers: ` colon)
- hardened `cue-sandbox` for multi-instance fleet deployments: parameterized EasyTier overlay IP (`<CUE_OVERLAY>`) and instance name (`<CUE_INSTANCE_NAME>`) to prevent intra-mesh collision, parameterized India reverse-SSH fallback port (`<TUNNEL_REMOTE_PORT>`) with a standard systemd keepalive service template, expanded test suite credential scans to usage docs, and added root `pytest.ini` for reliable test collection
- made `cue-sandbox` fully self-contained: removed all external vault/doc-lookup/canonical references, derive configuration solely from host probing and operator inputs, and forbid halting for external documentation

### Added

- extended `huawei-cloud-gallery-publish`: added `references/shareable-prompt.md` carrying the original copy-paste prompt for non-skill users, and a Share & Install section in the usage guide with the raw `SKILL.md` URL and one-command curl installer
- added `huawei-cloud-gallery-publish` skill package: one-click orchestration runbook that generates a simple webpage with CodeArts ACP, exposes it over a DevBridge tunnel, pushes source to GitCode (OAuth + `private_token` API auth), builds cover/intro/detail assets, and publishes to the Huawei Cloud Developer Works Gallery with a single user camp confirmation; encodes the full pitfall checklist (bwrap `/proc/<pid>/cwd` file access, `.gitignore`-before-init, single-commit discipline, STS 900s refresh, 29-char intro)
- added `phone-playwright` skill package: AI-native mobile interaction and semantic distillation framework for Android (ADB) and iOS (WDA), featuring Viewport-Aware Semantic Pruning (O(N) DFS, ≥90% token reduction), 5-phase Actionability Auto-Waiting State Machine, Snapshot Warm-Cache (1.0s TTL, 54x click speedup to ~140ms), automated dynamic `scroll_into_view()`, unclipped virtual viewport error diagnostics, cross-platform STDIO MCP JSON-RPC 2.0 server with Windows IOCP threadpool isolation, mDNS port drift self-healing Fleet Watchdog, interactive CLI & REPL runner, exhaustive references, and 27 offline unit tests
- added `cue-sandbox` skill package: Cue sandbox access SOP for EasyTier mango-mesh TUN SSH (`ssh mesh-cue`), India reverse-SSH fallback only, Komari Linux probe with `ping_group_range`, and overlay mining without disabling Web SSH; credentials stay out of the package (placeholders only)
- added `yunzhi-cloudphone-checkin` skill package: automated daily login check-in and cloud phone space benefit card renewal (benefitConfigId: 158) for Tianyi / Play.cn Yunzhi Cloudphone, featuring zero-dependency browser DevTools console one-click script, Chrome DevTools Protocol (CDP) headless runner, direct CLI mode, Edge WAF 503 TLS fingerprint bypass, full protocol reverse engineering references, and offline signature unit tests
- added EasyTier mesh keepalive to `muse-reverse-ssh` (new template `scripts/easytier-keepalive.sh`, POSIX sh, no python3): fleet-loop v2 from production — 10 s loop that checks processes *and* probes the data plane end to end (curl the hub through the node's own SOCKS5 proxy, 3 consecutive failures → restart `easytier-core`; Komari sample age on the hub >180 s → restart `komari-agent`), with fresh-process grace periods, a 12-round post-restart cooldown, Komari started only after the mesh is warm, exact-PID kills only (never `pkill -f` on proot boxes), and the same atomic-`mkdir` single-instance lock as the tunnel keepalive. Documents the 2026-12-10 LinuxDO-VM lesson that a `pgrep`-only loop is blind to a stalled data plane (both processes alive, rx/tx 0 B, SOCKS5 dead, sampling stopped), plus the cheaper Muse-VM variant (anchored commandline + `127.0.0.1:11080` listen check, 3 rounds) and its runtime `port-forward` re-add
- recorded the Muse keepalive pattern as the standing fleet standard in `muse-reverse-ssh` (new section "The Muse Keepalive Pattern", fleet-loop v3, new template `scripts/restore-after-replacement.sh`): three supervised layers (systemd `Restart=always` → zero-cost resident loop → sparse external supervisor that only verifies loop liveness and reads an atomic status JSON), one verdict rule (hub probe through the node's own SOCKS5 is the only data-plane verdict; third-party banners are auxiliary; a hub counts only when `p2p` and moving bytes), one stall policy (immediate repair for missing/duplicated processes, 3 consecutive failed rounds + grace + cooldown for data-plane stalls), and one rebuild rule (`persist-backup/` on the persistent disk + idempotent one-command restore, host keys backed up so the fingerprint stays stable). Documents the 2026-12-10 muse-vm2 outage: the platform replaced the overlay root filesystem without rebooting, wiping sshd, the keepalive loop, the Komari agent and their unit files together — with the honest gap that no boot hook exists to trigger the restore automatically — plus the verification doctrine (a SOCKS CONNECT reply or `connect()` success proves nothing; a proxy can pass handshakes and swallow payload; `free` 93% proves nothing about OOM without total RSS and `AnonPages`)
- added `windows-ssh-stcp` skill package: SSH into a Windows host with no inbound public port by reusing an existing frps over STCP, with loopback-only OpenSSH, NSSM keepalive, a macOS/Linux visitor, and a production pitfall runbook
- added `cloudphone-adb-tunnel` skill package: FRP STCP ADB tunnel deployment and troubleshooting for non-root Android cloud phones (Termux frpc with termux-chroot DNS, desktop visitor, phantom-process hardening), with usage guide and matrix entries
- made `cloudphone-adb-tunnel` self-contained: bundled sanitized Termux installer (v9, visitor bind port parameterized to 55556) plus spawn/keepalive scripts, frps server setup reference, and the full pitfall runbook
- added `cloudphone-adb-tunnel` consistency guard tests: bundled scripts must stay byte-identical to the installer-embedded heredocs, and the package must contain no credential literals
- hardened `cloudphone-adb-tunnel` installer (v10): early input validation for connection secrets, atomic resolv.conf write, real-frpc PID capture with procps-less fallback, spawn log preservation and keepalive.log rotation, plus a visitor-port consistency guard test

### Removed

- removed the unreleased `freestyle-sandbox` skill package, its usage guide, and all landing-page/matrix references (the Freestyle.sh account was blocked, so the skill has no reachable backend)
- removed `little-lighthouse-blog-publisher` and `zero-to-website-design` skill packages, their usage guides, and all landing-page/matrix references

### Changed

- updated `muse-reverse-ssh` watchdog cadence guidance with measured production token data: 1-minute agent poll ≈26M input tokens/day, 5-minute supervisor ≈1/5 of that, 2.5-minute supervisor ≈2/5 (≈11M/day) — and recorded production's tightening to 2.5 min after repeated resident-loop deaths on a churny platform (worst-case detection window ≤2.5 min)
- updated `muse-reverse-ssh` SKILL.md Layer 3 watchdog guidance to the production two-tier pattern: a zero-cost resident loop (`scripts/health-watch-loop.sh`, new template) runs minute-level checks and self-heals on the ephemeral machine, while the external supervisor polls sparsely (5 min default) to verify loop liveness (pidfile + `/proc/<pid>/cmdline`), relaunch it detached, and read the JSON status with one fixed command — silent when healthy, logs only anomalies. Replaces the old "1-minute external poll" default after production measurement showed a 1-minute agent-driven poll burning ~7% of a weekly free quota on an idle machine (resident loop + 5-min supervisor ≈ 1/5 the usage). Added pitfalls: never `set -e` in the resident loop (degraded exit code kills it), wrap each run in `timeout`, and the post-restore re-verify must clear first-pass failures to `fixed` instead of sticking at `failed`
- updated `obsidian-doc-router` SKILL.md: multi-platform vault paths (macOS iCloud + Windows), vault-real recording directories (`Note/Project/`, `Note/AI/经验/`, `Note/Accounts/`) replacing non-existent `01.项目/`/`02.技术/`, TLDR header contract `## 速读（当前有效 · 维护于 …）`, trigger-word budget (≤15 distinctive keywords, no synonym/version enumeration), quick-section length cap (≤200 chars), and removal of stale cross-skill references

### Added

- added `muse-reverse-ssh`, a reproducible skill for exposing a machine without a public IP as a publicly reachable SSH server via a persistent reverse SSH tunnel through a VPS (two-keypair model, `GatewayPorts` setup, keepalive supervisor template, verification and failure-mode table)
- added `best-project-memory`, a repo-native continuity skill for project-state restoration, decision capture, TODO maintenance, and handoff generation
- added deterministic project-memory helper scripts for memory initialization, session-log appends, and handoff pack creation
- added `best-project-memory/scripts/compact_session.py` plus regression coverage so long-running repos can compact old session history into shorter summaries and phase recaps
- added a Phase 5 read-only integration pilot that lets `production-code-quality-review` consume `.codex-memory/` project context and relevant workstreams
- added an opt-in Level 2 memory-write path for `production-code-quality-review` so review runs can append session continuity and merge explicit follow-up TODO items
- added V9 follow-up routing hardening for `production-code-quality-review`, including urgent item routing to `In Progress` and normalized dedupe across active TODO sections
- added `zero-to-website-design`, an end-to-end website design skill for going from a blank brief to visual references, design docs, implementation, browser QA, and production delivery
- added reusable project templates for design-system docs, implementation plans, asset/data specs, page specs, visual source maps, and QA reports
- added `zero-to-website-design` usage documentation and package regression tests
- added a development plan documenting the workflow extracted from the Little Lighthouse Folk Canvas rebuild
- added `little-lighthouse-blog-publisher`, a staged publisher workflow for Little Lighthouse blog post packages
- added four-skill repository navigation across the README, skill matrix, release indexes, and Chinese overview docs
- added `zero-to-website-design` V5 template hardening for delivery-state tracking, memory-aware handoffs, and reusable website workstreams
- added a V10 documentation-sync pass that records the shipped V2 continuity surface across the main governance plan, usage docs, and repo summaries
- added V11 repair hardening for `best-project-memory`, making `init_memory.py --repair` restore partial memory layouts without overwriting existing files
- added V12 stale-todo hardening so `stale_todo_check.py` can catch active/done drift in addition to vague TODO wording

### Fixed

- tightened project-memory summary rendering in review briefs and reduced noisy workstream matching during the integration pilot
- normalized review context paths to POSIX-style separators on Windows for untracked directory and submodule expansion
- skipped POSIX install/update helper tests on Windows where Git Bash path semantics are not representative of the target shell environment
- skipped symlink-recursion coverage on Windows when the process lacks symlink creation privileges
- aligned website templates with `binding-route` and `temporary-binding` provenance language plus framework-ready versus delivery-ready reporting
- strengthened `best-project-memory/scripts/memory_lint.py` to catch missing referenced snapshots, long session history without compaction, and snapshot-to-state visibility drift
## v0.1.6 - 2026-06-17

### Added

- added a protected skill-package README that makes `production-code-quality-review/` the clear core asset
- added JSON schemas for review context and machine-readable findings
- added regression coverage for schema contract, protected asset presence, mixed working-tree line ranges, `develop` base inference, and package-manager-aware verification commands

### Fixed

- kept `working_tree` changed-line ranges aligned with branch, tracked, and untracked changes
- improved JavaScript and Python verification command suggestions for pnpm, yarn, bun, pytest, ruff, and mypy
- avoided suggesting missing JavaScript scripts when `package.json` has a known empty `scripts` object

## v0.1.5 - 2026-06-17

### Fixed

- kept installed skill copies clean by excluding `.skill-source-dir`, `__pycache__/`, and `*.pyc` during install and update
- prevented Python entrypoints from writing runtime bytecode caches into installed skill directories
- made `verify-release.sh` run with `PYTHONDONTWRITEBYTECODE=1` so release verification does not dirty the checkout

### Changed

- updated the skill description to follow a clearer `Use when...` discovery pattern
- added regression coverage for install, update, and installed-copy execution paths

## v0.1.4 - 2026-06-16

### Added

- added explicit `--base` and `--scope branch|working_tree` overrides to both review context entrypoints
- added `risk_level` and `review_mode_reason` to structured context and review briefs
- added release note templates for English and Chinese release documentation
- added regression coverage proving `branch` scope excludes uncommitted working-tree files

### Changed

- made API/network boundary changes route as high-risk specialist reviews
- routed Python repositories to the focused `python.md` reference
- synchronized English and Chinese usage docs for scope overrides and review routing
- tightened examples, quickstart, release checklist, and release index documentation

## v0.1.3 - 2026-06-16

### Fixed

- taught installed skill copies to record their source checkout via `.skill-source-dir`
- fixed `update-local-skill.sh` so running it from an installed copy refreshes from the recorded source checkout instead of deleting its own source
- added regression coverage for installed-copy update flow

### Changed

- updated install, onboarding, and release docs to describe the recorded-source refresh behavior

## v0.1.2 - 2026-06-16

### Changed

- aligned local install helpers with the current `~/.agents/skills` convention
- made legacy `~/.codex/skills` sync explicit opt-in only
- expanded README with install behavior, compact mode, and repo layout
- clarified onboarding docs around helper-based installation
- taught `update-local-skill.sh` to refresh from the recorded source checkout when invoked from an installed copy

### Removed

- tracked Python cache artifacts from the published skill tree

## v0.1.1 - 2026-06-16

### Added

- golden-path onboarding documentation
- compact review brief output mode
- local install and update helper scripts
- release checklist and troubleshooting guide
- fixture-style tests for TypeScript API, database migration, and Docker scenarios

### Changed

- tightened `SKILL.md` to reduce repeated explanation
- improved stack detection for TypeScript service repositories
- changed the Python default verification suggestion to `unittest discover`
- simplified README into a cleaner landing page

## v0.1.0 - 2026-06-16

### Added

- `production-code-quality-review` upgraded from a review SOP into a tested skill package
- deterministic repo-context scripts for:
  - review scope collection
  - changed-line mapping
  - stack detection
  - markdown review brief generation
- focused reference set for:
  - review framework
  - output contract
  - false-positive control
  - security
  - TypeScript
  - backend and integrations
  - verification and operations
  - database changes
- synthesis prompt asset
- automated tests for helper behavior
- development and release documentation

### Changed

- simplified the skill layout for maintainability
- updated README into a more product-style landing page
- documented primary user-facing entrypoints

### Removed

- `references/language-specific.md`
- granular reviewer prompt sprawl
- several overly fragmented reference files in favor of merged guides
