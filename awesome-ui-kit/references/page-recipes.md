# AI & Production Page Assembly Recipes (页面与工程装配配方)

> 收录 7 套经过线上生产验证的标准骨架：包含基础 AI 对话/RAG/Canvas（Recipes 1–3）与全站质感、性能、分片和 Playwright 验收配方（Recipes 4–7）。

## 目录
- [1. 经典对话流 (React / Vite 示例)](#1-经典对话流-react--vite-示例)
- [2. Perplexity 风格 RAG 搜索问答 (Vue 3 示例)](#2-perplexity-风格-rag-搜索问答-vue-3-示例)
- [3. 分屏即席生成画布 (Canvas / Artifacts)](#3-分屏即席生成画布-canvas--artifacts)
- [4. 全站单挂载 Light/Dark 氛围背景与毛玻璃壳层 (SiteAmbientBackdrop)](#4-全站单挂载-lightdark-氛围背景与毛玻璃壳层-siteambientbackdrop)
- [5. 旗舰营销 Hero（悬浮视觉中心 + 下方交互分布矩阵联动）](#5-旗舰营销-hero悬浮视觉中心--下方交互分布矩阵联动)
- [6. SSR + Vite MPA 确定性按路由分片与边缘 CDN 安全缓存](#6-ssr--vite-mpa-确定性按路由分片与边缘-cdn-安全缓存)
- [7. 4 象限 Playwright Chromium 真机视觉与分片隔离审计](#7-4-象限-playwright-chromium-真机视觉与分片隔离审计)

---

## 1. 经典对话流 (React / Vite 示例)

```tsx
import React, { useState } from "react";
import { ChatPromptInput } from "@/components/awesome-ui/ChatPromptInput";
import { StreamMarkdown } from "@/components/awesome-ui/StreamMarkdown";
import { ThinkingBlock } from "@/components/awesome-ui/ThinkingBlock";
import { ToolCallBadge } from "@/components/awesome-ui/ToolCallBadge";
import { AutoScrollAnchor } from "@/components/awesome-ui/AutoScrollAnchor";
import { MessageActionToolbar } from "@/components/awesome-ui/MessageActionToolbar";
import { PromptChips } from "@/components/awesome-ui/PromptChips";

export function ChatView() {
  const [input, setInput] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [messages, setMessages] = useState<Array<{
    role: "user" | "assistant";
    content: string;
    thinking?: string;
    isThinking?: boolean;
    thinkingDuration?: number;
    isStreaming?: boolean;
    tools?: Array<{ name: string; status: "running" | "success" | "error"; args?: string; output?: string }>;
  }>>([]);

  const handleSend = () => {
    setIsGenerating(true);
    // 流式接口对接...
  };

  return (
    <div className="flex min-h-screen flex-col bg-zinc-950 text-zinc-100">
      <div className="mx-auto w-full max-w-3xl flex-1 space-y-6 p-4">
        {messages.map((msg, idx) => (
          <div key={idx} className="space-y-2">
            {msg.thinking && (
              <ThinkingBlock
                content={msg.thinking}
                isThinking={msg.isThinking}
                durationSeconds={msg.thinkingDuration}
              />
            )}
            {msg.tools?.map((t, i) => (
              <ToolCallBadge key={i} name={t.name} status={t.status} args={t.args} output={t.output} />
            ))}
            <StreamMarkdown content={msg.content} isStreaming={msg.isStreaming} />
            <MessageActionToolbar content={msg.content} role={msg.role} onRetry={handleSend} />
          </div>
        ))}
        <AutoScrollAnchor isStreaming={isGenerating} />
      </div>

      <div className="sticky bottom-0 border-t border-zinc-800 bg-zinc-950/80 p-4 backdrop-blur">
        <PromptChips suggestions={["总结核心要点", "生成测试用例", "优化性能"]} onSelect={setInput} />
        <ChatPromptInput value={input} onChange={setInput} onSubmit={handleSend} isGenerating={isGenerating} />
      </div>
    </div>
  );
}
```

---

## 2. Perplexity 风格 RAG 搜索问答 (Vue 3 示例)

```vue
<template>
  <div class="mx-auto min-h-screen max-w-4xl space-y-6 bg-zinc-950 p-6 text-zinc-100">
    <SourcesCitation :sources="sources" />
    <ThinkingBlock :content="reasoning" :is-thinking="isSearching" :duration-seconds="3.5" />
    <div class="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6">
      <StreamMarkdown :content="answer" :is-streaming="isStreaming" />
      <MessageActionToolbar :content="answer" role="assistant" @retry="fetchRAG" />
    </div>
    <PromptChips :suggestions="followUps" @select="(p) => (query = p)" />
    <ChatPromptInput v-model="query" :is-generating="isStreaming" @submit="fetchRAG" />
  </div>
</template>
```

---

## 3. 分屏即席生成画布 (Canvas / Artifacts)

```tsx
import { useState } from "react";
import { ArtifactCanvas } from "@/components/awesome-ui/ArtifactCanvas";

export function StudioPage() {
  const [artifact, setArtifact] = useState<{ title: string; code: string; lang: string } | null>(null);

  return (
    <div className="flex h-screen overflow-hidden">
      <div className="flex-1 overflow-y-auto p-6">
        <button
          type="button"
          onClick={() => setArtifact({ title: "Card.tsx", code: "export default () => <div>OK</div>", lang: "react" })}
          className="rounded-lg bg-zinc-800 px-3 py-1.5 text-xs text-zinc-100"
        >
          查看生成结果
        </button>
      </div>
      {artifact && (
        <ArtifactCanvas
          title={artifact.title}
          code={artifact.code}
          language={artifact.lang}
          isOpen={Boolean(artifact)}
          onClose={() => setArtifact(null)}
        />
      )}
    </div>
  );
}
```

---

## 4. 全站单挂载 Light/Dark 氛围背景与毛玻璃壳层 (SiteAmbientBackdrop)

**要点**：在 `PublicShell` / `AppShell` 顶层仅挂载一次 `<SiteAmbientBackdrop />`，严禁在 Hero/Auth 卡片内部重复创建 Canvas；同时自动根据 `<html data-resolved-theme>` 切换粒子混合模式与 WebGL 浅/暗着色素数，低端/移动端自动降档帧率与 DPR。

```tsx
import React, { useEffect, useState } from "react";
import AmberEmbersBackdrop from "./awesome-ui/AmberEmbersBackdrop";
import { PointerRipples } from "./awesome-ui/PointerRipples";

function readIsDarkTheme(): boolean {
  if (typeof document === "undefined") return false;
  const root = document.documentElement;
  if (root.dataset.resolvedTheme === "dark") return true;
  if (root.dataset.resolvedTheme === "light") return false;
  return root.classList.contains("dark");
}

function detectLowPower(): boolean {
  if (typeof window === "undefined") return false;
  return (
    (window.innerWidth > 0 && window.innerWidth < 768) ||
    window.matchMedia?.("(pointer: coarse)").matches ||
    (typeof navigator.hardwareConcurrency === "number" && navigator.hardwareConcurrency > 0 && navigator.hardwareConcurrency <= 4)
  );
}

export const SiteAmbientBackdrop: React.FC<{ variant?: "hero" | "workspace" }> = ({ variant = "workspace" }) => {
  const [isDark, setIsDark] = useState(readIsDarkTheme);
  const [lowPower] = useState(detectLowPower);

  useEffect(() => {
    const sync = () => setIsDark(readIsDarkTheme());
    window.addEventListener("app-theme-change", sync);
    const mo = typeof MutationObserver === "function" ? new MutationObserver(sync) : null;
    mo?.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "data-resolved-theme"] });
    return () => {
      window.removeEventListener("app-theme-change", sync);
      mo?.disconnect();
    };
  }, []);

  const isHero = variant === "hero";
  return (
    <div data-site-backdrop={variant} aria-hidden="true" className="app-backdrop pointer-events-none fixed inset-0 z-0 overflow-hidden">
      <AmberEmbersBackdrop
        className="!absolute inset-0 h-full w-full pointer-events-none"
        baseColor={isDark ? "#0a0a0c" : "#f4ebdc"}
        emberBlend={isDark ? "lighter" : "source-over"}
        density={isHero ? (lowPower ? 40 : 60) : (lowPower ? 30 : 44)}
        maxDpr={lowPower ? 1.0 : 1.25}
        maxFps={lowPower ? 24 : 32}
        interactive
      />
      <PointerRipples
        className="!absolute inset-0 h-full w-full pointer-events-none"
        lightMode={!isDark}
        simResolution={lowPower ? 96 : 128}
        dyeResolution={lowPower ? 448 : 640}
        maxPixelRatio={lowPower ? 1.0 : 1.25}
        idleMs={lowPower ? 2200 : 3200}
      />
    </div>
  );
};
```

---

## 5. 旗舰营销 Hero（悬浮视觉中心 + 下方交互分布矩阵联动）

**要点**：
- 状态提升到 `LandingPage`：首屏右侧直接悬浮交互 3D 视觉组件（不套双层厚玻璃卡），下方分布区放置区域 `SegmentedControl` + 调度洞察 + 并列 `LiquidGlass` 实时数据概览卡 + `SpotlightGlareCard` 网格；
- 三处选中态实时联动；匿名用户严格跳转 `/login`，已登录用户跳转 `/list?q=<region>`（由 `lib/regionSearch.ts` 提供轻量同义词匹配，勿引入重型 Canvas 目录）；
- KPI 数字卡使用加固后的 `AnimatedCounter`（带 `boundingClientRect?.bottom <= 0` 快滑落定兜底）。

```tsx
<section data-hero-stage className="app-glass-stage relative overflow-hidden rounded-3xl border border-[var(--line-2)]">
  <div className="relative z-10 grid grid-cols-1 items-center gap-8 px-6 py-10 lg:grid-cols-[minmax(0,1.02fr)_minmax(340px,0.98fr)] lg:px-12 lg:py-16">
    <div>{/* Eyebrow Tag + Serif/Gradient H1 + Primary/Secondary CTAs + Highlight List */}</div>
    <div className="flex w-full flex-col items-center justify-center">
      {/* 轻量标题胶囊 + 直接悬浮的 3D Interactive Canvas（零嵌套重卡遮挡） */}
    </div>
  </div>
</section>
```

---

## 6. SSR + Vite MPA 确定性按路由分片与边缘 CDN 安全缓存

**Vite 配置 (`frontend/vite.config.ts`)**：
- 必须设定 `base: '/static/ui/'`（修复 `__vitePreload` 根路径 404）；
- `manualChunks` 先归一化 `rawId.replace(/\\/g, '/')`，拆分出 `vendor-react`、`app-shared`（`src/lib/`, `src/layout/`, `AppErrorBoundary`, 共享 `awesome-ui/`）、`ambient-backdrop`、重型独立分片（如 `hero-globe`）与各 `page-*`。

**异步入口防白屏 (`main.tsx` + `bootstrapMount.tsx`)**：
```tsx
const root = createRoot(rootEl);
try {
  const bootstrap = readBootstrap(document);
  const pageNode = await loadPageNode(bootstrap); // switch + dynamic import('./pages/...')
  root.render(
    <React.StrictMode>
      <AppErrorBoundary>{pageNode}</AppErrorBoundary>
    </React.StrictMode>
  );
} catch (err) {
  root.render(<PageLoadErrorCard message={err instanceof Error ? err.message : "页面模块加载失败"} />);
}
```

**服务端静态路由与 CDN 缓存边界（Python/Go 后端）**：
- 带 `?v=<sha>` 指纹的入口：`Cache-Control: public, max-age=31536000, immutable`；
- 无 `?v=` 的相对 ESM 分片：`Cache-Control: private, no-cache` + `ETag`（支持弱 `W/"..."` 比对返回 `304`）+ `gzip` + `Vary: Accept-Encoding`——**`private, no-cache` 是避免边缘 CDN 默认覆写 `max-age=14400`（4 小时）触发版本切分崩坏的关键**；
- SSR `<head>` 按 `bootstrap.page` 精准下发 `<link rel="modulepreload" href="/static/ui/chunk-*.js">`；部署脚本交换目录时清理不再存在的旧分片文件。

---

## 7. 4 象限 Playwright Chromium 真机视觉与分片隔离审计

在真实发布前后对 `(desktop 1440x900, mobile 390x844) × (light, dark)` 执行自动化巡检，确认 JSDOM 单测覆盖不到的真机风险：
1. 监听 `console(error)`、`pageerror` 与同源 `response >= 400`（若边缘 CDN 注入了第三方统计脚本且站点启用严格 `'self'` CSP，可按精确域名+CSP 关键词计入 `ignoredEdgeCsp` 计数但不放宽 CSP）；
2. 验证横向滚动溢出 `document.documentElement.scrollWidth - clientWidth <= 1`；
3. 滚入 KPI 带后等待并断言首个数字不为 `"0"`；
4. 滚入 Canvas 舞台，用 `ctx.getImageData()` 采样校验非空像素 `> 500`；
5. 点击交互控制胶囊，断言洞察区文案实时变化；
6. 核对 `performance.getEntriesByType('resource')`：首页必含 `chunk-page-landing.js` 不含 `chunk-page-admin.js`；`/login` 必含 `chunk-page-login.js` 不含重型首页/独立视觉分片；
7. `window.scrollTo(0, 0)` 后截取全页截图并视觉检查对比度与排版重心。
