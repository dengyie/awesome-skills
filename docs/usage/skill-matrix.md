# Skill Matrix

Use this page when the fastest question is: "Which skill should I use first?"

For installation only, use the [Quickstart](quickstart.md).

## Quick Matrix

| Skill | When to use | Best for | Avoid when | Typical outputs | Docs |
| --- | --- | --- | --- | --- | --- |
| `awesome-ui-kit` | You are building or upgrading ANY web UI (AI chat/RAG/canvas/agent consoles, flagship landing stages, Light/Dark glass backdrops, dashboards, billing, docs) | registry-first 284-component assembly across React/Vue/Vanilla, SSR+Vite MPA hardening, Playwright visual audits | you only need backend APIs with zero web UI | assembled production pages, copy-ready component files, verified 4-quadrant UI audits | `docs/usage/awesome-ui-kit.md` |
| `best-project-memory` | You need durable project continuity across sessions | restoring context, keeping TODOs current, recording decisions, leaving handoffs | the work is a one-shot task with no continuity value | updated `.codex-memory/` files, session summaries, handoffs | `docs/usage/best-project-memory.md` |
| `cloudphone-adb-tunnel` | You need ADB/scrcpy to a non-root Android cloud phone from anywhere | FRP STCP tunnels, Termux frpc keepalive, Android 13 hardening | the device is on the same LAN, or you need HTTPS/browser access to the phone | registered tunnel, `adb devices` showing `device`, hardened device | `docs/usage/cloudphone-adb-tunnel.md` |
| `codex-agent-worktree-setup` | You need a Codex-visible process isolated from the primary checkout | branch-bound worktrees, protected main branches, detached HEAD repair | you only need a branch in the current checkout or no new Codex thread was requested | Codex thread, isolated worktree, verified branch mapping | `docs/usage/codex-agent-worktree-setup.md` |
| `cue-sandbox` | You need Cue on EasyTier mesh SSH, with India reverse-SSH only as fallback | TUN overlay login, two-keypair SSH, Komari probe, overlay mining | the host already has inbound public SSH, or you only need a generic reverse tunnel (`muse-reverse-ssh`) | working `ssh mesh-cue`, TUN `.81`, probe online, overlay pool if mining | `docs/usage/cue-sandbox.md` |
| `evidence-driven-bugfix` | You need a truthful bugfix workflow | logs-first debugging, failing evidence, root cause, minimal fix, fresh verification | you only want review feedback or feature planning | failing evidence chain, root-cause statement, verified fix or blocker | `docs/usage/evidence-driven-bugfix.md` |
| `gpui-liquid-glass` | You are implementing or debugging Apple Liquid Glass in Rust GPUI | NSGlassEffectView, vibrancy fallback, transparent window synthesis, layout sync | you are building web UI components (use `awesome-ui-kit`) or standard non-glass desktop layouts | native glass views, synchronized geometry, verified sampling | `docs/usage/gpui-liquid-glass.md` |
| `grok-search` | You need live web access instead of offline knowledge | current facts, reading a known URL, discovering pages on a site | the answer is stable offline knowledge or lives in local code | search answer with merged sources, fetched page content, candidate URLs | `docs/usage/grok-search.md` |
| `huawei-cloud-gallery-publish` | You need a simple webpage published to the Huawei Cloud Developer Works Gallery | CodeArts ACP page gen, DevBridge tunnel, GitCode push, one-confirmation camp publish | you need CI/CD repeat publishing, a large multi-service project, or the sibling Huawei skills are absent | published gallery work URL, GitCode repo, live tunnel URL | `docs/usage/huawei-cloud-gallery-publish.md` |
| `muse-reverse-ssh` | You need a machine without a public IP reachable over SSH from the internet | reverse SSH tunnels, VPS port forwarding, tunnel keepalive supervision | the machine already has a public IP or you need HTTPS/browser access | working public SSH endpoint, keepalive supervisor, verification results | `docs/usage/muse-reverse-ssh.md` |
| `obsidian-doc-router` | You need accurate ops facts or are writing docs in an Obsidian vault | router-first queries, anti-orphan documentation workflow | the query is unrelated to your vault or ops notes | verified ops answers with cited notes, anti-orphan canonical entries | `docs/usage/obsidian-doc-router.md` |
| `phone-playwright` | You need Playwright-style mobile automation or an AI mobile agent | semantic pruning, auto-waiting state machine, warm-cache fast dispatch, scroll-into-view, MCP server | you are automating desktop web browsers or remote cloudphone reverse SSH tunnels | compact semantic snapshots, deterministic actions, verified UI workflows | `docs/usage/phone-playwright.md` |
| `production-code-quality-review` | You need production-minded judgment on changed code | PR review, diff triage, merge readiness, architecture-sensitive review | you need implementation or debugging instead of review | review brief, findings, risk summary, verification guidance | `docs/usage/quickstart.md`, `docs/usage/review-workflows.md` |
| `render-engine` | You need 0-to-1 deployment and connection of a Web-Box on Render Free Tier | from-scratch Render registration, repo fork, Caddy multiplexing, ttyd+tmux sessions | you have full root/kernel privileges and prefer native kernel TUN and systemd | running Render service, persistent Web terminal, smoltcp mesh access, verified metrics | `docs/usage/render-engine.md` |
| `split-image-assets` | You need reusable assets instead of one flat image | object layers, masks, previews, asset manifests, QA evidence | you only need a quick crop or a fully automatic segmenter | transparent PNGs, masks, `metadata.json`, `qa_report.md`, previews | `docs/usage/split-image-assets.md` |
| `windows-ssh-stcp` | You need SSH to a Windows host that has no inbound public port | reusing an existing frps over STCP, loopback-only OpenSSH, NSSM keepalive | the host is on the same LAN, you need browser/HTTPS access, or no frps exists yet | working SSH over `127.0.0.1:2222`, supervised frpc on both ends, loopback-only sshd | `docs/usage/windows-ssh-stcp.md` |
| `yunzhi-cloudphone-checkin` | You need daily check-in and cloud phone space benefit card renewal for Yunzhi Cloudphone | browser console one-click script, Chrome CDP automation, direct CLI, 100% WAF pass | you need ADB/scrcpy tunnel management on the device (use `cloudphone-adb-tunnel`) | auto-claimed 2-day space card, renewed active cloud phone expiration | `docs/usage/yunzhi-cloudphone-checkin.md` |

