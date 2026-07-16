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
- 新增用户所有权验证机制：所有繁殖相关API端点现在都包含用户身份验证和数据隔离检查
- 实现JOIN操作确保数据隔离：通过数据库JOIN查询确保用户只能访问其拥有的繁殖数据
- 增强安全性：防止跨用户数据访问，确保每个用户的数据独立性
- 更新认证中间件集成：在路由层添加用户上下文传递和权限验证逻辑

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
- **用户数据隔离**：基于用户身份的权限控制，确保数据访问安全

所有端点统一前缀 /api，遵循统一的JSON响应格式，并集成了用户所有权验证机制。

**版本更新**：新增用户所有权验证和JOIN操作确保数据隔离，提升了系统的安全性和数据完整性。

## 项目结构
后端采用Flask蓝图组织路由，业务逻辑集中在服务层，数据库使用SQLite并通过WAL模式提升并发读性能。前端通过JS封装的API客户端发起请求，页面组件负责交互与渲染。**新增用户认证中间件和数据隔离机制**。

```mermaid
graph TB
subgraph "前端"
A["breeding.js<br/>列表页"] --> B["breeding-detail.js<br/>详情/新建页"]
C["api.js<br/>统一请求封装"]
end
subgraph "后端"
D["app.py<br/>注册蓝图/错误处理"]
E["routes/breeding.py<br/>HTTP路由 + 用户验证"]
F["services/breeding_service.py<br/>业务逻辑 + JOIN查询"]
G["db/schema.sql<br/>表结构"]
H["lib/response.py<br/>统一响应"]
I["auth.py<br/>用户认证中间件"]
end
A --> C
B --> C
C --> D
D --> E
E --> I
I --> F
F --> G
E --> H
```

