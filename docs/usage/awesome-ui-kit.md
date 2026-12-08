# awesome-ui-kit Usage Guide

The `awesome-ui-kit` skill guides AI coding assistants (Cursor, Claude Code, Codex, Pi, Gemini CLI) to assemble production-grade, AI-native, and general SaaS web interfaces using 284 atomic, zero-blackbox single-file components (React / Vue 3 / Vanilla Web Components) from [`awesome-ui`](https://github.com/dengyie/awesome-ui) (`v3.19.0`).

It enforces a **registry-first gate** before writing any UI code, preserves **project-owned brand assets**, and ships a **production hardening playbook** covering dual-mode Light/Dark glassmorphism backdrops, SSR + Vite MPA route code-splitting, CDN cache safety (`Cache-Control: private, no-cache`), and 4-quadrant Playwright Chromium visual verification.

## Core Capabilities

- **Registry-First Discovery (284 × 3 Stacks)**: Lookup components across 15 categories via `tools/query_registry.py` (English/Chinese aliases, props, events, similarity) or upstream `llms.txt` / `registry/components.json` before authoring custom UI.
- **AI Chat, Reasoning, RAG & Artifacts**: `ChatPromptInput`, `StreamMarkdown`, `ThinkingBlock`, `ToolCallBadge`, `SourcesCitation`, `ArtifactCanvas`, `AutoScrollAnchor`, `TraceSpanWaterfall`, and `McpConnectPanel`.
- **Flagship Landing, Ambient Glass & Backdrops**: Single-mount `SiteAmbientBackdrop` (`AmberEmbersBackdrop`, `PointerRipples` with automatic `lightMode` and low-power throttling), `LiquidGlass`, `SpotlightGlareCard`, `AnimatedCounter`, `StatsBand`, `BentoFeatureGrid`, and `SegmentedControl`.
- **Production Consoles, Billing & Docs**: `SideNav`, `Navbar`, `DataTable`, `AuditLogTable`, `FilterToolbar`, `ActivityRings`, `UsageMeter`, `PricingTable`, `HelpCenterHome`, and `DocsPageLayout`.
- **Hardening & Visual QA Recipes (A–K / 1–7)**: Zero fake data, deterministic cross-OS Vite `manualChunks`, unversioned ESM chunk `private, no-cache` headers against edge CDN staleness, and `desktop/mobile × light/dark` Playwright audits.

## Quick Example

```tsx
import { ChatPromptInput } from "@/components/awesome-ui/ChatPromptInput";
import { StreamMarkdown } from "@/components/awesome-ui/StreamMarkdown";
import { ThinkingBlock } from "@/components/awesome-ui/ThinkingBlock";
import { AutoScrollAnchor } from "@/components/awesome-ui/AutoScrollAnchor";
```

## Related

- Back to [Skill Matrix](skill-matrix.md)
- Back to [Quickstart](quickstart.md)
- Chinese guide: [中文使用指南](../zh/awesome-ui-kit.zh-CN.md)
