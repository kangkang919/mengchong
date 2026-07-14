# API接口文档

<cite>
**本文引用的文件**
- [server/app.py](file://server/app.py)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/routes/birds.py](file://server/routes/birds.py)
- [server/routes/breeding.py](file://server/routes/breeding.py)
- [server/routes/tags.py](file://server/routes/tags.py)
- [server/routes/knowledge.py](file://server/routes/knowledge.py)
- [server/routes/photos.py](file://server/routes/photos.py)
- [server/routes/export.py](file://server/routes/export.py)
- [server/services/_db.py](file://server/services/_db.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [client/js/api.js](file://client/js/api.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与容量](#性能与容量)
8. [安全与合规](#安全与合规)
9. [版本控制与兼容性](#版本控制与兼容性)
10. [客户端集成指南](#客户端集成指南)
11. [API测试与调试](#api测试与调试)
12. [故障排查](#故障排查)
13. [结论](#结论)

## 简介
本文件为“萌宠档案”项目的RESTful API参考文档。后端基于Flask，统一以 /api 作为API前缀，提供鸟只、标签、繁殖、知识条目、照片上传/访问以及数据导出等能力。所有响应采用统一的JSON封装格式，错误通过HTTP状态码与业务code共同表达。前端通过内置的API封装进行调用，支持超时、离线检测与表单/JSON两种请求体模式。

## 项目结构
- 应用入口：创建Flask应用、注册蓝图、统一错误处理、静态资源托管
- 配置：API前缀、存储策略（OSS/本地）、上传限制、签名URL有效期等
- 路由层：按领域划分蓝图（birds、breeding、tags、knowledge、photos、export）
- 服务层：业务逻辑与数据库交互（SQLite WAL模式）
- 响应封装：统一成功/失败返回结构
- 前端封装：统一请求构建、超时、错误解析

```mermaid
graph TB
A["Flask 应用<br/>server/app.py"] --> B["蓝图: birds<br/>server/routes/birds.py"]
A --> C["蓝图: breeding<br/>server/routes/breeding.py"]
A --> D["蓝图: tags<br/>server/routes/tags.py"]
A --> E["蓝图: knowledge<br/>server/routes/knowledge.py"]
A --> F["蓝图: photos<br/>server/routes/photos.py"]
A --> G["蓝图: export<br/>server/routes/export.py"]
A --> H["统一响应<br/>server/lib/response.py"]
A --> I["配置<br/>server/config.py"]
B --> J["服务: bird_service.py"]
C --> K["服务: breeding_service.py"]
D --> L["服务: tag_service.py"]
E --> M["服务: knowledge_service.py"]
F --> N["服务: photo_service.py"]
G --> O["服务: export_service.py"]
J --> P["DB工具 _db.py"]
K --> P
L --> P
M --> P
N --> P
O --> P
```

图表来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-75](file://server/config.py#L30-L75)
- [server/lib/response.py:11-32](file://server/lib/response.py#L11-L32)

章节来源
- [server/app.py:1-108](file://server/app.py#L1-L108)
- [server/config.py:1-75](file://server/config.py#L1-L75)

## 核心组件
- 统一响应格式
  - 成功：{ code: 0, data: ..., message: "ok" }
  - 失败：{ code: 非0, data: null, message: "..." }，并附带HTTP状态码
- 全局错误处理
  - 400/404/405/500 均返回统一JSON
- 配置项
  - API_PREFIX="/api"
  - 上传限制：单次最多6张，单请求最大32MB
  - OSS开关由环境变量决定，缺失时降级本地存储
  - 缩略图边长、压缩阈值、签名URL有效期等

章节来源
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/app.py:79-96](file://server/app.py#L79-L96)
- [server/config.py:30-75](file://server/config.py#L30-L75)

## 架构总览
```mermaid
sequenceDiagram
participant Client as "客户端"
participant Flask as "Flask 应用"
participant BP as "领域蓝图"
participant SVC as "服务层"
participant DB as "SQLite(WAL)"
participant OSS as "对象存储(可选)"
Client->>Flask : HTTP 请求 /api/...
Flask->>BP : 路由分发
BP->>SVC : 调用业务方法
SVC->>DB : 读写数据
alt 涉及图片
SVC->>OSS : 上传/下载/删除
end
SVC-->>BP : 业务结果
BP-->>Client : 统一JSON响应
```

图表来源
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)
- [server/services/_db.py:16-34](file://server/services/_db.py#L16-L34)

## 详细组件分析

### 通用约定
- 基础路径：/api
- 认证授权：当前实现未启用鉴权中间件；如需生产环境使用，请在Flask层增加鉴权中间件并在网关层配合限流与WAF
- 请求头
  - application/json：用于JSON请求体
  - multipart/form-data：用于文件上传
- 响应体
  - JSON：{ code, data, message }
  - 二进制：如图片、导出文件，直接返回字节流
- 分页：当前未实现分页，列表接口返回全量数据
- 时间格式：ISO 8601 UTC（Z结尾）

章节来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)

### 鸟只管理（Birds）
- 列表
  - GET /api/birds
  - 查询参数
    - status：过滤状态（keeping/transferred/deceased/all）
    - breedTagId：按品种标签ID筛选
    - search：模糊匹配昵称或脚环号
  - 响应：数组，元素包含id、name、sex、breedTagId、genotypeTagId、ringId、birthDateMode、birthYear/Month/Day、avatarPhotoId、source、notes、status、transferType/Note、deathDate/Cause/Note、fatherType/BirdId/Text、motherType/BirdId/Text、createdAt、updatedAt、breedTag、galleryPhotoIds、parentPhotos、offspring、stages 等
- 详情
  - GET /api/birds/{bird_id}
  - 响应：同列表项结构
- 创建
  - POST /api/birds
  - 请求体：JSON，必填 name；可选 fatherBirdId/motherBirdId 等
  - 校验：脚环号唯一性、父子关系循环引用检查
- 更新
  - PUT /api/birds/{bird_id}
  - 请求体：JSON，仅提交需要更新的字段
- 删除
  - DELETE /api/birds/{bird_id}
  - 行为：解除后代父/母引用、级联删除关联事件与照片、清理OSS文件键

```mermaid
flowchart TD
Start(["进入 create/update"]) --> CheckCycle["校验父子关系是否成环"]
CheckCycle --> |通过| ValidateRing["校验脚环号唯一性"]
ValidateRing --> Persist["持久化到数据库"]
Persist --> LinkPhotos["关联 gallery/parent 照片"]
LinkPhotos --> Return(["返回鸟只详情"])
CheckCycle --> |不通过| Err["返回 400 错误"]
ValidateRing --> |重复| Err
```

图表来源
- [server/routes/birds.py:29-56](file://server/routes/birds.py#L29-L56)
- [server/services/bird_service.py:75-157](file://server/services/bird_service.py#L75-L157)

章节来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)

### 标签管理（Tags）
- 列表
  - GET /api/tags
  - 查询参数
    - category：breed/genotype/breeding_stage/knowledge_category
  - 响应：数组，每项含 id/name/category/is_preset/max_chars/refCount 等
- 创建
  - POST /api/tags
  - 请求体：{ name, category, maxChars? }
  - 规则：同类型同名去重；长度受maxChars限制
- 改名
  - PUT /api/tags/{tag_id}
  - 请求体：{ name }
- 删除
  - DELETE /api/tags/{tag_id}?confirm=true
  - 行为：若存在引用且未确认，返回 { needConfirm, refCount }；确认后级联替换为系统保留【未知】标签

```mermaid
classDiagram
class TagService {
+list_tags(category) list
+create_tag(name, category, max_chars) dict
+rename_tag(tag_id, new_name) dict
+delete_tag(tag_id, confirm) dict
}
class DBUtil {
+connect() Connection
+fetch_all(sql, params) list
+fetch_one(sql, params) dict
}
TagService --> DBUtil : "使用"
```

图表来源
- [server/routes/tags.py:12-44](file://server/routes/tags.py#L12-L44)
- [server/services/tag_service.py:14-123](file://server/services/tag_service.py#L14-L123)
- [server/services/_db.py:16-52](file://server/services/_db.py#L16-L52)

章节来源
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-L44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-L123)

### 繁殖管理（Breeding）
- 配对列表
  - GET /api/pairs
- 繁殖事件
  - GET /api/breeding-events?birdId=&pairId=
  - POST /api/breeding-events
  - GET /api/breeding-events/{event_id}
  - PUT /api/breeding-events/{event_id}
  - DELETE /api/breeding-events/{event_id}
- 阶段
  - POST /api/breeding-events/{event_id}/stages
  - PUT /api/stages/{stage_id}
  - DELETE /api/stages/{stage_id}
- 幼鸟建档
  - POST /api/breeding-events/{event_id}/chicks
  - 请求体：{ chicks: [...] }

章节来源
- [server/routes/breeding.py:1-86](file://server/routes/breeding.py#L1-L86)

### 知识条目（Knowledge）
- 列表
  - GET /api/knowledge?categoryTagId=&search=
- 详情
  - GET /api/knowledge/{kb_id}
- 创建
  - POST /api/knowledge
  - 必填 title
- 更新
  - PUT /api/knowledge/{kb_id}
- 删除
  - DELETE /api/knowledge/{kb_id}

章节来源
- [server/routes/knowledge.py:1-50](file://server/routes/knowledge.py#L1-L50)

### 照片（Photos）
- 上传
  - POST /api/photos/upload
  - 表单字段：files（多文件，最多6个）
  - 响应：上传结果数组（含原图/缩略图key等信息）
- 信息
  - GET /api/photos/{photo_id}
- 原图
  - GET /api/photos/{photo_id}/full
  - 响应：image/jpeg，带浏览器缓存头
- 缩略图
  - GET /api/photos/{photo_id}/thumb
  - 响应：image/jpeg，带浏览器缓存头
- 删除
  - DELETE /api/photos/{photo_id}

```mermaid
sequenceDiagram
participant C as "客户端"
participant R as "路由 photos"
participant S as "服务 photo_service"
participant OSS as "对象存储"
participant Cache as "本地缓存"
C->>R : POST /api/photos/upload (multipart)
R->>S : upload_files(files)
S->>OSS : 上传原图/生成缩略图并上传
OSS-->>S : 返回 key
S-->>R : 返回结果
R-->>C : 统一JSON响应
C->>R : GET /api/photos/{id}/full
R->>S : get_photo(id)
S-->>R : 返回 oss_key/thumbnail_key
R->>Cache : 读取缓存
alt 命中
Cache-->>R : 返回字节
else 未命中
R->>OSS : 下载原图
OSS-->>R : 返回字节
R->>Cache : 写入缓存
end
R-->>C : image/jpeg
```

图表来源
- [server/routes/photos.py:52-112](file://server/routes/photos.py#L52-L112)

章节来源
- [server/routes/photos.py:1-112](file://server/routes/photos.py#L1-L112)

### 导出与报告（Export）
- 全量导出
  - GET /api/export
  - 响应：application/json，触发下载，文件名含时间戳
- 成长报告
  - GET /api/reports/bird/{bird_id}
  - 响应：聚合后的JSON数据

章节来源
- [server/routes/export.py:1-33](file://server/routes/export.py#L1-L33)

## 依赖关系分析
- 路由层依赖服务层，服务层依赖数据库工具与外部存储（OSS）
- 统一响应模块被各路由复用
- 配置集中管理，影响上传大小、OSS开关、静态资源路径等

```mermaid
graph LR
Routes["routes/*"] --> Services["services/*"]
Services --> DB["_db.py"]
Services --> OSS["oss_client.py(外部)"]
Routes --> Resp["lib/response.py"]
App["app.py"] --> Routes
App --> Conf["config.py"]
```

图表来源
- [server/app.py:52-61](file://server/app.py#L52-L61)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)
- [server/services/_db.py:16-34](file://server/services/_db.py#L16-L34)

章节来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-75](file://server/config.py#L30-L75)

## 性能与容量
- 数据库
  - SQLite WAL模式提升并发读性能
  - 常用字段已建索引（如状态、品种标签、亲鸟ID、类别等）
- 图片
  - 服务端对大于阈值的原图自动压缩至目标大小
  - 缩略图固定边长，减少带宽
  - 本地缓存OSS对象，降低远程IO
- 上传
  - 单次最多6张，单请求最大32MB
- 建议
  - 列表接口后续可引入分页与排序
  - 热点图片可结合CDN加速
  - 导出大文件建议在异步任务中生成并提供下载链接

章节来源
- [server/services/_db.py:16-21](file://server/services/_db.py#L16-L21)
- [server/db/schema.sql:18-108](file://server/db/schema.sql#L18-L108)
- [server/config.py:36-47](file://server/config.py#L36-L47)
- [server/routes/photos.py:16-49](file://server/routes/photos.py#L16-L49)

## 安全与合规
- 环境变量敏感信息
  - OSS密钥仅从环境变量读取，禁止硬编码
- 上传安全
  - 限制文件数量与大小，白名单扩展名
- 同源与跨域
  - 开发环境开启CORS；生产建议严格限定允许源
- 鉴权与会话
  - 当前未启用鉴权；生产需增加鉴权中间件（如JWT/OAuth），并在网关层做速率限制与IP白名单
- 内容安全
  - 图片输出设置浏览器缓存头，避免频繁拉取
  - 导出文件使用attachment响应头强制下载

章节来源
- [server/config.py:58-75](file://server/config.py#L58-L75)
- [server/app.py:48-48](file://server/app.py#L48-L48)
- [server/routes/photos.py:82-101](file://server/routes/photos.py#L82-L101)
- [server/routes/export.py:20-24](file://server/routes/export.py#L20-L24)

## 版本控制与兼容性
- 版本策略
  - 通过统一前缀 /api 承载版本演进；未来可在前缀中加入版本号（如 /api/v1）
- 向后兼容
  - 新增字段默认可选，旧客户端忽略未知字段
  - 删除字段需废弃周期与迁移说明
- 错误码
  - HTTP状态码表示粗粒度错误；业务code表示细粒度错误，保持向前兼容

章节来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/lib/response.py:1-12](file://server/lib/response.py#L1-L12)

## 客户端集成指南
- 基础用法
  - 使用内置API封装，默认BASE=/api，超时15秒
  - 支持GET/POST/PUT/DELETE与rawGet（用于导出下载）
- 请求头
  - JSON请求：Content-Type: application/json
  - 文件上传：multipart/form-data（isForm=true）
- 错误处理
  - 当响应json.code!==0时抛出错误，携带message与code
  - 无网络时抛出offline标记的错误
- 示例（概念性）
  - 获取鸟只列表：API.get("/birds", { status: "keeping" })
  - 上传图片：API.post("/photos/upload", formData, { isForm: true })
  - 导出全量数据：API.rawGet("/export")

章节来源
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)

## API测试与调试
- 推荐工具
  - curl：快速验证端点与错误码
  - Postman/Apifox：构造复杂请求、批量断言
  - 浏览器开发者工具：查看网络请求与响应
- 常见用例
  - 健康检查：GET /api/birds（空列表应返回code=0）
  - 参数校验：POST /api/birds 缺少name应返回400
  - 资源不存在：GET /api/birds/invalid-id 应返回404
  - 图片访问：GET /api/photos/{id}/thumb 应返回200与图片数据
  - 导出：GET /api/export 应触发下载

章节来源
- [server/lib/response.py:15-24](file://server/lib/response.py#L15-L24)
- [server/routes/birds.py:21-26](file://server/routes/birds.py#L21-L26)
- [server/routes/photos.py:90-103](file://server/routes/photos.py#L90-L103)
- [server/routes/export.py:15-24](file://server/routes/export.py#L15-L24)

## 故障排查
- 常见问题
  - 上传失败：检查文件大小与数量限制、扩展名白名单
  - 图片无法加载：确认photo记录存在且OSS可用；检查本地缓存目录权限
  - 导出为空：确认数据已初始化；检查导出服务逻辑
- 定位步骤
  - 查看HTTP状态码与响应body中的code/message
  - 检查数据库连接与WAL模式是否正常
  - 核对环境变量（OSS密钥、SECRET_KEY等）

章节来源
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/services/_db.py:16-34](file://server/services/_db.py#L16-L34)
- [server/config.py:58-75](file://server/config.py#L58-L75)

## 结论
本API文档覆盖了萌宠档案的核心接口与规范，包括统一响应、错误处理、图片上传与访问、数据导出等。当前实现未启用鉴权，生产部署建议补充鉴权、限流与监控。通过合理的缓存与压缩策略，系统在图片场景下具备良好性能表现。后续可按需在列表接口引入分页与排序，并通过API前缀进行版本化管理。