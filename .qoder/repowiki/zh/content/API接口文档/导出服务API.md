# 导出服务API

<cite>
**本文引用的文件**   
- [server/routes/export.py](file://server/routes/export.py)
- [server/services/export_service.py](file://server/services/export_service.py)
- [server/app.py](file://server/app.py)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/lib/oss_client.py](file://server/lib/oss_client.py)
- [server/services/_db.py](file://server/services/_db.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [client/js/components/report.js](file://client/js/components/report.js)
- [client/js/api.js](file://client/js/api.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口说明](#详细接口说明)
6. [依赖分析](#依赖分析)
7. [性能与扩展建议](#性能与扩展建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件为“萌宠档案”项目的数据导出服务 API 文档，覆盖当前已实现的导出能力：全量 JSON 导出、按鸟只聚合的成长报告数据。文档同时给出后续可扩展方向（选择性导出、PDF/Excel 导出、异步任务、进度跟踪、模板定制、定时任务）的设计建议与实现要点，便于在现有代码基础上平滑演进。

## 项目结构
导出功能由路由层、服务层、数据库工具与对象存储客户端共同组成，统一通过应用入口注册蓝图并暴露 RESTful 端点。

```mermaid
graph TB
subgraph "应用入口"
APP["Flask 应用<br/>app.py"]
end
subgraph "路由层"
BP_EXPORT["导出蓝图<br/>routes/export.py"]
end
subgraph "服务层"
SVC_EXPORT["导出服务<br/>services/export_service.py"]
end
subgraph "基础设施"
DB["_db 工具<br/>services/_db.py"]
OSS["OSS 客户端<br/>lib/oss_client.py"]
RESP["统一响应<br/>lib/response.py"]
CFG["配置<br/>config.py"]
end
subgraph "前端"
REPORT_JS["report.js 调用报告接口"]
API_JS["api.js 请求封装"]
end
APP --> BP_EXPORT
BP_EXPORT --> SVC_EXPORT
SVC_EXPORT --> DB
SVC_EXPORT --> OSS
BP_EXPORT --> RESP
APP --> CFG
REPORT_JS --> BP_EXPORT
API_JS --> APP
```

图表来源
- [server/app.py:50-61](file://server/app.py#L50-L61)
- [server/routes/export.py:12-32](file://server/routes/export.py#L12-L32)
- [server/services/export_service.py:11-131](file://server/services/export_service.py#L11-L131)
- [server/services/_db.py:24-52](file://server/services/_db.py#L24-L52)
- [server/lib/oss_client.py:144-148](file://server/lib/oss_client.py#L144-L148)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)
- [server/config.py:30-47](file://server/config.py#L30-L47)
- [client/js/components/report.js:28-36](file://client/js/components/report.js#L28-L36)
- [client/js/api.js:5-73](file://client/js/api.js#L5-L73)

章节来源
- [server/app.py:40-61](file://server/app.py#L40-L61)
- [server/routes/export.py:1-32](file://server/routes/export.py#L1-L32)
- [server/services/export_service.py:1-131](file://server/services/export_service.py#L1-L131)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/config.py:30-47](file://server/config.py#L30-L47)

## 核心组件
- 路由层：定义导出相关 REST 端点，负责参数解析与响应包装。
- 服务层：聚合多表数据、生成签名 URL、组装导出/报告数据结构。
- 数据库工具：提供 SQLite 连接、WAL 模式、行转字典等基础能力。
- 对象存储客户端：根据环境变量自动选择 OSS 或本地降级，返回可访问的 URL。
- 统一响应：规范成功/错误返回格式。
- 前端：报告页面通过 API 获取聚合数据，并在浏览器侧渲染与导出图片。

章节来源
- [server/routes/export.py:15-32](file://server/routes/export.py#L15-L32)
- [server/services/export_service.py:11-131](file://server/services/export_service.py#L11-L131)
- [server/services/_db.py:16-52](file://server/services/_db.py#L16-L52)
- [server/lib/oss_client.py:110-148](file://server/lib/oss_client.py#L110-L148)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)
- [client/js/components/report.js:28-56](file://client/js/components/report.js#L28-L56)
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)

## 架构总览
导出服务采用“路由 → 服务 → 数据/存储”的分层架构。所有导出结果均基于 SQLite 查询与对象存储签名 URL 拼装而成；报告聚合则围绕单只鸟的数据进行关联查询与结构化组装。

```mermaid
sequenceDiagram
participant FE as "前端(report.js)"
participant API as "Flask 应用(app.py)"
participant RT as "导出路由(routes/export.py)"
participant SV as "导出服务(services/export_service.py)"
participant DB as "SQLite(_db.py)"
participant OSS as "OSS 客户端(oss_client.py)"
FE->>API : GET /api/reports/bird/ : id
API->>RT : 分发到 report(bird_id)
RT->>SV : aggregate_report(bird_id)
SV->>DB : 查询 bird/parent/tag/stage/photo
DB-->>SV : 原始记录集
SV->>OSS : get_access_url(key, expires)
OSS-->>SV : 可访问 URL
SV-->>RT : 聚合后的报告数据
RT-->>FE : {code : 0, data : {cover,parents,timeline,ending}}
```

图表来源
- [server/app.py:50-61](file://server/app.py#L50-L61)
- [server/routes/export.py:27-32](file://server/routes/export.py#L27-L32)
- [server/services/export_service.py:41-116](file://server/services/export_service.py#L41-L116)
- [server/services/_db.py:43-52](file://server/services/_db.py#L43-L52)
- [server/lib/oss_client.py:144-148](file://server/lib/oss_client.py#L144-L148)
- [client/js/components/report.js:28-36](file://client/js/components/report.js#L28-L36)

## 详细接口说明

### 通用约定
- 基础路径：/api
- 统一响应体：{ code: 0|非0, data: ..., message: "..." }，code=0 表示成功
- 错误处理：HTTP 状态码用于粗粒度分类，业务错误通过 code/message 表达
- 超时：前端默认 15s 超时

章节来源
- [server/config.py:30-31](file://server/config.py#L30-L31)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)
- [client/js/api.js:5-73](file://client/js/api.js#L5-L73)

### 全量数据导出
- 方法：GET
- 路径：/api/export
- 描述：导出系统内全部实体（鸟、标签、繁殖事件、阶段、知识条目、照片）为 JSON 文件下载。照片字段包含可直接访问的签名 URL。
- 请求参数：无
- 响应类型：application/json（以附件形式下载）
- 文件名：mengchong-export-{YYYYMMDDHHmmSS}.json
- 成功响应：直接返回 JSON 文本（浏览器触发下载）
- 错误处理：
  - 404：资源不存在（全局错误处理器）
  - 405：方法不被允许
  - 500：服务器内部错误
- 注意事项：
  - 大体积导出时可能受限于请求大小限制（MAX_CONTENT_LENGTH），但导出为下载流不受上传限制影响
  - 如需分页/过滤，可在后续版本增加查询参数

章节来源
- [server/routes/export.py:15-24](file://server/routes/export.py#L15-L24)
- [server/services/export_service.py:11-38](file://server/services/export_service.py#L11-L38)
- [server/app.py:79-96](file://server/app.py#L79-L96)
- [server/config.py:36-38](file://server/config.py#L36-L38)

### 成长报告聚合（供前端渲染与截图）
- 方法：GET
- 路径：/api/reports/bird/{bird_id}
- 描述：聚合指定鸟只的封面信息、亲鸟信息、繁殖时间线及结尾状态，供前端 report.js 渲染并生成 PNG 图片。
- 路径参数：
  - bird_id：字符串，鸟只主键
- 响应体（code=0 时 data 结构）：
  - cover：封面信息（名称、性别、头像 URL、出生日期模式与具体日期、品种名）
  - parents：父/母信息（可为文本或关联鸟只，含头像 URL）
  - timeline：时间线数组（阶段名、日期、内容、缩略图 URL 列表）
  - ending：结尾信息（状态、年龄文本）
- 错误处理：
  - 404：当 bird_id 不存在时返回“鸟只不存在”
  - 其他 HTTP 错误遵循全局错误处理器
- 前端交互：
  - 前端调用后渲染 DOM，使用 html2canvas 生成 PNG 并支持保存/分享

章节来源
- [server/routes/export.py:27-32](file://server/routes/export.py#L27-L32)
- [server/services/export_service.py:41-116](file://server/services/export_service.py#L41-L116)
- [client/js/components/report.js:28-56](file://client/js/components/report.js#L28-L56)

### 数据模型参考（导出与报告所用）
以下为导出与报告聚合涉及的核心表结构摘要，便于理解数据关系与字段含义。

```mermaid
erDiagram
TAG {
text id PK
text name
text category
integer is_preset
integer max_chars
text created_at
text updated_at
}
BIRD {
text id PK
text name
text sex
text breed_tag_id FK
text genotype_tag_id FK
text ring_id
text birth_date_mode
integer birth_year
integer birth_month
integer birth_day
text avatar_photo_id FK
text source
text notes
text status
text transfer_type
text transfer_note
text death_date
text death_cause
text death_note
text father_type
text father_bird_id FK
text father_text
text mother_type
text mother_bird_id FK
text mother_text
text created_at
text updated_at
}
PHOTO {
text id PK
text oss_key
text thumbnail_key
integer original_size
integer width
integer height
integer is_avatar
text cropped_key
text created_at
text updated_at
}
BREEDING_EVENT {
text id PK
text father_bird_id FK
text mother_bird_id FK
text start_date
text status
text notes
text created_at
text updated_at
}
BREEDING_STAGE {
text id PK
text breeding_event_id FK
text tag_id FK
text date
text content
integer egg_count
integer hatch_count
text chick_ids
text created_at
text updated_at
}
KNOWLEDGE_ENTRY {
text id PK
text title
text category_tag_id FK
text content
text source_url
text created_at
text updated_at
}
STAGE_PHOTO {
text stage_id FK
text photo_id FK
}
TAG ||--o{ BIRD : "breed/genotype"
BIRD ||--o{ BREEDING_EVENT : "father/mother"
BREEDING_EVENT ||--o{ BREEDING_STAGE : "contains"
TAG ||--o{ BREEDING_STAGE : "tag"
PHOTO ||--o{ STAGE_PHOTO : "stage photos"
BIRD ||--o{ PHOTO : "avatar"
```

图表来源
- [server/db/schema.sql:9-130](file://server/db/schema.sql#L9-L130)

## 依赖分析
- 路由对服务的依赖：导出路由仅依赖 export_service 提供的两个函数，职责清晰、耦合度低。
- 服务对基础设施的依赖：
  - _db：提供 db_connection、fetch_all/fetch_one 等基础查询能力
  - oss_client：提供 get_access_url 生成可访问的签名 URL
  - config：读取 SIGNED_URL_EXPIRES 等配置
- 统一响应：error_response/success/not_found 贯穿路由层，保证前后端一致的错误语义。

```mermaid
classDiagram
class ExportRoute {
+export_all()
+report(bird_id)
}
class ExportService {
+export_all() dict
+aggregate_report(bird_id) dict
}
class DbUtil {
+db_connection()
+fetch_all(sql,params) list
+fetch_one(sql,params) dict
}
class OssClient {
+get_access_url(key,expires) str
}
class Response {
+success(data,message)
+not_found(message)
+error_response(code,message,http_status)
}
ExportRoute --> ExportService : "调用"
ExportService --> DbUtil : "查询"
ExportService --> OssClient : "生成URL"
ExportRoute --> Response : "包装响应"
```

图表来源
- [server/routes/export.py:15-32](file://server/routes/export.py#L15-L32)
- [server/services/export_service.py:11-131](file://server/services/export_service.py#L11-L131)
- [server/services/_db.py:24-52](file://server/services/_db.py#L24-L52)
- [server/lib/oss_client.py:144-148](file://server/lib/oss_client.py#L144-L148)
- [server/lib/response.py:11-24](file://server/lib/response.py#L11-L24)

章节来源
- [server/routes/export.py:1-32](file://server/routes/export.py#L1-L32)
- [server/services/export_service.py:1-131](file://server/services/export_service.py#L1-L131)
- [server/services/_db.py:16-52](file://server/services/_db.py#L16-L52)
- [server/lib/oss_client.py:110-148](file://server/lib/oss_client.py#L110-L148)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)

## 性能与扩展建议

### 当前特性
- 同步导出：全量导出与报告聚合均为同步执行，适合中小体量数据
- 签名 URL：照片链接通过 OSS 签名或本地直链返回，避免服务端代理大文件
- 前端渲染：报告在前端生成 PNG，降低服务端 PDF 生成压力

### 可扩展方向（设计建议）
- 选择性数据导出
  - 新增查询参数：如 status、breedTagId、dateRange、includePhotos=false 等
  - 在服务层按条件过滤，减少不必要字段与关联数据
- PDF/Excel 导出
  - PDF：引入服务端 PDF 生成库（如 WeasyPrint/ReportLab），将 HTML 模板转为 PDF
  - Excel：使用 openpyxl/xlsxwriter 生成 .xlsx，支持多 sheet 与样式
- 异步处理与进度跟踪
  - 引入消息队列（如 Redis/RabbitMQ）+ Celery 或 APScheduler
  - 新增任务管理端点：创建任务、查询状态、获取进度、下载完成文件
  - 状态机：pending → running → completed/failed，失败重试与告警
- 大文件处理
  - 分片导出：按实体分批写入流式响应，避免一次性构建大对象
  - 压缩输出：gzip 压缩 JSON 或打包 zip 下载
- 导出模板定制
  - 模板引擎：Jinja2 模板 + 变量注入，支持用户自定义字段与布局
  - 模板版本化：保留历史模板，支持回滚与灰度发布
- 定时任务配置
  - 基于 APScheduler 或外部调度器，支持 cron 表达式
  - 任务持久化与幂等：重复触发不产生重复数据

[本节为概念性建议，无需源码引用]

## 故障排查指南
- 404 资源不存在
  - 检查 bird_id 是否存在于 bird 表
  - 确认路由前缀是否正确（/api）
- 405 方法不被允许
  - 确认使用 GET 方法访问导出/报告接口
- 500 服务器内部错误
  - 检查 SQLite 是否可用、WAL 模式是否正常
  - 检查 OSS 环境变量是否缺失导致降级异常
- 报告图片无法加载
  - 确认签名 URL 有效期（SIGNED_URL_EXPIRES）
  - 若使用本地存储，确认 /static/uploads 路由可达

章节来源
- [server/app.py:79-96](file://server/app.py#L79-L96)
- [server/services/_db.py:16-22](file://server/services/_db.py#L16-L22)
- [server/config.py:46-47](file://server/config.py#L46-L47)
- [server/lib/oss_client.py:110-124](file://server/lib/oss_client.py#L110-L124)

## 结论
当前导出服务提供了稳定的全量 JSON 导出与按鸟只聚合的报告数据接口，满足日常备份与可视化需求。建议在后续迭代中逐步引入选择性导出、PDF/Excel 导出、异步任务与进度跟踪、模板定制与定时任务等能力，以提升系统的可扩展性与用户体验。