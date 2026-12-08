# awesome-ui-kit 使用指南

`awesome-ui-kit` 专门指导 AI 编程助手（Cursor、Claude Code、Codex、Pi、Gemini CLI 等）在编写任何界面代码前先检索 [`awesome-ui`](https://github.com/dengyie/awesome-ui)（**v3.19.0**，**284 组件条目 × React / Vue 3 / Vanilla 三端 = 852 单文件组件**），严格遵循“先查后用、项目自有品牌资产优先”与生产级工程硬化规范来装配现代 Web 前端。

## 核心能力

- **强制第零步 Registry 检索**：支持通过 `tools/query_registry.py`（中英文别名、属性、事件、相似组件推荐）或上游 `llms.txt` / `registry/components.json` 精准选型，禁止重复手写已有 UI 原语。
- **AI 对话、推理链、RAG 与 Agent 运维**：覆盖 `ChatPromptInput`、`StreamMarkdown`、`ThinkingBlock`、`ToolCallBadge`、`SourcesCitation`、`ArtifactCanvas`、`TraceSpanWaterfall` 与 `McpConnectPanel`。
- **旗舰营销舞台与全站 Light/Dark 氛围背景**：内置全站单挂载 `SiteAmbientBackdrop`（`AmberEmbersBackdrop` + `PointerRipples` 明暗双模与低功耗自适应）、`LiquidGlass`、`SpotlightGlareCard`、`AnimatedCounter`（含快速滚动越界兜底）与 `SegmentedControl` 状态联动。
- **控制台、计费、文档与工程硬化落地**：涵盖 `SideNav` / `Navbar` 严格分壳、`DataTable` / `AuditLogTable` 真实分页与零假数据、Vite MPA `base` 与 `manualChunks` 分片隔离、无指纹分片 `Cache-Control: private, no-cache` 防 CDN 缓存串版，以及 4 象限 Playwright Chromium 真机视觉巡检。
- **跨框架 1:1 对齐**：React (TSX，注意 `UiIcon` 仅具名导出)、Vue 3 (SFC)、Vanilla Web Components（传 `className` 与空值显式判空）。

## 相关文档

- 返回 [Skill Matrix](../usage/skill-matrix.md)
- 返回 [中文快速开始](quickstart.zh-CN.md)
- 英文说明：[awesome-ui-kit Usage Guide](../usage/awesome-ui-kit.md)
