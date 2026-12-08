<!-- markdownlint-disable-file MD033 MD045 -->
<div align="center">

# Awesome Skills

**Production-Grade Agent Skills Ecosystem Conforming to the Open Agent Skills Specification**

[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](LICENSE)
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![LINUX DO](https://img.shields.io/badge/Community-LINUX%20DO-2563eb.svg?style=flat-square&logo=linux&logoColor=white)](https://linux.do/)
[![Specification](https://img.shields.io/badge/Spec-Agent_Skills-8A2BE2.svg?style=flat-square)](https://docs.anthropic.com/)
[![Runtime Compatibility](https://img.shields.io/badge/Runtime-Codex_%7C_Claude_Code_%7C_ZCode_%7C_Cursor-blueviolet.svg?style=flat-square)]()
[![Tests](https://img.shields.io/badge/tests-8%20passed-brightgreen.svg?style=flat-square)]()

[English](./README.md) · [简体中文](./README.zh-CN.md) · [Choose a Skill](#choose-a-skill) · [Architecture](#architecture-and-design-principles) · [Quickstart](docs/usage/quickstart.md) · [Skill Matrix](docs/usage/skill-matrix.md) · [Installation](#install)

<br>

<p align="center">
  <b>Terminates context window exhaustion and prompt fragmentation across multi-agent engineering workflows.</b><br>
  Built strictly according to the open Agent Skills specification with roughly 100-token discovery footprints, isolated Git worktrees, and deterministic reproduction gates.<br>
  Provides 17 battle-tested modular skills spanning evidence-driven bugfixing, cross-NAT device tunneling, Apple Liquid Glass UI, and production-grade CI/CD code reviews.
</p>

</div>

---

## Acknowledgments: LINUX DO

This repository acknowledges the [LINUX DO](https://linux.do/) community. Engineering solutions throughout these packages—including log-first reproduction loops, code review criteria, and cross-NAT tunnel configurations—draw directly from technical sharing within the LINUX DO community.

---

## Problem Statement & Architecture Comparison

Agent skill ecosystems often suffer from two extremes: either monolithic prompt files that exhaust context windows with irrelevant tokens, or unstructured script collections lacking deterministic schemas, testing gates, and platform portability. Awesome Skills resolves this by adhering to the open Agent Skills specification with progressive disclosure:

| Evaluation Dimension | Awesome Skills Ecosystem | Ad-Hoc Prompt Dumps | Monolithic Multi-Agent Frameworks |
| :--- | :--- | :--- | :--- |
| **Token Footprint** | ~100 tokens per skill at discovery; progressive disclosure on invocation | Consumes thousands of prompt tokens unconditionally | High framework overhead and bloated system prompts |
| **Execution Isolation** | Branch-bound Git worktrees (`codex-agent-worktree-setup`) & loopback sandboxes | Executes in dirty working tree, risking accidental overwrites | Requires Docker containers or heavy VM runtimes |
| **Bugfix Discipline** | Mandatory failing evidence before modification (`evidence-driven-bugfix`) | Guess-and-check prompt loops without verification gates | Trial-and-error without structured evidence retention |
| **Cross-Platform Bridge** | Native Apple Liquid Glass, FRP STCP relays, EasyTier mesh, Android JNI | Limited to standard web/CLI hooks | Vendor-specific SDK lock-in |
| **Testing & Verification** | Deterministic unit tests + repository docs contract assertions | No testing or validation gates | Complex multi-tier integration test harness |

---

## Architecture and Design Principles

- Reproduction before modification: Packages such as `evidence-driven-bugfix` and `production-code-quality-review` require capturing reproducible failure evidence and root-cause verification before applying code changes.
- Progressive disclosure: Each package exposes only metadata during initial discovery, costing roughly 100 tokens per skill. Operational scripts and reference documentation load only when invoked.
- Process isolation: Packages such as `codex-agent-worktree-setup` bind agent executions to isolated Git worktrees, keeping branch state decoupled from the primary working directory.
- Modular distribution: Each skill is self-contained with dedicated documentation, reference materials, and optional automation scripts.

---

## Skill Categories

### Software Engineering and Quality Assurance

- [`evidence-driven-bugfix`](evidence-driven-bugfix/): Captures reproducible failure evidence, isolates root causes, and re-verifies post-fix state.
- [`production-code-quality-review`](production-code-quality-review/): Evaluates pull requests, merge readiness, and architecture-sensitive diffs.
- [`codex-agent-worktree-setup`](codex-agent-worktree-setup/): Creates branch-bound isolated Git worktrees for agent tasks.
- [`best-project-memory`](best-project-memory/): Maintains cross-session project context, decision logs, and handoff state.

### Networking and Infrastructure Operations

- [`cloudphone-adb-tunnel`](cloudphone-adb-tunnel/): Sets up FRP STCP relays and Termux keepalive for remote ADB and scrcpy connections to non-root Android cloud phones.
- [`windows-ssh-stcp`](windows-ssh-stcp/): Configures SSH access to NAT-isolated Windows machines over existing FRP STCP relays with loopback sshd.
- [`cue-sandbox`](cue-sandbox/): Lands a Cue sandbox over EasyTier TUN SSH, with India reverse-SSH as fallback and a Komari probe.
- [`muse-reverse-ssh`](muse-reverse-ssh/): Configures reverse SSH tunnels and VPS port forwarding with process keepalive.
- [`render-engine`](render-engine/): Guides 0-to-1 deployment of unprivileged Linux Web-Box containers on Render Free Tier from registration and repo fork to Caddy multiplexing and persistent ttyd+tmux sessions.

### UI Engineering and Assets

- [`awesome-ui-kit`](awesome-ui-kit/): Registry-first assembly across 284 React/Vue/Vanilla components (AI chat, RAG, agent ops, flagship Light/Dark glass backdrops, dashboards, billing, docs), SSR+Vite MPA hardening, and Playwright visual audits.
- [`gpui-liquid-glass`](gpui-liquid-glass/): Implements, repairs, and analyzes Apple Native Liquid Glass and vibrancy effects in Rust GPUI desktop applications.
- [`split-image-assets`](split-image-assets/): Splits source images into reusable asset packages with alpha masks, layers, metadata, and quality checks.

### Search, Knowledge Base, and Automation

- [`grok-search`](grok-search/): Executes web searches, URL content extraction, and site discovery via search APIs.
- [`huawei-cloud-gallery-publish`](huawei-cloud-gallery-publish/): One-click pipeline that generates a simple webpage with CodeArts ACP and publishes it to the Huawei Cloud Developer Works Gallery.
- [`obsidian-doc-router`](obsidian-doc-router/): Provides routing queries and anti-orphan documentation workflows for Obsidian vaults.
- [`phone-playwright`](phone-playwright/): Playwright-style mobile automation and AI mobile agent execution with semantic viewport distillation.
- [`yunzhi-cloudphone-checkin`](yunzhi-cloudphone-checkin/): Automates daily check-ins and cloud phone renewals via browser console, Chrome CDP, or HTTP CLI.

---

## Choose a Skill

| Skill | When to use | Best for | Docs |
| --- | --- | --- | --- |
| `awesome-ui-kit` | You are building or upgrading ANY web UI (AI chat, RAG, agent ops, flagship glass landing stages, dashboards, docs) | registry-first 284-component assembly, Light/Dark glass backdrops, Vite MPA & Playwright audits | [Guide](docs/usage/awesome-ui-kit.md) |
| `best-project-memory` | You need durable repo memory across long-running work | restoring context, recording decisions, keeping TODOs and handoffs current | [Guide](docs/usage/best-project-memory.md) |
| `cloudphone-adb-tunnel` | You need ADB/scrcpy to a non-root cloud phone over the internet | FRP STCP relay, Termux frpc deployment, phantom-process hardening | [Guide](docs/usage/cloudphone-adb-tunnel.md) |
| `codex-agent-worktree-setup` | You need an isolated Codex development thread bound to a branch | protected main worktrees, branch-bound agents, detached HEAD repair | [Guide](docs/usage/codex-agent-worktree-setup.md) |
| `cue-sandbox` | You need Cue on EasyTier mesh SSH with India reverse-SSH as fallback | TUN `.81`, two-keypair SSH, Komari probe, overlay mining | [Guide](docs/usage/cue-sandbox.md) |
| `evidence-driven-bugfix` | You need a real bugfix loop instead of a guess-fix | logs-first debugging, failing evidence, root cause, re-verification | [Guide](docs/usage/evidence-driven-bugfix.md) |
| `gpui-liquid-glass` | You are implementing or debugging Apple Liquid Glass in Rust GPUI | NSGlassEffectView, vibrancy fallback, transparent window synthesis, layout sync | [Guide](docs/usage/gpui-liquid-glass.md) |
| `grok-search` | You need live web access instead of offline knowledge | web search, current facts, URL reading, site page discovery | [Guide](docs/usage/grok-search.md) |
| `huawei-cloud-gallery-publish` | You need a simple webpage published to the Huawei Cloud Developer Works Gallery | CodeArts ACP page gen, DevBridge tunnel, GitCode push, one-confirmation camp publish | [Guide](docs/usage/huawei-cloud-gallery-publish.md) |
| `muse-reverse-ssh` | You need a machine without a public IP reachable over SSH from the internet | reverse SSH tunnels, VPS port forwarding, tunnel keepalive | [Guide](docs/usage/muse-reverse-ssh.md) |
| `obsidian-doc-router` | You are reading/writing Obsidian vault ops notes or topologies | router-first queries, anti-orphan documentation workflow | [Guide](docs/usage/obsidian-doc-router.md) |
| `phone-playwright` | You need Playwright-style mobile automation or an AI mobile agent | semantic pruning, auto-waiting state machine, warm-cache fast dispatch, scroll-into-view, MCP server | [Guide](docs/usage/phone-playwright.md) |
| `production-code-quality-review` | You want a production-minded review of changes | PR review, merge readiness, architecture-sensitive diffs | [Review Workflows](docs/usage/review-workflows.md) |
| `render-engine` | You need 0-to-1 deployment and connection of a Web-Box on Render Free Tier | from-scratch Render registration, repo fork, Caddy multiplexing, ttyd+tmux sessions | [Guide](docs/usage/render-engine.md) |
| `split-image-assets` | You need to turn one image into reusable package assets | masks, transparent layers, previews, metadata, QA | [Guide](docs/usage/split-image-assets.md) |
| `windows-ssh-stcp` | You need SSH to a Windows host with no inbound public port | reuse an existing frps over STCP, loopback-only sshd, NSSM keepalive | [Guide](docs/usage/windows-ssh-stcp.md) |
| `yunzhi-cloudphone-checkin` | You need automated check-in and cloud phone renewal for Yunzhi Cloudphone | browser console one-click script, Chrome CDP automation, direct CLI | [Guide](docs/usage/yunzhi-cloudphone-checkin.md) |

If you are not sure which one to use, go straight to the [Skill Matrix](docs/usage/skill-matrix.md).

---

## Recommended Starting Points

- I do not know which skill to use: [Skill Matrix](docs/usage/skill-matrix.md)
- I want the fastest install path: [Quickstart](docs/usage/quickstart.md)
- I prefer Chinese docs: [中文说明](docs/zh/README.zh-CN.md)
- I want a repo walkthrough first: [Golden Path](docs/usage/golden-path.md)
- I want to review code changes: [Review Workflows](docs/usage/review-workflows.md)
- I want real-world usage examples: [Examples](docs/usage/examples.md)

---

## Install

Agent discovery paths depend on the target runtime:

| Client | User Scope | Workspace Scope |
| --- | --- | --- |
| OpenAI Codex / ZCode | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Cursor / Windsurf / Gemini CLI | `~/.agents/skills/` | `.agents/skills/` |

### Installation Command

Copy the selected package directory into the agent discovery path:

```bash
mkdir -p ~/.agents/skills
cp -R <skill-folder> ~/.agents/skills/
```

Restart the agent or reload skills to complete package discovery.

For assistance choosing packages, refer to the [Skill Matrix](docs/usage/skill-matrix.md).

### Package Directory Structure

Each skill conforms to the standard layout:

```text
<skill-name>/
├── SKILL.md          # Frontmatter metadata and usage instructions
├── scripts/          # Deterministic scripts and CLI entrypoints
├── references/       # API specifications and technical reference docs
└── assets/           # Configuration files, templates, and static resources
```

---

## Docs

- [Quickstart](docs/usage/quickstart.md) — Fast installation and verification guide
- [Skill Matrix](docs/usage/skill-matrix.md) — Feature comparison and routing matrix
- [FAQ](docs/usage/faq.md) — Frequently asked questions
- [Troubleshooting](docs/usage/troubleshooting.md) — Issue diagnostics and resolution
- [Review Workflows](docs/usage/review-workflows.md) — Production code review procedures
- [Examples](docs/usage/examples.md) — Concrete usage examples
- [Chinese Overview](docs/zh/README.zh-CN.md) — Localized Chinese documentation portal
- [Release Notes](docs/releases/README.md) — Version history and release notes

---

## Repository Layout

```text
awesome-ui-kit/                     Registry-first 284-component web UI assembly & Playwright visual audit kit
best-project-memory/                Cross-session project memory, decisions, and handoffs
cloudphone-adb-tunnel/              FRP STCP relay for non-root Android cloud phone ADB
codex-agent-worktree-setup/         Branch-bound isolated Git worktrees for agent threads
cue-sandbox/                        Cue EasyTier TUN SSH, India fallback, Komari probe
evidence-driven-bugfix/             Evidence-first reproduction and bugfix loop
grok-search/                        Web search, fact verification, and URL inspection
huawei-cloud-gallery-publish/       One-click publish of simple webpages to Huawei Cloud gallery
muse-reverse-ssh/                   Reverse SSH tunnels and VPS port forwarding keepalive
obsidian-doc-router/                Obsidian vault documentation router and updates
phone-playwright/                   Playwright-style mobile automation and AI mobile agent
production-code-quality-review/     Production-focused pull request review and diff audit
render-engine/                      Render.com unprivileged container setup, Caddy & ttyd
split-image-assets/                 Image asset decomposition, alpha masks, and packaging
windows-ssh-stcp/                   Windows SSH over FRP STCP with NSSM keepalive
yunzhi-cloudphone-checkin/          Yunzhi cloud phone daily check-in and automated renewal
docs/usage/                         Guides, matrix, troubleshooting, and examples
docs/zh/                            Chinese landing page and localized guides
docs/releases/                      Release notes and changelogs
docs/superpowers/                   Design specifications and implementation plans
tests/                              Repository-level regression test suite
```

---

## Contributing

1. Verify that new packages adhere to the Agent Skills specification with a valid `SKILL.md` frontmatter.
2. Add regression tests under the package `tests/` directory.
3. Register new packages in `docs/usage/skill-matrix.md` and repository tables.
4. Run the repository documentation test suite:
   ```bash
   python3 -m unittest discover tests -v
   ```

---

## For Maintainers

- Run repository-level docs checks with `python3 -m unittest discover tests -v`
- Run package tests from the relevant skill directory before release work
- Maintain Grok Search from `grok-search/` in this repository; local installed copies are downstream deployments
- Keep release history in [docs/releases/README.md](docs/releases/README.md)
- Keep design and implementation history in `docs/superpowers/` and `docs/dev/`
