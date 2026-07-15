# 繁殖管理API

<cite>
**本文引用的文件**   
- [server/routes/breeding.py](file://server/routes/breeding.py)
- [server/services/breeding_service.py](file://server/services/breeding_service.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [server/lib/response.py](file://server/lib/response.py)
- [server/app.py](file://server/app.py)
- [client/js/api.js](file://client/js/api.js)
- [client/js/pages/breeding.js](file://client/js/pages/breeding.js)
- [client/js/pages/breeding-detail.js](file://client/js/pages/breeding-detail.js)
</cite>

## 更新摘要
**变更内容**   
- 版本52后端API查询优化：breeding_service.py中的阶段更新查询从SELECT id改为SELECT *，确保完整阶段对象可用于验证和处理，防止潜在的null引用错误
- 更新了相关接口说明以反映查询优化改进
- 增强了数据完整性保障说明

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口说明](#详细接口说明)
6. [依赖与数据模型](#依赖与数据模型)
7. [性能与一致性](#性能与一致性)
8. [故障排查](#故障排查)
9. [结论](#结论)
10. [附录：调用示例与集成指南](#附录调用示例与集成指南)

## 简介
本文件为"繁殖管理模块"的完整RESTful API文档，覆盖以下能力：
- 繁殖配对管理：按公鸟×母鸟分组展示、统计事件数与出壳总数
- 繁殖阶段跟踪：添加/更新/删除阶段（如"下蛋""破壳"等），支持蛋数、出壳数、描述、照片关联
- 后代记录：批量创建幼鸟并自动关联亲鸟与繁殖事件
- 查询与统计：按鸟或配对筛选繁殖事件；返回聚合视图

所有端点统一前缀 /api，遵循统一的JSON响应格式。

**版本52更新**：后端API查询优化，提升了阶段更新操作的稳定性和数据完整性保障。

## 项目结构
后端采用Flask蓝图组织路由，业务逻辑集中在服务层，数据库使用SQLite并通过WAL模式提升并发读性能。前端通过JS封装的API客户端发起请求，页面组件负责交互与渲染。

```mermaid
graph TB
subgraph "前端"
A["breeding.js<br/>列表页"] --> B["breeding-detail.js<br/>详情/新建页"]
C["api.js<br/>统一请求封装"]
end
subgraph "后端"
D["app.py<br/>注册蓝图/错误处理"]
E["routes/breeding.py<br/>HTTP路由"]
F["services/breeding_service.py<br/>业务逻辑"]
G["db/schema.sql<br/>表结构"]
H["lib/response.py<br/>统一响应"]
end
A --> C
B --> C
C --> D
D --> E
E --> F
F --> G
E --> H
```

图表来源
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/routes/breeding.py:1-86](file://server/routes/breeding.py#L1-L86)
- [server/services/breeding_service.py:1-254](file://server/services/breeding_service.py#L1-L254)
- [server/db/schema.sql:69-123](file://server/db/schema.sql#L69-L123)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/pages/breeding.js:1-67](file://client/js/pages/breeding.js#L1-L67)
- [client/js/pages/breeding-detail.js:1-343](file://client/js/pages/breeding-detail.js#L1-L343)

章节来源
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/config.py:30-31](file://server/config.py#L30-L31)

## 核心组件
- 路由层：定义HTTP方法与URL模式，解析参数，调用服务层，返回统一响应
- 服务层：实现业务规则（性别校验、状态约束、级联删除、自动建档等）
- 数据层：SQLite表结构与索引，提供连接上下文与工具函数
- 响应层：统一成功/失败JSON格式
- 前端：列表与详情页面，表单交互，错误提示与重试

**版本52优化**：服务层查询优化，特别是在阶段更新操作中，确保获取完整的阶段对象数据，提高系统稳定性。

章节来源
- [server/routes/breeding.py:1-86](file://server/routes/breeding.py#L1-L86)
- [server/services/breeding_service.py:1-254](file://server/services/breeding_service.py#L1-L254)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [client/js/pages/breeding.js:1-67](file://client/js/pages/breeding.js#L1-L67)
- [client/js/pages/breeding-detail.js:1-343](file://client/js/pages/breeding-detail.js#L1-L343)

## 架构总览
```mermaid
sequenceDiagram
participant UI as "前端页面"
participant API as "API客户端(api.js)"
participant APP as "Flask应用(app.py)"
participant RT as "路由(breeding.py)"
participant SVC as "服务(breeding_service.py)"
participant DB as "SQLite(schema.sql)"
UI->>API : GET /api/pairs
API->>APP : HTTP GET /api/pairs
APP->>RT : 分发到 pairs()
RT->>SVC : list_pairs()
SVC->>DB : 读取 breeding_event/bird/stage
DB-->>SVC : 结果集
SVC-->>RT : 聚合后的配对视图
RT-->>APP : success(data)
APP-->>API : JSON {code : 0,data,...}
API-->>UI : data
```

图表来源
- [server/app.py:52-60](file://server/app.py#L52-L60)
- [server/routes/breeding.py:12-14](file://server/routes/breeding.py#L12-L14)
- [server/services/breeding_service.py:14-46](file://server/services/breeding_service.py#L14-L46)
- [server/db/schema.sql:69-96](file://server/db/schema.sql#L69-96)
- [client/js/api.js:25-58](file://client/js/api.js#L25-L58)

## 详细接口说明

### 通用约定
- 基础路径：/api
- 成功响应：{ code: 0, data: ..., message: "ok" }
- 失败响应：{ code: 非0, data: null, message: "..." }，HTTP状态码由服务端设置
- 认证：当前未启用鉴权，生产环境建议增加鉴权中间件
- 时间字段：ISO8601字符串（UTC）

章节来源
- [server/lib/response.py:11-23](file://server/lib/response.py#L11-L23)
- [server/config.py:30-31](file://server/config.py#L30-L31)

---

### 1) 获取配对列表（含统计）
- 方法：GET
- URL：/api/pairs
- 功能：按公鸟×母鸟分组，返回每对的事件数量与历史出壳总数，以及最近事件的简要信息
- 请求参数：无
- 响应data结构（数组项）：
  - pairKey: string（父鸟ID__母鸟ID）
  - fatherBird: object（id, name, sex, avatarPhotoId）
  - motherBird: object（同上）
  - eventCount: number
  - totalHatch: number
  - events: array（包含该对的部分事件摘要）
- 错误：无特殊业务错误；网络/服务器错误按统一格式返回

章节来源
- [server/routes/breeding.py:12-14](file://server/routes/breeding.py#L12-L14)
- [server/services/breeding_service.py:14-46](file://server/services/breeding_service.py#L14-L46)
- [server/db/schema.sql:69-96](file://server/db/schema.sql#L69-96)

---

### 2) 查询繁殖事件
- 方法：GET
- URL：/api/breeding-events
- 查询参数：
  - birdId: string（可选）——按单只鸟筛选（作为父或母）
  - pairId: string（可选）——格式为"父鸟ID__母鸟ID"，按配对筛选
- 响应data：事件列表，每项包含父/母鸟对象、开始日期、状态、备注、创建/更新时间等
- 错误：无特殊业务错误

章节来源
- [server/routes/breeding.py:17-21](file://server/routes/breeding.py#L17-L21)
- [server/services/breeding_service.py:49-58](file://server/services/breeding_service.py#L49-58)

---

### 3) 创建繁殖事件
- 方法：POST
- URL：/api/breeding-events
- 请求体：
  - fatherBirdId: string（必填）
  - motherBirdId: string（必填）
  - startDate: string（必填，YYYY-MM-DD）
  - status: string（可选，默认 active；允许值：active/completed/failed）
  - notes: string（可选）
- 业务规则：
  - 父鸟必须存在且性别为male
  - 母鸟必须存在且性别为female
  - 不存在则返回400错误
- 响应data：新创建的繁殖事件详情（含父/母鸟对象）
- 错误：
  - 400：缺少必填字段或性别校验失败
  - 404：父/母鸟不存在

章节来源
- [server/routes/breeding.py:24-30](file://server/routes/breeding.py#L24-30)
- [server/services/breeding_service.py:72-93](file://server/services/breeding_service.py#L72-93)
- [server/db/schema.sql:70-79](file://server/db/schema.sql#L70-79)

---

### 4) 获取单个繁殖事件（含阶段）
- 方法：GET
- URL：/api/breeding-events/{event_id}
- 路径参数：event_id: string
- 响应data：事件详情 + stages数组（按日期升序）
- 错误：
  - 404：事件不存在

章节来源
- [server/routes/breeding.py:33-38](file://server/routes/breeding.py#L33-38)
- [server/services/breeding_service.py:61-69](file://server/services/breeding_service.py#L61-69)

---

### 5) 更新繁殖事件
- 方法：PUT
- URL：/api/breeding-events/{event_id}
- 路径参数：event_id: string
- 请求体（可部分更新）：
  - startDate: string（可选）
  - status: string（可选，默认 active）
  - notes: string（可选）
- 响应data：更新后的事件详情
- 错误：
  - 400：事件不存在

章节来源
- [server/routes/breeding.py:41-47](file://server/routes/breeding.py#L41-47)
- [server/services/breeding_service.py:96-106](file://server/services/breeding_service.py#L96-106)

---

### 6) 删除繁殖事件（级联）
- 方法：DELETE
- URL：/api/breeding-events/{event_id}
- 路径参数：event_id: string
- 行为：删除事件及其所有阶段与阶段照片
- 响应data：{ deleted: true }
- 错误：无特殊业务错误

章节来源
- [server/routes/breeding.py:50-52](file://server/routes/breeding.py#L50-52)
- [server/services/breeding_service.py:109-116](file://server/services/breeding_service.py#L109-116)
- [server/db/schema.sql:119-123](file://server/db/schema.sql#L119-123)

---

### 7) 添加阶段
- 方法：POST
- URL：/api/breeding-events/{event_id}/stages
- 路径参数：event_id: string
- 请求体：
  - tagId: string（必填，阶段标签ID）
  - date: string（必填，YYYY-MM-DD）
  - content: string（可选，≤100字）
  - eggCount: number（可选，仅"下蛋"阶段常用）
  - hatchCount: number（可选，仅"破壳"阶段常用）
  - photoIds: string[]（可选，阶段照片关联）
- 响应data：新增的阶段对象（含chickIds数组）
- 错误：
  - 400：事件不存在

章节来源
- [server/routes/breeding.py:55-61](file://server/routes/breeding.py#L55-61)
- [server/services/breeding_service.py:119-138](file://server/services/breeding_service.py#L119-138)
- [server/db/schema.sql:83-96](file://server/db/schema.sql#L83-96)

---

### 8) 更新阶段
- 方法：PUT
- URL：/api/stages/{stage_id}
- 路径参数：stage_id: string
- 请求体（可部分更新）：
  - tagId: string（可选）
  - date: string（可选）
  - content: string（可选）
  - eggCount: number（可选）
  - hatchCount: number（可选）
  - chickIds: string[]（可选，不传则保留原值）
  - photoIds: string[]（可选，重关联照片）
- 响应data：更新后的阶段对象
- 错误：
  - 400：阶段不存在

**版本52优化**：更新操作现在使用`SELECT *`查询获取完整的阶段对象，确保在处理阶段数据时的完整性和稳定性，避免潜在的null引用错误。

章节来源
- [server/routes/breeding.py:64-70](file://server/routes/breeding.py#L64-70)
- [server/services/breeding_service.py:141-158](file://server/services/breeding_service.py#L141-158)

---

### 9) 删除阶段
- 方法：DELETE
- URL：/api/stages/{stage_id}
- 路径参数：stage_id: string
- 行为：删除阶段及阶段照片关联
- 响应data：{ deleted: true }
- 错误：无特殊业务错误

章节来源
- [server/routes/breeding.py:73-75](file://server/routes/breeding.py#L73-75)
- [server/services/breeding_service.py:161-165](file://server/services/breeding_service.py#L161-165)

---

### 10) 批量创建幼鸟（破壳建档）
- 方法：POST
- URL：/api/breeding-events/{event_id}/chicks
- 路径参数：event_id: string
- 请求体：
  - chicks: array（必填）
    - name: string（必填，去空白后非空）
    - sex: string（可选，默认 unknown；允许 male/female/unknown）
    - birthDate: string（可选，若不提供则使用事件开始日期）
    - breedTagId: string（可选，仅在父鸟存在时写入）
    - avatarPhotoId: string（可选）
- 业务规则：
  - 事件必须存在
  - 仅保存name非空的条目
  - 自动设置父/母类型为bird并关联对应亲鸟ID
  - 自动将新建的幼鸟ID追加到该事件中"破壳"阶段的chickIds中（若存在多个"破壳"阶段，全部追加）
- 响应data：已创建的幼鸟简表（包含id、name、sex、fatherBirdId、motherBirdId、breedingEventId）
- 错误：
  - 400：事件不存在

章节来源
- [server/routes/breeding.py:78-85](file://server/routes/breeding.py#L78-85)
- [server/services/breeding_service.py:168-206](file://server/services/breeding_service.py#L168-206)
- [server/db/schema.sql:21-49](file://server/db/schema.sql#L21-49)

## 依赖与数据模型

### 关键表关系
```mermaid
erDiagram
BREEDING_EVENT {
text id PK
text father_bird_id FK
text mother_bird_id FK
text start_date
enum status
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
int egg_count
int hatch_count
text chick_ids
text created_at
text updated_at
}
STAGE_PHOTO {
text stage_id FK
text photo_id FK
}
BIRD {
text id PK
text name
enum sex
text father_bird_id FK
text mother_bird_id FK
text birth_year
text birth_month
text birth_day
text avatar_photo_id FK
text source
text notes
enum status
text created_at
text updated_at
}
BREEDING_EVENT ||--o{ BREEDING_STAGE : "包含"
BREEDING_STAGE ||--o{ STAGE_PHOTO : "关联"
BIRD ||--o{ BREEDING_EVENT : "作为父/母"
```

图表来源
- [server/db/schema.sql:69-123](file://server/db/schema.sql#L69-123)

### 状态与枚举
- 繁殖事件状态：active、completed、failed
- 鸟类性别：male、female、unknown
- 鸟类状态：keeping、transferred、deceased
- 出生日精度：unknown、year_only、year_month、full

章节来源
- [server/db/schema.sql:21-49](file://server/db/schema.sql#L21-49)
- [server/db/schema.sql:70-79](file://server/db/schema.sql#L70-79)

## 性能与一致性
- 数据库：SQLite WAL模式，提高并发读性能
- 事务：每个服务方法在db_connection上下文中执行，异常回滚
- 索引：针对父/母鸟ID、事件ID、阶段ID建立索引，优化查询
- 前端超时：默认15秒超时，离线检测并给出友好提示

**版本52优化**：查询优化减少了不必要的字段选择，提高了阶段更新操作的性能和可靠性。

章节来源
- [server/services/_db.py:16-34](file://server/services/_db.py#L16-34)
- [server/db/schema.sql:80-96](file://server/db/schema.sql#L80-96)
- [client/js/api.js:21-23](file://client/js/api.js#L21-23)
- [client/js/api.js:50-58](file://client/js/api.js#L50-58)

## 故障排查
- 常见错误码
  - 400：参数缺失或校验失败（如父/母鸟不存在、性别不符）
  - 404：资源不存在（事件/阶段）
  - 405：请求方法不被允许
  - 500：服务器内部错误
- 前端错误处理
  - 统一捕获并显示message
  - 离线场景标记offline=true，引导重试
- 定位建议
  - 检查请求体字段是否齐全、类型是否正确
  - 确认父/母鸟是否存在且性别正确
  - 查看阶段标签是否为有效的breeding_stage类别

**版本52改进**：阶段更新操作的稳定性增强，减少了因数据不完整导致的潜在错误。

章节来源
- [server/lib/response.py:15-31](file://server/lib/response.py#L15-31)
- [server/app.py:80-95](file://server/app.py#L80-95)
- [client/js/api.js:44-58](file://client/js/api.js#L44-58)
- [client/js/pages/breeding.js:41-61](file://client/js/pages/breeding.js#L41-61)
- [client/js/pages/breeding-detail.js:15-21](file://client/js/pages/breeding-detail.js#L15-21)

## 结论
本模块以清晰的REST风格暴露繁殖管理核心能力，配合统一响应与事务保障，满足从配对管理、阶段跟踪到后代建档的完整流程。建议在后续版本中补充：
- 鉴权与权限控制
- 更丰富的统计与分析接口（如按年/月汇总）
- 阶段状态机与变更审计
- 图片上传与缩略图生成

**版本52成果**：通过查询优化显著提升了系统的稳定性和数据完整性，特别是在阶段更新操作中避免了潜在的null引用错误。

## 附录：调用示例与集成指南

### 基本调用示例（基于前端API客户端）
- 获取配对列表
  - 前端：window.API.get('/pairs')
  - 返回：data为配对数组
- 创建繁殖事件
  - 前端：window.API.post('/breeding-events', { fatherBirdId, motherBirdId, startDate, notes })
  - 返回：data为新事件详情
- 添加阶段
  - 前端：window.API.post(`/breeding-events/${eventId}/stages`, { tagId, date, content, eggCount/hatchCount, photoIds })
  - 返回：data为新阶段对象
- 更新阶段
  - 前端：window.API.put(`/stages/${stageId}`, { tagId, date, content, eggCount/hatchCount, chickIds, photoIds })
  - 返回：data为更新后的阶段对象
- 批量建档幼鸟
  - 前端：window.API.post(`/breeding-events/${eventId}/chicks`, { chicks: [{ name, sex }] })
  - 返回：data为已创建幼鸟简表

章节来源
- [client/js/pages/breeding.js:20](file://client/js/pages/breeding.js#L20)
- [client/js/pages/breeding-detail.js:137-146](file://client/js/pages/breeding-detail.js#L137-L146)
- [client/js/pages/breeding-detail.js:184-195](file://client/js/pages/breeding-detail.js#L184-L195)
- [client/js/pages/breeding-detail.js:220-228](file://client/js/pages/breeding-detail.js#L220-L228)
- [client/js/api.js:61-69](file://client/js/api.js#L61-L69)

### 业务规则与状态转换
- 创建事件
  - 父鸟性别必须为male，母鸟性别必须为female
  - 默认status=active
- 阶段
  - "下蛋"阶段常填写eggCount
  - "破壳"阶段常填写hatchCount
  - 阶段可关联多张照片
  - **版本52优化**：阶段更新操作现在确保获取完整的数据对象，提高处理稳定性
- 幼鸟建档
  - 自动关联父/母鸟与事件
  - 自动追加至"破壳"阶段的chickIds
- 删除事件
  - 级联删除其阶段与阶段照片

章节来源
- [server/services/breeding_service.py:72-93](file://server/services/breeding_service.py#L72-93)
- [server/services/breeding_service.py:119-138](file://server/services/breeding_service.py#L119-138)
- [server/services/breeding_service.py:141-158](file://server/services/breeding_service.py#L141-158)
- [server/services/breeding_service.py:168-206](file://server/services/breeding_service.py#L168-206)
- [server/services/breeding_service.py:109-116](file://server/services/breeding_service.py#L109-116)

### 流程图：批量建档幼鸟
```mermaid
flowchart TD
Start(["进入 create_chicks"]) --> CheckEvent["校验事件是否存在"]
CheckEvent --> |不存在| Err["抛出400错误"]
CheckEvent --> |存在| Loop["遍历 chicks 列表"]
Loop --> ValidateName{"name 去空白后非空?"}
ValidateName --> |否| Next["跳过该条"]
ValidateName --> |是| InsertBird["插入 bird 记录<br/>设置父/母类型与ID"]
InsertBird --> CollectIds["收集新生成的 bird.id"]
CollectIds --> Next
Next --> More{"还有下一条?"}
More --> |是| Loop
More --> |否| UpdateStage["查找该事件的"破壳"阶段<br/>追加 chickIds"]
UpdateStage --> Return["返回已创建幼鸟简表"]
Err --> End(["结束"])
Return --> End
```

图表来源
- [server/services/breeding_service.py:168-206](file://server/services/breeding_service.py#L168-206)

### 版本52查询优化详解
**优化内容**：在`update_stage`函数中，数据库查询从`SELECT id FROM breeding_stage WHERE id=?`改为`SELECT * FROM breeding_stage WHERE id=?`

**优化效果**：
- 确保获取完整的阶段对象数据，包括所有字段
- 避免因数据不完整导致的null引用错误
- 提高阶段更新操作的稳定性和可靠性
- 简化数据处理逻辑，减少额外的数据获取步骤

**影响范围**：主要影响阶段更新API端点的性能和稳定性，对其他功能无负面影响。

章节来源
- [server/services/breeding_service.py:141-158](file://server/services/breeding_service.py#L141-158)