**图表来源**
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/routes/breeding.py:1-86](file://server/routes/breeding.py#L1-L86)
- [server/services/breeding_service.py:1-254](file://server/services/breeding_service.py#L1-L254)
- [server/db/schema.sql:69-123](file://server/db/schema.sql#L69-123)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/pages/breeding.js:1-67](file://client/js/pages/breeding.js#L1-L67)
- [client/js/pages/breeding-detail.js:1-343](file://client/js/pages/breeding-detail.js#L1-L343)

章节来源
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/config.py:30-31](file://server/config.py#L30-L31)

## 核心组件
- 路由层：定义HTTP方法与URL模式，解析参数，**集成用户认证和数据隔离验证**，调用服务层，返回统一响应
- 服务层：实现业务规则（性别校验、状态约束、级联删除、自动建档等），**使用JOIN操作确保数据访问权限**
- 数据层：SQLite表结构与索引，提供连接上下文与工具函数，**支持用户ID过滤的查询优化**
- 响应层：统一成功/失败JSON格式
- 前端：列表与详情页面，表单交互，错误提示与重试，**携带用户认证信息**

**更新**：增强了用户所有权验证机制，所有API端点现在都包含数据隔离检查，确保用户只能访问自己的繁殖数据。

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
participant AUTH as "认证中间件"
participant RT as "路由(breeding.py)"
participant SVC as "服务(breeding_service.py)"
participant DB as "SQLite(schema.sql)"
UI->>API : GET /api/pairs (带用户令牌)
API->>APP : HTTP GET /api/pairs
APP->>AUTH : 验证用户身份
AUTH-->>APP : 用户上下文
APP->>RT : 分发到 pairs() (带用户ID)
RT->>SVC : list_pairs(user_id)
SVC->>DB : JOIN查询 + WHERE user_id=?
DB-->>SVC : 用户专属结果集
SVC-->>RT : 聚合后的配对视图
RT-->>APP : success(data)
APP-->>API : JSON {code : 0,data,...}
API-->>UI : data
```

**图表来源**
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
- **认证要求**：所有端点都需要有效的用户令牌，未认证请求返回401错误
- **数据隔离**：所有查询都基于当前用户ID进行过滤，确保数据访问安全
- 时间字段：ISO8601字符串（UTC）

**更新**：新增了用户认证和数据隔离要求，所有API调用都必须携带有效的用户令牌。

章节来源
- [server/lib/response.py:11-23](file://server/lib/response.py#L11-L23)
- [server/config.py:30-31](file://server/config.py#L30-L31)

---

### 1) 获取配对列表（含统计）
- 方法：GET
- URL：/api/pairs
- **认证要求**：需要有效的用户令牌
- 功能：按公鸟×母鸟分组，返回每对的事件数量与历史出壳总数，以及最近事件的简要信息，**仅返回当前用户拥有的数据**
- 请求参数：无
- 响应data结构（数组项）：
  - pairKey: string（父鸟ID__母鸟ID）
  - fatherBird: object（id, name, sex, avatarPhotoId）
  - motherBird: object（同上）
  - eventCount: number
  - totalHatch: number
  - events: array（包含该对的部分事件摘要）
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权访问数据

**更新**：新增用户认证和数据隔离，确保用户只能访问自己的繁殖配对数据。

章节来源
- [server/routes/breeding.py:12-14](file://server/routes/breeding.py#L12-L14)
- [server/services/breeding_service.py:14-46](file://server/services/breeding_service.py#L14-L46)
- [server/db/schema.sql:69-96](file://server/db/schema.sql#L69-96)

---

### 2) 查询繁殖事件
- 方法：GET
- URL：/api/breeding-events
- **认证要求**：需要有效的用户令牌
- 查询参数：
  - birdId: string（可选）——按单只鸟筛选（作为父或母）
  - pairId: string（可选）——格式为"父鸟ID__母鸟ID"，按配对筛选
- 响应data：事件列表，每项包含父/母鸟对象、开始日期、状态、备注、创建/更新时间等，**仅返回当前用户拥有的事件**
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权访问指定事件

**更新**：新增用户认证和数据隔离，所有查询都基于当前用户ID进行过滤。

章节来源
- [server/routes/breeding.py:17-21](file://server/routes/breeding.py#L17-L21)
- [server/services/breeding_service.py:49-58](file://server/services/breeding_service.py#L49-58)

---

### 3) 创建繁殖事件
- 方法：POST
- URL：/api/breeding-events
- **认证要求**：需要有效的用户令牌
- 请求体：
  - fatherBirdId: string（必填）
  - motherBirdId: string（必填）
  - startDate: string（必填，YYYY-MM-DD）
  - status: string（可选，默认 active；允许值：active/completed/failed）
  - notes: string（可选）
- 业务规则：
  - 父鸟必须存在且性别为male
  - 母鸟必须存在且性别为female
  - **父鸟和母鸟必须属于当前用户**
  - 不存在则返回400错误
- 响应data：新创建的繁殖事件详情（含父/母鸟对象）
- 错误：
  - 400：缺少必填字段或性别校验失败
  - 403：父/母鸟不属于当前用户
  - 404：父/母鸟不存在

**更新**：新增用户所有权验证，确保用户只能为自己的鸟类创建繁殖事件。

章节来源
- [server/routes/breeding.py:24-30](file://server/routes/breeding.py#L24-30)
- [server/services/breeding_service.py:72-93](file://server/services/breeding_service.py#L72-93)
- [server/db/schema.sql:70-79](file://server/db/schema.sql#L70-79)

---

### 4) 获取单个繁殖事件（含阶段）
- 方法：GET
- URL：/api/breeding-events/{event_id}
- **认证要求**：需要有效的用户令牌
- 路径参数：event_id: string
- 响应data：事件详情 + stages数组（按日期升序），**仅当用户拥有该事件时返回**
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权访问该事件
  - 404：事件不存在

**更新**：新增用户所有权验证，确保用户只能访问自己拥有的繁殖事件。

章节来源
- [server/routes/breeding.py:33-38](file://server/routes/breeding.py#L33-L38)
- [server/services/breeding_service.py:61-69](file://server/services/breeding_service.py#L61-69)

---

### 5) 更新繁殖事件
- 方法：PUT
- URL：/api/breeding-events/{event_id}
- **认证要求**：需要有效的用户令牌
- 路径参数：event_id: string
- 请求体（可部分更新）：
  - startDate: string（可选）
  - status: string（可选，默认 active）
  - notes: string（可选）
- 响应data：更新后的事件详情
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权更新该事件
  - 400：事件不存在

**更新**：新增用户所有权验证，确保用户只能更新自己拥有的繁殖事件。

章节来源
- [server/routes/breeding.py:41-47](file://server/routes/breeding.py#L41-47)
- [server/services/breeding_service.py:96-106](file://server/services/breeding_service.py#L96-106)

---

### 6) 删除繁殖事件（级联）
- 方法：DELETE
- URL：/api/breeding-events/{event_id}
- **认证要求**：需要有效的用户令牌
- 路径参数：event_id: string
- 行为：删除事件及其所有阶段与阶段照片，**仅当用户拥有该事件时执行**
- 响应data：{ deleted: true }
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权删除该事件
  - 404：事件不存在

**更新**：新增用户所有权验证，确保用户只能删除自己拥有的繁殖事件。

章节来源
- [server/routes/breeding.py:50-52](file://server/routes/breeding.py#L50-52)
- [server/services/breeding_service.py:109-116](file://server/services/breeding_service.py#L109-116)
- [server/db/schema.sql:119-123](file://server/db/schema.sql#L119-123)

---

### 7) 添加阶段
- 方法：POST
- URL：/api/breeding-events/{event_id}/stages
- **认证要求**：需要有效的用户令牌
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
  - 401：未提供用户令牌
  - 403：用户无权向该事件添加阶段
  - 400：事件不存在

**更新**：新增用户所有权验证，确保用户只能为自己拥有的事件添加阶段。

章节来源
- [server/routes/breeding.py:55-61](file://server/routes/breeding.py#L55-61)
- [server/services/breeding_service.py:119-138](file://server/services/breeding_service.py#L119-138)
- [server/db/schema.sql:83-96](file://server/db/schema.sql#L83-96)

---

### 8) 更新阶段
- 方法：PUT
- URL：/api/stages/{stage_id}
- **认证要求**：需要有效的用户令牌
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
  - 401：未提供用户令牌
  - 403：用户无权更新该阶段
  - 400：阶段不存在

**更新**：新增用户所有权验证，确保用户只能更新自己拥有的阶段数据。

章节来源
- [server/routes/breeding.py:64-70](file://server/routes/breeding.py#L64-70)
- [server/services/breeding_service.py:141-158](file://server/services/breeding_service.py#L141-158)

---

### 9) 删除阶段
- 方法：DELETE
- URL：/api/stages/{stage_id}
- **认证要求**：需要有效的用户令牌
- 路径参数：stage_id: string
- 行为：删除阶段及阶段照片关联，**仅当用户拥有该阶段时执行**
- 响应data：{ deleted: true }
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权删除该阶段
  - 404：阶段不存在

**更新**：新增用户所有权验证，确保用户只能删除自己拥有的阶段数据。

章节来源
- [server/routes/breeding.py:73-75](file://server/routes/breeding.py#L73-75)
- [server/services/breeding_service.py:161-165](file://server/services/breeding_service.py#L161-165)

---

### 10) 批量创建幼鸟（破壳建档）
- 方法：POST
- URL：/api/breeding-events/{event_id}/chicks
- **认证要求**：需要有效的用户令牌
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
  - **事件必须属于当前用户**
  - 仅保存name非空的条目
  - 自动设置父/母类型为bird并关联对应亲鸟ID
  - 自动将新建的幼鸟ID追加到该事件中"破壳"阶段的chickIds中（若存在多个"破壳"阶段，全部追加）
- 响应data：已创建的幼鸟简表（包含id、name、sex、fatherBirdId、motherBirdId、breedingEventId）
- 错误：
  - 401：未提供用户令牌
  - 403：用户无权向该事件添加幼鸟
  - 400：事件不存在

**更新**：新增用户所有权验证，确保用户只能为自己拥有的事件创建幼鸟记录。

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
text user_id FK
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
text user_id FK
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
USER {
text id PK
text username
text password_hash
text email
text created_at
}
USER ||--o{ BIRD : "拥有"
USER ||--o{ BREEDING_EVENT : "拥有"
BREEDING_EVENT ||--o{ BREEDING_STAGE : "包含"
BREEDING_STAGE ||--o{ STAGE_PHOTO : "关联"
BIRD ||--o{ BREEDING_EVENT : "作为父/母"
```

**图表来源**
- [server/db/schema.sql:69-123](file://server/db/schema.sql#L69-123)

### 状态与枚举
- 繁殖事件状态：active、completed、failed
- 鸟类性别：male、female、unknown
- 鸟类状态：keeping、transferred、deceased
- 出生日精度：unknown、year_only、year_month、full

**更新**：新增了user_id字段用于数据隔离，所有实体表都包含用户标识符。

章节来源
- [server/db/schema.sql:21-49](file://server/db/schema.sql#L21-49)
- [server/db/schema.sql:70-79](file://server/db/schema.sql#L70-79)

## 性能与一致性
- 数据库：SQLite WAL模式，提高并发读性能
- 事务：每个服务方法在db_connection上下文中执行，异常回滚
- 索引：针对父/母鸟ID、事件ID、阶段ID建立索引，**新增user_id索引优化用户数据查询**
- 前端超时：默认15秒超时，离线检测并给出友好提示
- **JOIN优化**：使用高效的JOIN操作减少数据库查询次数，提升数据隔离查询性能

**更新**：新增了用户ID相关的数据库索引和JOIN查询优化，提升了数据隔离查询的性能。

章节来源
- [server/services/_db.py:16-34](file://server/services/_db.py#L16-34)
- [server/db/schema.sql:80-96](file://server/db/schema.sql#L80-96)
- [client/js/api.js:21-23](file://client/js/api.js#L21-23)
- [client/js/api.js:50-58](file://client/js/api.js#L50-58)

## 故障排查
- 常见错误码
  - 400：参数缺失或校验失败（如父/母鸟不存在、性别不符）
  - 401：**未提供用户令牌或令牌无效**
  - 403：**用户无权访问资源**
  - 404：资源不存在（事件/阶段）
  - 405：请求方法不被允许
  - 500：服务器内部错误
- 前端错误处理
  - 统一捕获并显示message
  - 离线场景标记offline=true，引导重试
  - **认证错误时引导用户重新登录**
- 定位建议
  - 检查请求体字段是否齐全、类型是否正确
  - 确认父/母鸟是否存在且性别正确
  - **确认用户令牌是否有效且包含正确的用户ID**
  - 查看阶段标签是否为有效的breeding_stage类别

**更新**：新增了认证相关的错误处理和故障排查指导。

章节来源
- [server/lib/response.py:15-31](file://server/lib/response.py#L15-31)
- [server/app.py:80-95](file://server/app.py#L80-95)
- [client/js/api.js:44-58](file://client/js/api.js#L44-58)
- [client/js/pages/breeding.js:41-61](file://client/js/pages/breeding.js#L41-61)
- [client/js/pages/breeding-detail.js:15-21](file://client/js/pages/breeding-detail.js#L15-21)

## 结论
本模块以清晰的REST风格暴露繁殖管理核心能力，配合统一响应与事务保障，满足从配对管理、阶段跟踪到后代建档的完整流程。**新增的用户所有权验证和JOIN操作确保了数据安全性和访问控制**。建议在后续版本中补充：
- 更丰富的权限控制（如角色管理）
- 审计日志记录用户操作
- 批量操作的权限验证
- 缓存策略优化用户数据查询

**版本更新成果**：通过用户所有权验证和JOIN操作实现了完善的数据隔离机制，显著提升了系统的安全性和多用户环境下的数据保护能力。

## 附录：调用示例与集成指南

### 基本调用示例（基于前端API客户端）
- 获取配对列表
  - 前端：window.API.get('/pairs', { headers: { 'Authorization': 'Bearer token' } })
  - 返回：data为配对数组
- 创建繁殖事件
  - 前端：window.API.post('/breeding-events', { fatherBirdId, motherBirdId, startDate, notes }, { headers: { 'Authorization': 'Bearer token' } })
  - 返回：data为新事件详情
- 添加阶段
  - 前端：window.API.post(`/breeding-events/${eventId}/stages`, { tagId, date, content, eggCount/hatchCount, photoIds }, { headers: { 'Authorization': 'Bearer token' } })
  - 返回：data为新阶段对象
- 更新阶段
  - 前端：window.API.put(`/stages/${stageId}`, { tagId, date, content, eggCount/hatchCount, chickIds, photoIds }, { headers: { 'Authorization': 'Bearer token' } })
  - 返回：data为更新后的阶段对象
- 批量建档幼鸟
  - 前端：window.API.post(`/breeding-events/${eventId}/chicks`, { chicks: [{ name, sex }] }, { headers: { 'Authorization': 'Bearer token' } })
  - 返回：data为已创建幼鸟简表

**更新**：所有API调用现在都需要携带用户认证令牌。

章节来源
- [client/js/pages/breeding.js:20](file://client/js/pages/breeding.js#L20)
- [client/js/pages/breeding-detail.js:137-146](file://client/js/pages/breeding-detail.js#L137-L146)
- [client/js/pages/breeding-detail.js:184-195](file://client/js/pages/breeding-detail.js#L184-L195)
- [client/js/pages/breeding-detail.js:220-228](file://client/js/pages/breeding-detail.js#L220-L228)
- [client/js/api.js:61-69](file://client/js/api.js#L61-L69)

### 业务规则与状态转换
- 创建事件
  - 父鸟性别必须为male，母鸟性别必须为female
  - **父鸟和母鸟必须属于当前用户**
  - 默认status=active
- 阶段
  - "下蛋"阶段常填写eggCount
  - "破壳"阶段常填写hatchCount
  - 阶段可关联多张照片
  - **用户只能操作自己拥有的阶段数据**
- 幼鸟建档
  - 自动关联父/母鸟与事件
  - 自动追加至"破壳"阶段的chickIds
  - **事件必须属于当前用户**
- 删除事件
  - 级联删除其阶段与阶段照片
  - **仅用户本人可以删除**

**更新**：新增了用户所有权相关的业务规则。

章节来源
- [server/services/breeding_service.py:72-93](file://server/services/breeding_service.py#L72-93)
- [server/services/breeding_service.py:119-138](file://server/services/breeding_service.py#L119-138)
- [server/services/breeding_service.py:141-158](file://server/services/breeding_service.py#L141-158)
- [server/services/breeding_service.py:168-206](file://server/services/breeding_service.py#L168-206)
- [server/services/breeding_service.py:109-116](file://server/services/breeding_service.py#L109-116)

### 流程图：用户数据隔离机制
```mermaid
flowchart TD
Start(["API请求进入"]) --> Auth["用户认证验证"]
Auth --> |无效| Unauthorized["返回401错误"]
Auth --> |有效| GetUserId["提取用户ID"]
GetUserId --> CheckAccess["检查用户权限"]
CheckAccess --> |无权| Forbidden["返回403错误"]
CheckAccess --> |有权| JoinQuery["执行JOIN查询<br/>WHERE user_id = ?"]
JoinQuery --> ReturnData["返回用户专属数据"]
Unauthorized --> End(["结束"])
Forbidden --> End
ReturnData --> End
```

**图表来源**
- [server/routes/breeding.py:12-14](file://server/routes/breeding.py#L12-L14)
- [server/services/breeding_service.py:14-46](file://server/services/breeding_service.py#L14-L46)

### 用户所有权验证详解
**验证机制**：
- 所有API端点在路由层进行用户令牌验证
- 服务层使用JOIN操作确保数据访问权限
- 数据库查询自动附加user_id过滤条件
- 权限检查基于用户ID与数据归属关系

**安全特性**：
- 防止跨用户数据访问
- 确保每个用户的数据独立性
- 支持细粒度的资源级别权限控制
- 提供完整的审计追踪能力

**影响范围**：所有繁殖管理API端点都实施了用户所有权验证，确保多用户环境下的数据安全。

章节来源
- [server/routes/breeding.py:1-86](file://server/routes/breeding.py#L1-L86)
- [server/services/breeding_service.py:1-254](file://server/services/breeding_service.py#L1-L254)