## Pick By Problem Type

- Need registry-first web UI assembly, Light/Dark glass backdrops, AI/Agent interfaces, dashboards, or Playwright visual audits: `awesome-ui-kit`
- Need continuity and handoff discipline: `best-project-memory`
- Need ADB or screen mirroring to a cloud phone over the internet: `cloudphone-adb-tunnel`
- Need an isolated Codex thread or detached worktree repaired: `codex-agent-worktree-setup`
- Need Cue on EasyTier mesh SSH with India reverse-SSH as fallback: `cue-sandbox`
- Need a bug fixed through evidence and verification: `evidence-driven-bugfix`
- Need Apple Liquid Glass or vibrancy in a Rust GPUI desktop app: `gpui-liquid-glass`
- Need current web facts, a specific page read, or a site's pages discovered: `grok-search`
- Need a simple webpage published to the Huawei Cloud Developer Works Gallery: `huawei-cloud-gallery-publish`
- Need a production review of changed code: `production-code-quality-review`
- Need a source image turned into reusable package assets: `split-image-assets`
- Need a generic reverse SSH tunnel for a machine without a public IP: `muse-reverse-ssh`
- Need router-first vault reading or anti-orphan doc recording: `obsidian-doc-router`
- Need mobile device automation, semantic pruning, or AI-native mobile interaction: `phone-playwright`
- Need 0-to-1 Web-Box deployment on Render Free Tier from registration to persistent terminal: `render-engine`
- Need SSH into a Windows host that cannot accept inbound connections: `windows-ssh-stcp`
- Need automated daily check-in or space renewal for Yunzhi Cloudphone: `yunzhi-cloudphone-checkin`

## Pick By Expected Output

