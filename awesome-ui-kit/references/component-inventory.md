# Awesome UI Kit — v3.19.0 Component Inventory & Access Guide

> 对齐 [`awesome-ui`](https://github.com/dengyie/awesome-ui) **v3.19.0**（284 组件条目 × 3 端 = 852 源文件 · 15 主分类 · 43 分面 tags）。
> 本清单按**实际业务场景高频度**分组速查，避免盲扫 284 条；全量 Props 与 Vanilla Custom Element 签名请以 `llms.txt` 与 `tools/query_registry.py` 实时为准。

## 目录
- [一、快速获取通道（Local · GitHub）](#一快速获取通道local--github)
- [二、按场景高频核心组件清单](#二按场景高频核心组件清单)
  - [1. 旗舰落地页、视觉材质与全站氛围背景](#1-旗舰落地页视觉材质与全站氛围背景)
  - [2. 控制台壳层、导航、筛选与数据表](#2-控制台壳层导航筛选与数据表)
  - [3. 图表、健康遥测与计费配额](#3-图表健康遥测与计费配额)
  - [4. 表单、认证、浮层与反馈态](#4-表单认证浮层与反馈态)
  - [5. AI 对话、RAG、Agent 运维与文档中心](#5-ai-对话ragagent-运维与文档中心)
- [三、三端路径映射规则](#三三端路径映射规则)

---

## 一、快速获取通道（Local · GitHub）

| 来源 | 地址 / 用法 | 适用场景 |
|---|---|---|
| **本地仓库副本** | `<awesome-ui-repo>/<stack>/<Component>.<ext>` | 本地开发直接 Read / Copy（先 `git pull --ff-only`） |
| **本地语义检索** | `cd <awesome-ui-repo> && python -I tools/query_registry.py --search "<词>"` | 英文同义词 / 中文别名 / 中文动词 / props / events / 相似推荐 |
| **GitHub 机器索引** | `https://raw.githubusercontent.com/dengyie/awesome-ui/main/llms.txt`（及 `registry/components.json`） | 无本地 clone 时的权威索引检索（~142 KB） |
| **GitHub Raw 源码** | `https://raw.githubusercontent.com/dengyie/awesome-ui/main/<stack>/<Component>.<ext>` | 直接拉取最新提交的 React / Vue / Vanilla 单文件源码 |

> ⚠️ 严禁拉取 ~4.7 MB 的 `llms-full.txt` 做日常选型检索；复制任何带图标组件时**务必同目录复制 `UiIcon`（React 仅具名导出 `{ UiIcon }` / Vue `<UiIcon />` / Vanilla `uiIcon(..., { className })`）**。

---

## 二、按场景高频核心组件清单

### 1. 旗舰落地页、视觉材质与全站氛围背景
| `#` | 组件名 | 分类 | 核心用途与落地注意点 |
|---|---|---|---|
| `0` | `UiIcon` | primitives | 全库统一零依赖 SVG 图标（**React 仅具名导出**，禁止写默认导入） |
| `235` | `AmberEmbersBackdrop` | theming | 暖金微粒余烬 Canvas 2D 背景（单次根挂载，支持浅色 `source-over` 调优与降帧） |
| `236` | `DriftEmbersBackdrop` | theming | 冷灰离散漂浮 Canvas 2D 背景（适合登录态/深邃工作台切换） |
| `219` | `PointerRipples` | theming | WebGL 流体指针涟漪（须配 `lightMode` 与 `idleMs` 静止休眠） |
| `220` | `FluidContourBackdrop` | theming | SVG/WebGL 流体墨线背景 |
| `216` | `LiquidGlass` | theming | 液态折射玻璃容器（`capsule`/`card`/`sidebar`；勿再嵌进同材质玻璃容器） |
| `218` | `SpotlightGlareCard` | theming | 指针追光 + 轻微 3D 倾斜交互卡片 |
| `221` | `PaperTheme` | theming | Warm Atelier 纸墨语义 CSS 变量集（`paper-theme.*`，天然明暗双模） |
| `217` | `AnimatedCounter` | data-display | 视口触发滚动数字计数（**快速滚过需按 `boundingClientRect?.bottom <= 0` 直接落定目标值**） |
| `234` | `StatsBand` | data-display | 2–4 列大字指标横带（配真实 `AnimatedCounter`，禁止假数值） |
| `232` | `BentoFeatureGrid` | content | 1/2 跨列能力特性 Bento 网格 |
| `233` | `LogoCloud` | content | 合作品牌 / 适配生态展示墙（尊重项目自有 Logo 资产优先） |
| `50` | `HeroSection` | content | 通用居左/居中营销 Hero（被定制旗舰舞台替换时务必删掉避免孤儿文件） |
| `51` / `93` | `FooterSection` / `SiteFooter` | content | 公开站点页脚与版权导航 |

### 2. 控制台壳层、导航、筛选与数据表
| `#` | 组件名 | 分类 | 核心用途 |
|---|---|---|---|
| `64` / `79` | `Navbar` / `SideNav` | layout | 公开页顶栏 vs 登录态控制台侧栏（严格分壳隔离） |
| `80` | `PageHeader` | layout | 带返回链、主操作区与副描述的标准页头 |
| `114` | `StatusCountTabs` | layout | 带实时状态计数的齐平选项卡（如全部/可用/存疑/异常） |
| `55`–`56` / `60`–`61` | `Tabs` / `Accordion` / `Breadcrumb` / `Pagination` | layout | 页内切换、FAQ 折叠、面包屑、带 `totalCount` 的真实服务端分页 |
| `72` | `ProfileHeader` | primitives | 成员档案头（勿用彩色 Banner 截断头像；配极简顶边高光与齐平卡片） |
| `96` | `FilterToolbar` | primitives | 检索 + 分类/状态下拉 + 可移除筛选 Tag 芯片 |
| `265` | `SegmentedControl` | primitives | `pill`/`underline` 分段单选切换器（`radiogroup` 语义） |
| `70` | `Tag` | primitives | 紧凑状态/数值胶囊（`tone`: indigo/emerald/amber/rose/neutral） |
| `32` | `StatCard` | data-display | 带 `delta` 与真实历史 `trend` 折线的关键指标卡 |
| `33` | `DataTable` | data-display | 可排序、行选择、批量胶囊与行内编辑表格 |
| `190` | `AuditLogTable` | data-display | 带趋势条的审计日志表格（配合真实分页，禁止灰置分页行） |
| `188` | `EventTagGrid` | content | 结构化键值详情标签网格（适合 `SideDrawer` 展示对象/事件详情） |
| `86` | `ResourceList` | data-display | 下载/配置/文档资源条目列表 |

### 3. 图表、健康遥测与计费配额
| `#` | 组件名 | 分类 | 核心用途 |
|---|---|---|---|
| `271` | `ActivityRings` | charts | 同心圆环进度（Dashboard 配额/多指标概览，含零目标防呆） |
| `77` | `MetricStrip` | charts | 顶部轻量延迟/在线率摘要指标条 |
| `87` | `SegmentBreakdownBars` | charts | 多分类占比堆叠横条 |
| `88`–`91` / `251` | `TargetGauge` / `HealthDonutStats` / `ForecastTrendChart` / `GroupedBarCompare` / `MetricLineChart` | charts | 仪表盘目标进度、环形健康分布、每日用量折线/柱图 |
| `38` / `66` / `73` | `UpgradePromptCard` / `UsageMeter` / `BillingPanel` | billing | 配额阈值条（无限配额 `quota=0` 时显式渲染不限量文本） |
| `247`–`249` / `252`–`253` | `SeatBillingTable` / `CreditBalanceCard` / `SpendTrendChart` / `PaywallDialog` / `TrialExpiryNotice` | billing | 席位、余额、账单走势、付费墙与挽留闭环 |

### 4. 表单、认证、浮层与反馈态
| `#` | 组件名 | 分类 | 核心用途 |
|---|---|---|---|
| `35` / `128` / `129` | `AuthForm` / `AuthGatePrompt` / `AuthSplitPanel` | forms | 登录/注册与鉴权分屏面板（匿名登录页禁止泄露内部标识或强制暗色锁） |
| `83` | `FormField` | forms | 带标签、校验错误与辅助说明的表单项 |
| `37` | `OnboardingChecklist` | forms | 新手任务引导清单（支持本地持久化勾选状态） |
| `68` | `Stepper` | primitives | 4 步/多步接入流程指示器 |
| `20` | `CommandPalette` | overlays | `Ctrl+K` / `Cmd+K` 全局命令与跳转面板 |
| `39` / `46` / `71` | `ConfirmDialog` / `SideDrawer` / `Modal` | overlays | 危险重置二次确认（支持关键词输入门控）、右滑详情抽屉与模态框 |
| `10` | `ThemeToggle` | theming | `auto` / `light` / `dark` 三态主题切换（防闪屏 head 脚本 + localStorage 同步） |
| `11` / `21` / `27` / `62` / `229` | `StatusIndicator` / `ToastStack` / `EmptyState` / `AlertBanner` / `NoResultsState` | feedback | 在线点、右下堆叠通知、空态/无检索命中占位、顶部状态横幅 |

### 5. AI 对话、RAG、Agent 运维与文档中心
| `#` | 组件名 | 分类 | 核心用途 |
|---|---|---|---|
| `1`–`9` | `ChatPromptInput`, `StreamMarkdown`, `ThinkingBlock`, `ToolCallBadge`, `SourcesCitation`, `AutoScrollAnchor`, `ArtifactCanvas`, `MessageActionToolbar`, `PromptChips` | ai-chat / artifacts | AI 对话流、思维链折叠、RAG 引文与即时预览画布核心九件套 |
| `22`–`24` / `28` / `30` / `34` | `ChatSessionList`, `DiffViewer`, `ToolApprovalCard`, `AgentStepTimeline`, `AgentTaskChecklist`, `AgentRunLog` | agent-ops / artifacts | 会话历史、代码对比、人工审批与步骤轨迹 |
| `237` / `239` / `241`–`243` | `McpConnectPanel`, `AgentErrorRecovery`, `AgentEnvVarEditor`, `AgentScheduleEditor`, `AgentGuardrailViolationCard` | agent-ops | MCP 接入、异常恢复、环境变量、定时与护栏运维面板 |
| `17` / `196` / `203` / `213` | `CodeBlock`, `ApiReferenceViewer`, `DocsPageLayout`, `HelpCenterHome` | ai-artifacts / content | 带 TOC 侧栏的文档页（勿丢 `[data-docspage-toc]`）、API 调试与代码高亮卡 |

---

## 三、三端路径映射规则

- **React (TSX)**：`react/<Component>.tsx` ＋ `react/UiIcon.tsx`（`PaperTheme` 为 `react/paper-theme.css` / `.ts`）
- **Vue 3 (SFC)**：`vue/<Component>.vue` ＋ `vue/UiIcon.vue`
- **Vanilla (Web Components)**：`vanilla/<Component>.js` ＋ `vanilla/UiIcon.js`
- 每增加依赖或选用组件前，可在 `<awesome-ui-repo>` 运行：
  ```bash
  python -I <awesome-ui-repo>/tools/query_registry.py --name <Component>
  ```
  获知准确描述、分类、tags、props 列表、事件列表及三端相对路径。
