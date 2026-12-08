<!-- markdownlint-disable-file MD033 MD045 -->
<div align="center">

# Awesome Skills 中文说明

**遵循 Agent Skills 开放规范的工业级智能体技能生态与工程工作流矩阵**

[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](../../LICENSE)
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![LINUX DO](https://img.shields.io/badge/Community-LINUX%20DO-2563eb.svg?logo=linux&logoColor=white)](https://linux.do/)
[![Specification](https://img.shields.io/badge/Spec-Agent_Skills-8A2BE2.svg?style=flat-square)](https://docs.anthropic.com/)
[![Runtime Compatibility](https://img.shields.io/badge/Runtime-Codex_%7C_Claude_Code_%7C_ZCode_%7C_Cursor-blueviolet.svg?style=flat-square)]()
[![Tests](https://img.shields.io/badge/tests-8%20passed-brightgreen.svg?style=flat-square)]()

[English](../../README.md) · [简体中文](README.zh-CN.md) · [选择 Skill](#选择-skill) · [设计原则](#核心设计原则) · [快速开始](quickstart.zh-CN.md) · [技能路由矩阵](../usage/skill-matrix.md) · [安装指引](#安装)

<br>

<p align="center">
  <b>彻底终结多智能体工程工作流中上下文窗口过度膨胀与提示词碎片化的混乱困境。</b><br>
  严格遵循开放 Agent Skills 规范构建，具备约 100-token 极简发现指纹、分支绑定的独立 Git 工作树与确定性失败证据复验门禁。<br>
  提供 17 个经生产环境严苛验证的模块化 Skill，覆盖证据驱动缺陷修复、跨 NAT 设备隧道穿透、Apple Liquid Glass 视效以及工业级代码审查。
</p>

</div>

---

## 致谢：LINUX DO

本项目致谢 [LINUX DO](https://linux.do/) 社区。自动化排障复验逻辑、工程评审标准以及跨 NAT 网络穿透等方案中的技术实现，主要参考了 LINUX DO 社区的技术讨论与方案分享。

---

## 痛点与架构对比

智能体技能生态常陷入两种极端：要么是冗长庞大的单体提示词文件，在初次加载时便吃满宝贵的上下文窗口；要么是缺乏标准化元数据与测试用例的散落脚本，无法跨平台迁移且极易出错。Awesome Skills 依托渐进式披露与独立沙盒设计实现了架构平衡：

| 评估维度 | Awesome Skills 技能生态 | 传统散落提示词模板 | 庞大重型单体智能体框架 |
| :--- | :--- | :--- | :--- |
| **Token 损耗** | 初次检索仅暴露约 100-token 元数据，按需载入正文 | 无条件塞入数千 token 冗长说明 | 系统级 Prompt 沉重，框架层开销高 |
| **执行隔离性** | 绑定 Git 独立工作树 (`codex-agent-worktree-setup`) | 在未提交的脏工作区直接运行，极易覆盖代码 | 强依赖重型 Docker 容器或全虚拟化沙箱 |
| **缺陷修复纪律** | 改动前强制捕获确定性失败证据 (`evidence-driven-bugfix`) | 盲目猜测修改，缺乏自动化复验闭环 | 依靠试错循环，无结构化证据链存证 |
| **底层硬件协同** | 原生 Apple Liquid Glass、FRP STCP、EasyTier 网格、Android JNI | 仅限简单的 Web 抓取或文本处理脚本 | 强行绑定特定厂商云端闭源基础设施 |
| **测试与质量守护** | 完备单元测试套件 + 仓库级文档契约断言门禁 | 零自动化测试与格式校验 | 维护复杂的多层端到端集成测试底座 |

---

## 仓库定位

本仓库收录一组遵循 Agent Skills 规范的独立工程包，用于解决日常开发与运维中的具体技术问题。

当前包含 17 个核心 skill：

- `awesome-ui-kit`
- `best-project-memory`
- `cloudphone-adb-tunnel`
- `codex-agent-worktree-setup`
- `cue-sandbox`
- `evidence-driven-bugfix`
- `gpui-liquid-glass`
- `grok-search`
- `huawei-cloud-gallery-publish`
- `muse-reverse-ssh`
- `obsidian-doc-router`
- `phone-playwright`
- `production-code-quality-review`
- `render-engine`
- `split-image-assets`
- `windows-ssh-stcp`
- `yunzhi-cloudphone-checkin`

英文 GitHub 首页仍然是默认入口：[`README.md`](../../README.md)。

---

## 核心设计原则

- **改动前必须先抓取复现证据**：`evidence-driven-bugfix` 与 `production-code-quality-review` 要求先拿到确定性失败证据并定位根因，再修改代码并复验。
- **渐进式加载控制上下文开销**：每个模块遵循标准规范，初次检索时仅暴露元数据，占用约 100 tokens；操作脚本与参考资料仅在调用时按需读取。
- **隔离执行防止污染主工作区**：`codex-agent-worktree-setup` 把 Agent 执行流程绑定到独立的 Git worktree，避免分支状态影响主工作目录。
- **独立解耦支持按需引入**：所有模块均为自包含结构，各自维护说明文档、参考规范与可选的执行脚本。

---

## 选择 Skill

| Skill | 何时使用 | 最适合处理 | 文档 |
| --- | --- | --- | --- |
| `awesome-ui-kit` | 需要构建或重构任意 Web UI（AI 对话、Agent、旗舰玻璃落地页、控制台、计费与文档） | 强制查表复用 284 组件、Light/Dark 氛围背景、MPA 分片与 Playwright 巡检 | [Guide](../usage/awesome-ui-kit.md) |
| `best-project-memory` | 需要跨会话保存项目状态 | 上下文恢复、决策记录、TODO 和交接 | [Guide](../usage/best-project-memory.md) |
| `cloudphone-adb-tunnel` | 需要从公网远程 ADB/投屏无 root 云手机 | FRP STCP 隧道、Termux frpc 保活、Android 13 加固 | [Guide](../usage/cloudphone-adb-tunnel.md) |
| `codex-agent-worktree-setup` | 需要创建与分支绑定的隔离 Codex 工作线程 | 保护主工作树、创建隔离 agent、修复 detached HEAD | [Guide](../usage/codex-agent-worktree-setup.md) |
| `cue-sandbox` | 需要把无公网入站的 Cue 接到 EasyTier mesh SSH，印度反向 SSH 只作兜底 | TUN `.81`、两把钥、Komari 探针、overlay 挖矿 | [Guide](../usage/cue-sandbox.md) |
| `evidence-driven-bugfix` | 需要先拿失败证据再修 bug | 日志排查、根因定位、修复后复验 | [Guide](../usage/evidence-driven-bugfix.md) |
| `gpui-liquid-glass` | 需要在 Rust GPUI 桌面应用中实现或调试 Apple 原生液体玻璃与毛玻璃材质 | NSGlassEffectView、vibrancy 降级、透明窗口与 Metal 合成、布局几何同步 | [Guide](../usage/gpui-liquid-glass.md) |
| `grok-search` | 需要联网搜索、抓取网页或发现站点页面 | 最新事实核查、URL 正文抓取、站点候选页发现 | [Guide](../usage/grok-search.md) |
| `huawei-cloud-gallery-publish` | 需要把简单网页一键发布到华为云开发者作品展览馆 | CodeArts ACP 生成页面、开发隧道、GitCode 推送、一次确认投递闯关活动 | [Guide](../usage/huawei-cloud-gallery-publish.md) |
| `muse-reverse-ssh` | 需要让无公网 IP 的机器从公网经 SSH 访问 | 反向 SSH 隧道、VPS 端口转发、隧道保活 | [Guide](../usage/muse-reverse-ssh.md) |
| `obsidian-doc-router` | 需要查阅或记录 Obsidian 知识库运维事实与拓扑 | 权威路由表首查、防孤岛文档闭环记录 | [Guide](../usage/obsidian-doc-router.md) |
| `phone-playwright` | 需要移动端 Playwright 式自动化或构建手机 AI Agent | 视口语义蒸馏、可用性自动等待、温热缓存极速首击、MCP 服务端 | [Guide](../usage/phone-playwright.md) |
| `production-code-quality-review` | 需要从生产工程视角审查改动 | PR review、合并前把关、风险判断 | [审查工作流](review-workflows.zh-CN.md) |
| `render-engine` | 需要从 0 引导注册 Render、Fork 代码、部署容器与连接终端 | 零门槛注册引导、Blueprint 一键部署、ttyd+tmux 持久化会话 | [Guide](../usage/render-engine.md) |
| `split-image-assets` | 需要把单张图拆成可复用资产包 | mask、透明图层、预览、metadata、QA | [Guide](../usage/split-image-assets.md) |
| `windows-ssh-stcp` | 需要 SSH 登录一台没有公网入站端口的 Windows | 复用已有 frps 的 STCP、只听环回的 sshd、NSSM 保活 | [Guide](../usage/windows-ssh-stcp.md) |
| `yunzhi-cloudphone-checkin` | 需要云智手机每日签到与云机空间自动续期 | 浏览器控制台一键脚本、Chrome CDP 无感自动化、直连 CLI | [Guide](../usage/yunzhi-cloudphone-checkin.md) |

如果你还不确定该选哪个，优先看 [Skill Matrix](../usage/skill-matrix.md)。

---

## 推荐起点

- 不知道该选哪个 skill： [Skill Matrix](../usage/skill-matrix.md)
- 想先快速安装一个 skill： [中文快速开始](quickstart.zh-CN.md)
- 想看英文原版首页： [`README.md`](../../README.md)
- 想先看仓库常用路径： [黄金路径](golden-path.zh-CN.md)
- 想了解生产代码审查： [审查工作流](review-workflows.zh-CN.md)
- 想看真实案例演示： [示例](examples.zh-CN.md)

---

## 安装

各 Agent 客户端通过扫描特定目录发现 Skill：

| 客户端 | 用户级目录 (User Scope) | 仓库级目录 (Workspace Scope) |
| --- | --- | --- |
| OpenAI Codex / ZCode | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Cursor / Windsurf / Gemini CLI | `~/.agents/skills/` | `.agents/skills/` |

### 安装操作

把目标 Skill 目录复制到客户端检索路径中：

```bash
mkdir -p ~/.agents/skills
cp -R <skill-folder> ~/.agents/skills/
```

复制完成后，重启 Agent 或重新加载技能列表即可完成索引。

更完整的安装细节与排错参考 [中文快速开始](quickstart.zh-CN.md)。

### 模块目录结构

每个 Skill 统一遵循标准结构组织：

```text
<skill-name>/
├── SKILL.md          # 模块元数据与使用说明
├── scripts/          # 可执行脚本、校验工具与命令行入口
├── references/       # 接口规范、架构说明与参考资料
└── assets/           # 模板文件、配置文件与静态资产
```

---

## 文档导航

- [中文快速开始](quickstart.zh-CN.md) — 快速安装与配置入门
- [Skill Matrix](../usage/skill-matrix.md) — 全功能路由矩阵与选型对比
- [常见问题](faq.zh-CN.md) — 核心概念与日常 FAQ
- [故障排查](troubleshooting.zh-CN.md) — 异常处理与排障步骤
- [审查工作流](review-workflows.zh-CN.md) — 生产级代码审查流程与规范
- [示例](examples.zh-CN.md) — 跨技能典型实战案例
- [中文发布说明](releases/README.zh-CN.md) — 历史版本演进与发布记录

说明：

- `Skill Matrix` 和大多数 skill 深页目前以英文为主
- 进入英文页时，skill 名称、命令、路径保持不翻译

---

## 仓库结构

```text
awesome-ui-kit/                     284 组件强制先查复用、Light/Dark 玻璃装配与 Playwright 视觉验收包
best-project-memory/                跨会话项目上下文保持、决策记录与交接
cloudphone-adb-tunnel/              非 root 安卓云手机 FRP STCP 远程 ADB 穿透包
codex-agent-worktree-setup/         与分支绑定的隔离 Codex 工作线程包
cue-sandbox/                        Cue EasyTier TUN SSH、印度兜底与 Komari 探针接入包
evidence-driven-bugfix/             先拿失败证据再定位根因的排障工作流包
grok-search/                        联网搜索、实时事实核查与网页发现包
huawei-cloud-gallery-publish/       简单网页一键发布华为云开发者作品展览馆编排包
muse-reverse-ssh/                   反向 SSH 隧道与 VPS 端口转发保活包
obsidian-doc-router/                Obsidian 知识库运维事实查阅与防孤岛闭环包
phone-playwright/                   移动端 Playwright 式自动化与手机 AI Agent 引擎包
production-code-quality-review/     生产工程视角的 PR 审计与 diff 审查包
render-engine/                      Render 免费层非特权 Linux 容器部署、Caddy 与 ttyd
split-image-assets/                 单图拆解透明图层、mask 与元数据资产包
windows-ssh-stcp/                   无公网入站 Windows 的 FRP STCP SSH 穿透包
yunzhi-cloudphone-checkin/          云智手机每日签到与云机空间自动续期包
docs/usage/                         英文 usage 与导航页
docs/zh/                            中文入口与辅助文档
docs/releases/                      发布说明
docs/superpowers/                   设计文档与实现计划
tests/                              仓库级回归测试
```

---

## 维护者入口

- 仓库级文档检查：`python3 -m unittest discover tests -v`
- `grok-search/` 是 Grok Search 的维护源，本机 skill 安装目录仅作为下游副本
- 发布历史入口：[`docs/releases/README.md`](../releases/README.md)
- 中文发布说明：[`releases/README.zh-CN.md`](releases/README.zh-CN.md)
- 设计与开发历史主要保存在 `docs/superpowers/` 和 `docs/dev/`