- assembled production pages, copy-ready component files, Playwright visual audits: `awesome-ui-kit`
- `.codex-memory/` updates, durable TODOs, handoff notes: `best-project-memory`
- working ADB tunnel to a non-root cloud phone, verified hardening: `cloudphone-adb-tunnel`
- Codex thread, isolated worktree, verified branch mapping: `codex-agent-worktree-setup`
- working `ssh mesh-cue`, TUN `.81`, Komari probe online: `cue-sandbox`
- failing evidence, root cause, verified repair: `evidence-driven-bugfix`
- native glass views, synchronized geometry, verified sampling: `gpui-liquid-glass`
- search answer with cited sources, page content, candidate URLs: `grok-search`
- published gallery work URL, GitCode repo, live tunnel URL: `huawei-cloud-gallery-publish`
- review findings and merge-readiness guidance: `production-code-quality-review`
- 0-to-1 deployed Render Web-Box, persistent ttyd+tmux session, verified smoltcp mesh: `render-engine`
- working public SSH endpoint, keepalive supervisor, verification results: `muse-reverse-ssh`
- verified ops answers, anti-orphan canonical docs: `obsidian-doc-router`
- compact mobile snapshots, auto-waited clicks, deterministic UI interactions: `phone-playwright`
- transparent assets, masks, previews, QA report: `split-image-assets`
- SSH to a NAT-bound Windows host through an existing frps, with sshd kept on loopback: `windows-ssh-stcp`
- claimed 2-day cloudphone space card and renewed active device: `yunzhi-cloudphone-checkin`

## Prompt Starters

`awesome-ui-kit`

```text
Use $awesome-ui-kit to check the awesome-ui component registry first, assemble or upgrade this web UI with verified single-file components, apply Light/Dark ambient glass and bundle hardening, and verify visually across light/dark and desktop/mobile.
```

`best-project-memory`

```text
Use $best-project-memory to restore this repo's current objective, decisions, active TODOs, and latest session summary before I continue.
```

`codex-agent-worktree-setup`

```text
Use $codex-agent-worktree-setup to create an isolated Codex worktree on the requested branch while keeping the primary main worktree unchanged.
```

`cue-sandbox`

```text
Use $cue-sandbox to land this Cue host over EasyTier mesh SSH. Probe the machine first, collect missing inputs once, skip vault if unavailable, and skip mining unless I ask.
```

`evidence-driven-bugfix`

```text
Use $evidence-driven-bugfix to fix this failure by first capturing logs, securing failing evidence, tracing the root cause, and only reporting success after fresh verification.
```

`gpui-liquid-glass`

```text
Use $gpui-liquid-glass to implement Apple Native Liquid Glass for our GPUI sidebar with desktop background sampling, layout sync, and legacy macOS vibrancy fallback.
```

`grok-search`

```text
Use $grok-search to find the current answer to this question and give me the sources you relied on.
```

`huawei-cloud-gallery-publish`

```text
Use $huawei-cloud-gallery-publish to generate a simple Hello World webpage with CodeArts ACP and publish it to the Huawei Cloud Developer Works Gallery, submitting to the running challenge camp.
```

`muse-reverse-ssh`

```text
Use $muse-reverse-ssh to expose this machine without a public IP as a publicly reachable SSH server through a reverse SSH tunnel via my VPS.
```

`obsidian-doc-router`

```text
Use $obsidian-doc-router to query our infrastructure topology or record a newly deployed service without creating orphan notes.
```

`phone-playwright`

```text
Use $phone-playwright to inspect the current mobile screen on 192.168.1.3:43037, click the settings button with auto-waiting, and scroll down to 'About phone'.
```

`production-code-quality-review`

```text
Use $production-code-quality-review to review this change for production correctness, robustness, and merge readiness.
```

`render-engine`

```text
Use $render-engine to guide me through 0-to-1 registration on Render, Forking the repo, deploying the container, and connecting to the persistent terminal and mesh.
```

`split-image-assets`

```text
Use $split-image-assets to turn this source image into a reusable asset package with transparent layers, masks, previews, metadata, and QA.
```

`windows-ssh-stcp`

```text
Use $windows-ssh-stcp to reach this Windows machine over SSH through my existing frps, without opening a new public port or exposing sshd beyond loopback.
```

`yunzhi-cloudphone-checkin`

```text
Use $yunzhi-cloudphone-checkin to automatically claim the daily login cloud phone space benefit card and renew the running cloud device.
```

## Go Next

- Need install help: [Quickstart](quickstart.md)
- Need examples: [Examples](examples.md)
- Need repo-wide guidance: [Golden Path](golden-path.md)
- Need troubleshooting: [Troubleshooting](troubleshooting.md)
