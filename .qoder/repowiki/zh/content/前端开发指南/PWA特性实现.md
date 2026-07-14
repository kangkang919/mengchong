# PWA特性实现

<cite>
**本文引用的文件**   
- [client/sw.js](file://client/sw.js)
- [client/manifest.json](file://client/manifest.json)
- [client/index.html](file://client/index.html)
- [client/version.js](file://client/version.js)
- [client/js/version-proxy.js](file://client/js/version-proxy.js)
- [client/js/app.js](file://client/js/app.js)
- [client/js/api.js](file://client/js/api.js)
- [client/js/store.js](file://client/js/store.js)
- [client/qa/regression-sw-version-fix-report.md](file://client/qa/regression-sw-version-fix-report.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件系统性梳理萌宠档案项目的渐进式Web应用（PWA）能力与优化实践，覆盖以下主题：
- Service Worker 工作原理与生命周期管理（安装、激活、消息处理）
- 离线缓存策略（静态资源缓存、API响应不缓存、智能预加载）
- 版本管理机制（APP_VERSION 统一管理、SW 更新策略）
- manifest.json 配置（应用元数据、启动画面、显示模式）
- 网络监听与离线状态处理（在线/离线检测与降级）
- PWA 性能优化技巧（缓存策略调优、存储管理）
- PWA 调试工具与常见问题排查

## 项目结构
本项目采用前后端分离的目录组织方式。PWA 相关的前端代码集中在 client 目录下，关键文件包括：
- 入口页面与清单：index.html、manifest.json
- Service Worker：sw.js
- 版本管理与代理：version.js、js/version-proxy.js
- 应用入口与网络封装：js/app.js、js/api.js
- 内存状态管理：js/store.js

```mermaid
graph TB
A["index.html"] --> B["manifest.json"]
A --> C["version.js"]
A --> D["js/app.js"]
D --> E["js/version-proxy.js"]
D --> F["Service Worker 注册<br/>sw.js?v=APP_VERSION"]
F --> G["sw.js"]
G --> H["Caches API<br/>预缓存 + Stale-While-Revalidate"]
D --> I["js/api.js<br/>统一请求封装"]
D --> J["js/store.js<br/>内存状态"]
```

图表来源
- [client/index.html:1-73](file://client/index.html#L1-L73)
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:1-210](file://client/js/app.js#L1-L210)
- [client/sw.js:1-118](file://client/sw.js#L1-L118)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

章节来源
- [client/index.html:1-73](file://client/index.html#L1-L73)
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:1-210](file://client/js/app.js#L1-L210)
- [client/sw.js:1-118](file://client/sw.js#L1-L118)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

## 核心组件
- Service Worker（sw.js）：负责应用壳资源的预缓存、Stale-While-Revalidate 更新策略、API 请求拦截与离线兜底、旧缓存清理与 SW 接管。
- 版本管理（version.js + version-proxy.js）：单一事实来源 APP_VERSION，保证 SW 注册 URL、预缓存键、运行时请求键三者一致；ESM 侧通过中间层 re-export 兼容 importScripts 限制。
- 应用入口（app.js）：注册 Service Worker、监听网络事件、路由初始化、UI 提示与启动流程。
- 网络封装（api.js）：统一请求路径、超时控制、错误解析与离线提示。
- 清单（manifest.json）：定义应用名称、图标、显示模式、主题色等 PWA 元信息。
- 内存状态（store.js）：禁用持久化存储，所有业务数据仅存内存并走 API。

章节来源
- [client/sw.js:1-118](file://client/sw.js#L1-L118)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:1-210](file://client/js/app.js#L1-L210)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

## 架构总览
下图展示了浏览器、Service Worker、缓存与后端之间的交互关系，以及版本管理与网络监听在其中的作用。

```mermaid
sequenceDiagram
participant U as "用户"
participant B as "浏览器"
participant SW as "Service Worker(sw.js)"
participant C as "Caches API"
participant S as "后端服务器(/api/*)"
participant V as "版本源(version.js)"
U->>B : 打开应用
B->>V : 加载 version.js(APP_VERSION)
B->>SW : 注册 sw.js?v=APP_VERSION
SW->>SW : install(预缓存 SHELL_ASSETS)
SW->>C : caches.open(CACHE_NAME)
SW-->>B : activate(删除旧缓存, clients.claim)
U->>B : 发起静态资源请求
B->>SW : fetch(静态资源)
SW->>C : 匹配缓存
SW->>S : 后台拉取最新资源(cache : 'reload')
SW-->>U : 返回缓存或网络响应
U->>B : 发起 API 请求(/api/*)
B->>SW : fetch(API)
SW->>S : 直接网络请求
SW-->>U : 返回 JSON 或离线错误
```

图表来源
- [client/sw.js:1-118](file://client/sw.js#L1-L118)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)

## 详细组件分析

### Service Worker 工作原理与生命周期
- 安装阶段（install）
  - 打开指定版本的缓存空间（CACHE_NAME 包含 APP_VERSION）。
  - 使用预缓存清单（SHELL_ASSETS_BASE 拼接 VERSION_QUERY）批量拉取并写入缓存。
  - 完成后调用 skipWaiting，促使新 SW 尽快进入等待或激活。
- 激活阶段（activate）
  - 遍历所有缓存键，删除非当前版本的缓存，确保旧字节被清理。
  - 调用 clients.claim() 立即接管已打开的页面。
- 消息处理（message）
  - 接收来自页面的 postMessage，当 action 为 skipWaiting 时执行跳过等待逻辑，加速新版本生效。
- 请求拦截（fetch）
  - API 请求（/api/*）：始终走网络，失败时返回统一的 503 JSON 错误体。
  - 静态资源（GET）：优先返回缓存，同时后台以 cache:'reload' 拉取最新版本并更新缓存；若缓存缺失则回退网络。该策略避免“纯 Cache First”导致的损坏字节永久命中问题。

```mermaid
flowchart TD
Start(["请求进入"]) --> CheckAPI{"是否 /api/* ?"}
CheckAPI --> |是| NetFetch["网络请求"]
NetFetch --> NetOK{"成功?"}
NetOK --> |否| OfflineErr["返回 503 JSON 错误"]
NetOK --> |是| ReturnNet["返回网络响应"]
CheckAPI --> |否| IsGet{"是否为 GET ?"}
IsGet --> |否| Ignore["忽略拦截"]
IsGet --> |是| MatchCache["匹配缓存"]
MatchCache --> HasCache{"有缓存?"}
HasCache --> |是| BackgndUpdate["后台拉取最新(cache:'reload')并更新缓存"]
BackgndUpdate --> ReturnCached["先返回缓存"]
HasCache --> |否| WaitNet["等待网络响应"]
WaitNet --> NetFail{"网络失败?"}
NetFail --> |是| ReturnCached
NetFail --> |否| ReturnNet
ReturnNet --> End(["结束"])
ReturnCached --> End
OfflineErr --> End
Ignore --> End
```

图表来源
- [client/sw.js:81-117](file://client/sw.js#L81-L117)

章节来源
- [client/sw.js:59-79](file://client/sw.js#L59-L79)
- [client/sw.js:81-117](file://client/sw.js#L81-L117)

### 离线缓存策略
- 静态资源缓存
  - 预缓存清单由 SHELL_ASSETS_BASE 与 VERSION_QUERY 组合生成，确保缓存键与运行时请求键完全一致。
  - 请求策略采用“Stale-While-Revalidate”，兼顾首屏速度与版本一致性。
- API 响应缓存
  - 明确不缓存任何业务数据，所有 /api/* 请求均走网络，失败时返回统一错误体。
- 智能预加载
  - 通过预缓存清单将应用壳资源一次性拉取到本地，提升冷启动速度。
  - 后台持续刷新缓存，保证部署后快速生效。

章节来源
- [client/sw.js:19-57](file://client/sw.js#L19-L57)
- [client/sw.js:81-117](file://client/sw.js#L81-L117)

### 版本管理机制
- 单一事实来源
  - APP_VERSION 定义于 version.js，作为全站唯一发布版本号。
  - SW 通过 importScripts('version.js') 读取；ESM 侧通过 js/version-proxy.js 从 window.APP_VERSION re-export，避免 importScripts 不支持 ESM 的问题。
- 缓存键与注册 URL 同步
  - CACHE_NAME 与 sw.js 注册 URL 均携带 APP_VERSION，确保新旧版本隔离与自动清理。
  - 预缓存清单与运行时请求均附加相同的 VERSION_QUERY，杜绝版本错乱。
- 更新策略
  - 新 SW 安装后，页面可发送 {action:'skipWaiting'} 消息强制跳过等待，立即激活新版本。
  - 激活阶段删除旧缓存，确保新字节生效。

```mermaid
classDiagram
class VersionJS {
+string APP_VERSION
}
class VersionProxy {
+string APP_VERSION
+re-export(window.APP_VERSION)
}
class AppJS {
+registerSW()
+postMessage(skipWaiting)
}
class ServiceWorker {
+install()
+activate()
+fetch()
+message()
}
VersionProxy --> VersionJS : "读取全局 APP_VERSION"
AppJS --> VersionProxy : "import { APP_VERSION }"
AppJS --> ServiceWorker : "注册 sw.js?v=APP_VERSION"
ServiceWorker --> VersionJS : "importScripts('version.js')"
```

图表来源
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

章节来源
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

### manifest.json 配置
- 应用元数据
  - name、short_name、description 提供应用展示信息。
  - start_url 与 scope 定义应用入口与作用域。
- 显示模式与方向
  - display 设置为 standalone，orientation 设置为 portrait，适配移动端全屏体验。
- 主题与背景色
  - theme_color 与 background_color 分别用于系统栏与应用启动背景。
- 图标
  - 提供多种尺寸与 maskable 图标，满足多平台安装需求。

章节来源
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)

### 网络监听与离线状态处理
- 前端网络状态条
  - 监听 online/offline 事件，动态显示“当前无网络连接”提示条。
- 全局 Toast 提示
  - 离线时弹出提示“已离线，部分功能需联网”。
- API 层离线判断
  - 捕获网络异常时检查 navigator.onLine，若离线则抛出带 offline 标记的错误，便于上层统一处理。
- Service Worker 离线兜底
  - API 请求失败时返回 503 JSON 错误体，避免页面崩溃。

```mermaid
sequenceDiagram
participant UI as "UI(app.js)"
participant OS as "操作系统"
participant API as "API封装(api.js)"
participant SW as "Service Worker(sw.js)"
OS-->>UI : online/offline 事件
UI->>UI : 更新 netbar 可见性
UI->>UI : 触发 toast("已离线...")
UI->>API : 发起请求
API->>OS : 检查 navigator.onLine
alt 离线
API-->>UI : 抛出 offline 错误
else 在线
API->>SW : 请求 /api/*
SW->>SW : 网络失败?
SW-->>API : 返回 503 JSON
API-->>UI : 抛出错误
end
```

图表来源
- [client/js/app.js:39-50](file://client/js/app.js#L39-L50)
- [client/js/app.js:145-146](file://client/js/app.js#L145-L146)
- [client/js/api.js:50-58](file://client/js/api.js#L50-L58)
- [client/sw.js:85-90](file://client/sw.js#L85-L90)

章节来源
- [client/js/app.js:39-50](file://client/js/app.js#L39-L50)
- [client/js/app.js:145-146](file://client/js/app.js#L145-L146)
- [client/js/api.js:50-58](file://client/js/api.js#L50-L58)
- [client/sw.js:85-90](file://client/sw.js#L85-L90)

### 存储管理策略
- 禁用持久化存储
  - store.js 明确禁用 localStorage、sessionStorage、IndexedDB，所有业务数据仅存内存，刷新即清空。
- 数据一致性
  - 所有数据一律走 API，避免本地脏读与版本不一致问题。
- 适用场景
  - 适合对实时性与一致性要求较高的业务，牺牲离线持久化换取简单与可靠。

章节来源
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

## 依赖关系分析
- 入口依赖
  - index.html 引入 manifest.json、version.js、app.js。
  - app.js 通过 version-proxy.js 获取 APP_VERSION，并注册 Service Worker。
- Service Worker 依赖
  - sw.js 通过 importScripts 加载 version.js，构建 CACHE_NAME 与预缓存清单。
- 网络与状态
  - api.js 提供统一请求封装，结合 app.js 的网络监听与 SW 的离线兜底，形成完整的离线处理链路。
- 版本一致性
  - version.js 作为单一事实来源，确保 SW 注册 URL、预缓存键、运行时请求键三者一致。

```mermaid
graph LR
HTML["index.html"] --> MAN["manifest.json"]
HTML --> VER["version.js"]
HTML --> APP["js/app.js"]
APP --> PROXY["js/version-proxy.js"]
APP --> SWREG["注册 sw.js?v=APP_VERSION"]
SWREG --> SW["sw.js"]
SW --> CACHE["Caches API"]
APP --> API["js/api.js"]
APP --> STORE["js/store.js"]
```

图表来源
- [client/index.html:1-73](file://client/index.html#L1-L73)
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

章节来源
- [client/index.html:1-73](file://client/index.html#L1-L73)
- [client/manifest.json:1-32](file://client/manifest.json#L1-L32)
- [client/version.js:1-28](file://client/version.js#L1-L28)
- [client/js/version-proxy.js:1-24](file://client/js/version-proxy.js#L1-L24)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/store.js:1-37](file://client/js/store.js#L1-L37)

## 性能考虑
- 缓存策略调优
  - 静态资源采用“Stale-While-Revalidate”，既保障首屏速度，又确保部署后快速生效。
  - 预缓存清单覆盖应用壳资源，减少首次加载时间。
- 版本隔离与清理
  - 基于 APP_VERSION 的缓存键与 CACHE_NAME 隔离，激活阶段自动清理旧缓存，避免体积膨胀与版本错乱。
- 存储管理
  - 禁用持久化存储，降低复杂度与一致性风险；如需离线持久化，可在未来按需引入 IndexedDB 并配合 SW 进行读写。
- 网络请求优化
  - API 层统一超时控制与错误解析，避免长时间阻塞；离线时快速反馈错误，提升用户体验。

[本节为通用指导，不直接分析具体文件]

## 故障排除指南
- Service Worker 注册失败（importScripts SyntaxError）
  - 现象：控制台报 importScripts 解析失败，SW 面板为空。
  - 原因：version.js 含 export 关键字导致 importScripts 解析失败。
  - 修复：保持 version.js 为普通脚本（无 export），ESM 侧通过 version-proxy.js 读取 window.APP_VERSION。
  - 验证：QA 回归报告确认修复后 SW 可正常注册，三处版本一致。
- 缓存未更新或旧字节命中
  - 现象：修改资源后仍命中旧缓存。
  - 原因：?v= 查询串不同步或 CACHE_NAME 未变化。
  - 修复：统一使用 version.js 的 APP_VERSION，确保 SW 注册 URL、预缓存清单、运行时请求键三者一致；激活阶段会清理旧缓存。
- 离线状态下 API 报错
  - 现象：API 请求失败，返回 503 JSON。
  - 处理：前端根据错误码或 offline 标记提示用户，必要时引导切换网络。
- 开机页无法移除
  - 现象：splash 遮挡应用。
  - 处理：app.js 内置多重兜底（transitionend、error、unhandledrejection、定时器），确保最终移除。

章节来源
- [client/qa/regression-sw-version-fix-report.md:1-62](file://client/qa/regression-sw-version-fix-report.md#L1-L62)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)
- [client/sw.js:67-73](file://client/sw.js#L67-L73)
- [client/js/app.js:148-169](file://client/js/app.js#L148-L169)
- [client/js/app.js:172-194](file://client/js/app.js#L172-L194)

## 结论
本项目通过统一的版本管理、严格的缓存策略与完善的网络监听机制，实现了稳定可靠的 PWA 能力。Service Worker 仅缓存应用壳资源，API 数据始终走网络，确保了数据一致性与部署效率。内存状态管理简化了数据流，避免了持久化带来的复杂性。整体方案在性能、可靠性与可维护性之间取得了良好平衡。

[本节为总结性内容，不直接分析具体文件]

## 附录
- 调试建议
  - 使用浏览器 DevTools 的 Service Workers 面板检查 SW 状态、缓存内容与更新情况。
  - 在 Network 面板勾选“Disable cache”对比行为，或在离线模式下验证降级策略。
  - 关注控制台日志，定位 importScripts 与模块加载错误。
- 最佳实践
  - 变更版本时仅修改 version.js，并确保构建脚本注入正确值。
  - 定期审查预缓存清单，避免遗漏关键资源。
  - 对 API 错误进行统一处理，提升用户体验。

[本节为通用指导，不直接分析具体文件]