# API版本管理

<cite>
**本文引用的文件列表**   
- [server/app.py](file://server/app.py)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/routes/birds.py](file://server/routes/birds.py)
- [client/js/api.js](file://client/js/api.js)
- [client/js/version-proxy.js](file://client/js/version-proxy.js)
- [client/version.js](file://client/version.js)
- [client/sw.js](file://client/sw.js)
- [doc/萌宠架构设计.md](file://doc/萌宠架构设计.md)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与兼容性考量](#性能与兼容性考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：版本测试矩阵与自动化建议](#附录版本测试矩阵与自动化建议)

## 引言
本规范围绕“API版本管理与向后兼容”的目标，结合当前代码库现状，给出可落地的策略、迁移方案与实施指南。重点覆盖：
- URL路径版本化、请求头版本化、内容协商的版本管理方式
- 前端版本代理机制与自动降级策略
- API废弃通知、过渡期支持与兼容性保证
- 数据库迁移策略与数据格式演进平滑升级
- 版本测试矩阵与自动化兼容性测试最佳实践

说明：当前仓库未实现显式的API版本前缀或版本协商逻辑，但已具备统一响应格式、集中式错误处理、以及前端统一的API封装与SW缓存版本控制能力。本规范在此基础上提出演进路线与落地步骤。

## 项目结构
从现有代码可见：
- 后端采用Flask应用，所有业务路由通过蓝图注册在统一的基础路径下；统一错误处理器返回JSON；静态资源由后端托管。
- 前端使用统一的API封装层，负责超时、错误解析与网络状态提示；Service Worker仅缓存应用壳，不缓存业务数据。
- 版本号单一来源位于version.js，并通过ESM中间层供app.js读取，确保SW注册URL与缓存键一致。

```mermaid
graph TB
subgraph "前端"
A["index.html"] --> B["app.js"]
B --> C["api.js"]
B --> D["version-proxy.js"]
D --> E["version.js"]
B --> F["sw.js"]
end
subgraph "后端"
G["app.py"] --> H["config.py"]
G --> I["routes/* (如 birds.py)"]
I --> J["services/*"]
J --> K["db/schema.sql"]
G --> L["lib/response.py"]
end
C --> G
F --> G
```

图示来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/routes/birds.py:9-18](file://server/routes/birds.py#L9-L18)
- [client/js/api.js:5-20](file://client/js/api.js#L5-L20)
- [client/js/version-proxy.js:21-23](file://client/js/version-proxy.js#L21-L23)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

章节来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [client/js/api.js:5-20](file://client/js/api.js#L5-L20)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

## 核心组件
- 统一API基础路径与错误格式
  - 后端统一基础路径为 /api（配置项），所有蓝图按模块挂载到该前缀下。
  - 统一响应体约定 { code, data, message }，错误以HTTP状态码+JSON返回。
- 前端API封装
  - 统一BASE路径拼接、超时、非JSON响应原样返回、离线检测等。
- 版本与缓存
  - version.js作为唯一版本来源；ESM侧通过version-proxy.js re-export；SW基于APP_VERSION生成CACHE_NAME与VERSION_QUERY，确保预缓存键与运行时请求键一致。

章节来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)
- [client/js/api.js:5-20](file://client/js/api.js#L5-L20)
- [client/js/version-proxy.js:21-23](file://client/js/version-proxy.js#L21-L23)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:14-17](file://client/sw.js#L14-L17)

## 架构总览
下图展示当前请求链路及版本相关点：前端通过api.js发起请求，后端app.py根据配置将蓝图挂载至/api前缀，统一错误处理返回JSON；SW仅缓存应用壳，不缓存业务数据，避免旧版本资源影响API行为。

```mermaid
sequenceDiagram
participant FE as "前端 app.js/api.js"
participant SW as "Service Worker sw.js"
participant BE as "后端 app.py"
participant BP as "蓝图 routes/*"
participant RESP as "统一响应 lib/response.py"
FE->>SW : 首次加载(静态资源)
SW-->>FE : 命中缓存或回退网络
FE->>BE : GET/POST /api/...
BE->>BP : 路由分发
BP->>RESP : 构造{code,data,message}
RESP-->>FE : JSON响应
```

图示来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [client/sw.js:81-117](file://client/sw.js#L81-L117)
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

## 详细组件分析

### 1) URL路径版本化（推荐策略）
目标：在不破坏现有客户端的前提下，引入v1/v2等路径前缀，逐步迁移。

实施要点
- 新增版本前缀：在应用启动时注册新的蓝图集合，例如 /api/v1 指向当前稳定接口；保留 /api 作为过渡期兼容层。
- 兼容层转发：对 /api 的请求，若检测到客户端携带的协议版本字段，则路由到对应版本实现；否则默认走最新稳定版。
- 弃用标记：在响应头中增加 Deprecation 与 Sunset 信息，便于前端感知并提示用户。

参考位置
- 蓝图注册入口：[server/app.py:52-61](file://server/app.py#L52-L61)
- 统一基础路径配置：[server/config.py:30-31](file://server/config.py#L30-L31)

章节来源
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/config.py:30-31](file://server/config.py#L30-L31)

### 2) 请求头版本化（可选增强）
目标：在不改变URL的情况下，通过请求头声明协议版本，便于灰度与A/B。

实施要点
- 定义请求头：X-API-Version 或 Accept 中的自定义参数，用于声明期望的协议版本。
- 服务端解析：在路由层解析请求头，选择对应的处理逻辑或数据投影。
- 前端适配：在api.js中注入默认版本头，并提供切换开关。

参考位置
- 统一请求封装：[client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- 统一响应格式：[server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

章节来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

### 3) 内容协商（Accept/Content-Type）
目标：利用标准HTTP语义进行版本协商，提升互操作性。

实施要点
- 在Accept头中携带自定义媒体类型参数，如 application/vnd.mengchong.v1+json。
- 服务端根据Accept选择序列化器或字段投影，返回兼容的数据结构。
- 前端在api.js中设置默认Accept，并在需要时动态调整。

参考位置
- 统一响应格式：[server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

章节来源
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

### 4) 前端版本代理与自动降级
现状
- 前端通过api.js统一发起请求，包含超时、错误解析与离线提示。
- Service Worker仅缓存应用壳，不缓存业务数据，避免旧字节影响API行为。
- 版本号单一来源version.js，ESM侧通过version-proxy.js获取，SW基于APP_VERSION生成CACHE_NAME与VERSION_QUERY，确保缓存键与运行时一致。

自动降级策略
- 当网络不可用时，SW拦截/api请求并返回结构化错误（含code/message），前端据此显示离线提示。
- 当后端返回业务错误（code≠0）时，前端抛出带code的错误对象，上层可按需降级或重试。

```mermaid
flowchart TD
Start(["发起请求"]) --> BuildUrl["构建URL与Headers"]
BuildUrl --> FetchReq{"网络可用?"}
FetchReq --> |否| OfflineErr["返回离线错误(code=-1)"]
FetchReq --> |是| SendReq["发送HTTP请求"]
SendReq --> RespType{"响应是否为JSON?"}
RespType --> |否| RawResp["返回原始响应(如下载)"]
RespType --> |是| ParseJson["解析JSON"]
ParseJson --> CodeCheck{"code==0?"}
CodeCheck --> |是| ReturnData["返回data"]
CodeCheck --> |否| ThrowErr["抛出带code的业务错误"]
OfflineErr --> End(["结束"])
RawResp --> End
ReturnData --> End
ThrowErr --> End
```

图示来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [client/sw.js:81-117](file://client/sw.js#L81-L117)

章节来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [client/sw.js:81-117](file://client/sw.js#L81-L117)
- [client/js/version-proxy.js:21-23](file://client/js/version-proxy.js#L21-L23)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:14-17](file://client/sw.js#L14-L17)

### 5) API废弃通知与过渡期支持
建议
- 响应头增加Deprecation与Sunset，告知客户端即将废弃的端点与下线时间。
- 过渡期内同时提供新旧两套实现，新请求优先走新版本，旧客户端继续兼容。
- 前端在收到弃用提示后，可在UI中提示用户升级或引导更新。

参考位置
- 统一错误响应：[server/lib/response.py:15-19](file://server/lib/response.py#L15-L19)

章节来源
- [server/lib/response.py:15-19](file://server/lib/response.py#L15-L19)

### 6) 数据库迁移与数据格式演进
现状
- 数据库初始化脚本位于db目录下，建表SQL定义了实体结构与约束。
- 服务层对字段名做了驼峰映射，对外暴露camelCase，内部保持snake_case。

平滑升级建议
- 增量迁移：新增字段默认允许NULL并提供默认值，避免破坏旧客户端。
- 双写阶段：写入新旧字段并存，读时优先新字段，兼容旧客户端。
- 清理阶段：确认旧客户端全部淘汰后，移除旧字段与兼容逻辑。
- 枚举与模式：新增枚举值时保持向后兼容，旧值仍被接受。

参考位置
- 建表SQL：[server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- 字段映射示例（bird_service）：[server/services/bird_service.py:212-238](file://server/services/bird_service.py#L212-L238)

章节来源
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- [server/services/bird_service.py:212-238](file://server/services/bird_service.py#L212-L238)

### 7) 版本测试矩阵与自动化兼容性测试
建议矩阵维度
- 客户端版本 × 服务端API版本 × 浏览器/平台
- 功能域：鸟只、繁殖事件、标签、照片、知识、导出、报告
- 场景：新增、查询、编辑、删除、批量上传、离线、弱网、缓存失效

自动化建议
- 契约测试：基于文档化的API合同（方法、路径、关键响应字段）生成断言用例。
- 回归测试：覆盖五态（加载中/有数据/空状态/错误/无网络）。
- 兼容性测试：在不同浏览器与移动端环境执行关键路径。
- 发布卡口：对version.js做静态检查，禁止出现import/export关键字，防止SW注册失败。

参考位置
- API合同表（方法/路径/字段）：[doc/萌宠架构设计.md:346-387](file://doc/萌宠架构设计.md#L346-L387)
- 共享约定（响应格式、日期、图片等）：[doc/萌宠架构设计.md:542-559](file://doc/萌宠架构设计.md#L542-L559)
- SW版本修复报告（静态检查建议）：[client/qa/regression-sw-version-fix-report.md:58-62](file://client/qa/regression-sw-version-fix-report.md#L58-L62)

章节来源
- [doc/萌宠架构设计.md:346-387](file://doc/萌宠架构设计.md#L346-L387)
- [doc/萌宠架构设计.md:542-559](file://doc/萌宠架构设计.md#L542-L559)
- [client/qa/regression-sw-version-fix-report.md:58-62](file://client/qa/regression-sw-version-fix-report.md#L58-L62)

## 依赖关系分析
- 后端依赖
  - app.py 依赖 config.py 中的API_PREFIX与静态目录配置，注册各蓝图。
  - 各路由模块依赖对应service层，service层依赖数据库连接与工具函数。
  - 统一错误处理集中在lib/response.py，便于跨模块一致性。
- 前端依赖
  - api.js 提供统一请求封装，被页面与组件调用。
  - version-proxy.js 从window.APP_VERSION读取版本号并re-export给ESM模块。
  - sw.js 通过importScripts加载version.js，基于APP_VERSION生成缓存键。

```mermaid
graph LR
CFG["config.py(API_PREFIX)"] --> APP["app.py(注册蓝图)"]
APP --> R_BIRDS["routes/birds.py"]
R_BIRDS --> S_BIRD["services/bird_service.py"]
APP --> RESP["lib/response.py"]
FE_API["client/js/api.js"] --> APP
FE_APP["client/js/app.js"] --> FE_PROXY["client/js/version-proxy.js"]
FE_PROXY --> VER["client/version.js"]
FE_SW["client/sw.js"] --> VER
```

图示来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/routes/birds.py:9-18](file://server/routes/birds.py#L9-L18)
- [server/services/bird_service.py:36-55](file://server/services/bird_service.py#L36-L55)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)
- [client/js/api.js:5-20](file://client/js/api.js#L5-L20)
- [client/js/version-proxy.js:21-23](file://client/js/version-proxy.js#L21-L23)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

章节来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/routes/birds.py:9-18](file://server/routes/birds.py#L9-L18)
- [server/services/bird_service.py:36-55](file://server/services/bird_service.py#L36-L55)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)
- [client/js/api.js:5-20](file://client/js/api.js#L5-L20)
- [client/js/version-proxy.js:21-23](file://client/js/version-proxy.js#L21-L23)
- [client/version.js:24-27](file://client/version.js#L24-L27)
- [client/sw.js:12-17](file://client/sw.js#L12-L17)

## 性能与兼容性考量
- 缓存策略
  - SW采用Stale-While-Revalidate，优先返回缓存，后台刷新缓存；若缓存缺失则回退网络，确保部署后可自愈。
  - 版本号变化即生成全新CACHE_NAME，激活阶段自动清理旧缓存，避免旧字节污染。
- 网络与错误
  - 前端统一超时与离线检测，SW对/api请求返回结构化错误，便于前端提示与降级。
- 兼容性
  - 通过请求头或URL路径版本化，逐步迁移而不中断旧客户端。
  - 响应体保持一致的{code,data,message}结构，降低前端适配成本。

章节来源
- [client/sw.js:92-117](file://client/sw.js#L92-L117)
- [client/sw.js:14-17](file://client/sw.js#L14-L17)
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [server/lib/response.py:11-19](file://server/lib/response.py#L11-L19)

## 故障排查指南
常见问题与定位
- SW无法注册或面板为空
  - 检查version.js是否包含export/import关键字（importScripts不支持ESM）。
  - 确认APP_VERSION与SW CACHE_NAME、注册URL三者一致。
- 旧缓存导致功能异常
  - 清理旧SW与缓存，观察是否恢复；确认activate阶段是否清理旧缓存。
- API返回业务错误
  - 查看响应体code与message，定位具体业务校验失败原因。
- 离线状态提示
  - 检查navigator.onLine与SW拦截逻辑是否正确返回结构化错误。

参考位置
- SW版本修复报告（importScripts限制与修复）：[client/qa/regression-sw-version-fix-report.md:40-54](file://client/qa/regression-sw-version-fix-report.md#L40-L54)
- SW缓存策略与清理：[client/sw.js:67-73](file://client/sw.js#L67-L73)
- 统一错误响应：[server/lib/response.py:15-19](file://server/lib/response.py#L15-L19)

章节来源
- [client/qa/regression-sw-version-fix-report.md:40-54](file://client/qa/regression-sw-version-fix-report.md#L40-L54)
- [client/sw.js:67-73](file://client/sw.js#L67-L73)
- [server/lib/response.py:15-19](file://server/lib/response.py#L15-L19)

## 结论
当前仓库已具备统一API基础路径、统一响应格式、前端统一请求封装与SW缓存版本控制能力。为实现完善的API版本管理与向后兼容，建议在现有基础上引入URL路径版本化与请求头版本化，配合内容协商与弃用通知，形成渐进式迁移路径。同时完善数据库迁移策略与自动化兼容性测试，确保平滑升级与高可用性。

## 附录：版本测试矩阵与自动化建议
- 测试矩阵
  - 客户端版本：旧版/新版
  - 服务端API版本：/api（兼容层）、/api/v1（稳定层）
  - 浏览器/平台：Chrome/Firefox/Safari/Edge + 移动端
  - 功能域：鸟只、繁殖事件、标签、照片、知识、导出、报告
  - 场景：新增、查询、编辑、删除、批量上传、离线、弱网、缓存失效
- 自动化建议
  - 契约测试：基于API合同生成断言用例，覆盖关键响应字段与错误码。
  - 回归测试：覆盖五态与关键路径，确保新功能不影响既有行为。
  - 兼容性测试：多端多浏览器执行，关注SW注册与缓存行为。
  - 发布卡口：对version.js进行静态检查，禁止出现import/export关键字。

章节来源
- [doc/萌宠架构设计.md:346-387](file://doc/萌宠架构设计.md#L346-L387)
- [doc/萌宠架构设计.md:542-559](file://doc/萌宠架构设计.md#L542-L559)
- [client/qa/regression-sw-version-fix-report.md:58-62](file://client/qa/regression-sw-version-fix-report.md#L58-L62)