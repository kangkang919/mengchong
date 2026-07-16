# 鸟只管理API

<cite>
**本文引用的文件**   
- [server/routes/birds.py](file://server/routes/birds.py)
- [server/services/bird_service.py](file://server/services/bird_service.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [client/js/api.js](file://client/js/api.js)
- [client/js/pages/bird-detail.js](file://client/js/pages/bird-detail.js)
- [client/js/pages/bird-form.js](file://client/js/pages/bird-form.js)
- [client/js/components/card.js](file://client/js/components/card.js)
</cite>

## 更新摘要
**变更内容**   
- 新增了@auth_required装饰器的使用示例和认证机制说明
- 添加了用户数据过滤的实现方式和权限控制逻辑
- 更新了API端点的认证要求和用户上下文处理
- 补充了前端集成时的认证头设置示例

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口说明](#详细接口说明)
6. [依赖关系分析](#依赖关系分析)
7. [性能与一致性](#性能与一致性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：前端集成与最佳实践](#附录前端集成与最佳实践)

## 简介
本文件为"鸟只管理模块"的完整 API 文档，覆盖以下能力：
- 获取鸟只列表（支持状态筛选、品种标签筛选、关键词搜索）
- 获取单个鸟只详情
- 创建新鸟只档案
- 更新鸟只信息
- 删除鸟只记录

每个端点均提供 HTTP 方法、URL 模式、请求参数、请求体格式、响应数据结构、错误码定义、使用示例，并包含数据验证规则、业务约束与异常处理说明。文末给出与前端组件的集成方式与最佳实践。

**更新** 版本52修复了后端API数据序列化问题，确保后代数据结构中的头像ID字段使用camelCase命名（avatarPhotoId），避免前端访问undefined属性导致的头像显示错误。同时新增了基于@auth_required装饰器的用户认证和数据过滤机制。

## 项目结构
后端采用 Flask Blueprint 路由 + Service 层 + SQLite 数据库；前端通过统一 API 封装发起请求，页面组件负责渲染与交互。

```mermaid
graph TB
subgraph "前端"
A["bird-detail.js<br/>详情页"]
B["bird-form.js<br/>新增/编辑页"]
C["api.js<br/>统一请求封装"]
D["card.js<br/>卡片组件"]
end
subgraph "后端"
E["routes/birds.py<br/>REST 路由"]
F["services/bird_service.py<br/>业务逻辑"]
G["lib/response.py<br/>统一响应"]
H["db/schema.sql<br/>数据模型"]
I["auth.py<br/>认证装饰器"]
J["middleware.py<br/>中间件"]
end
A --> C
B --> C
D --> C
C --> E
E --> F
F --> H
E --> G
E --> I
E --> J
```

图表来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/pages/bird-detail.js:1-393](file://client/js/pages/bird-detail.js#L1-L393)
- [client/js/pages/bird-form.js:1-444](file://client/js/pages/bird-form.js#L1-L444)
- [client/js/components/card.js:1-137](file://client/js/components/card.js#L1-L137)

章节来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/pages/bird-detail.js:1-393](file://client/js/pages/bird-detail.js#L1-L393)
- [client/js/pages/bird-form.js:1-444](file://client/js/pages/bird-form.js#L1-L444)
- [client/js/components/card.js:1-137](file://client/js/components/card.js#L1-L137)

## 核心组件
- 路由层：定义 RESTful 端点，解析查询参数与请求体，调用服务层，返回统一响应。**已集成@auth_required装饰器进行用户认证**。
- 服务层：实现 CRUD、循环引用校验、脚环号唯一性、照片关联、后代/阶段聚合等复杂业务。**已实现用户数据过滤，确保用户只能访问自己的鸟只数据**。
- 响应层：统一 JSON 结构 {code, data, message}，并提供 not_found/error_response 等便捷函数。
- 数据模型：SQLite 表 bird、tag、photo、breeding_event、breeding_stage、bird_photo 等。
- 前端封装：统一 baseURL、超时、错误解析、表单上传支持。**已添加认证头自动注入功能**。
- 卡片组件：统一的鸟只卡片渲染逻辑，依赖正确的字段命名进行头像显示。

章节来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- [client/js/api.js:1-73](file://client/js/api.js#L1-L73)
- [client/js/components/card.js:1-137](file://client/js/components/card.js#L1-L137)

## 架构总览
```mermaid
sequenceDiagram
participant FE as "前端页面"
participant API as "api.js 封装"
participant AUTH as "认证中间件"
participant RT as "birds.py 路由"
participant SV as "bird_service.py 服务"
participant DB as "SQLite 数据库"
FE->>API : GET /api/birds?status&breedTagId&search
API->>AUTH : 检查认证令牌
AUTH-->>API : 验证通过，注入用户上下文
API->>RT : GET /birds?...
RT->>SV : list_birds(status,breed_tag_id,search,user_id)
SV->>DB : SELECT ... JOIN tag WHERE user_id=?
DB-->>SV : 结果集仅当前用户数据
SV-->>RT : 鸟只视图数组camelCase字段
RT-->>API : success(data)
API-->>FE : data
FE->>API : POST /api/birds (JSON)
API->>AUTH : 检查认证令牌
AUTH-->>API : 验证通过，注入用户上下文
API->>RT : POST /birds
RT->>SV : create_bird(payload,user_id)
SV->>DB : INSERT bird(user_id=?) + 关联照片
DB-->>SV : 新记录
SV-->>RT : 鸟只详情camelCase字段
RT-->>API : success(data)
API-->>FE : data
```

图表来源
- [server/routes/birds.py:12-38](file://server/routes/birds.py#L12-L38)
- [server/services/bird_service.py:36-112](file://server/services/bird_service.py#L36-L112)
- [client/js/api.js:25-58](file://client/js/api.js#L25-L58)

## 详细接口说明

### 通用约定
- 基础路径：/api
- **认证要求**：所有API端点都需要有效的认证令牌，通过Authorization头传递
- 统一响应体：{ code: 0|非0, data: any|null, message: string }
  - code=0 表示成功
  - code≠0 表示业务或参数错误
- 错误 HTTP 状态码：
  - 400：参数错误或业务校验失败
  - 401：未认证或认证失败
  - 403：权限不足
  - 404：资源不存在
  - 500：服务器内部错误
- 分页：当前未实现分页，返回列表为全量结果。
- **字段命名规范**：所有对外API响应使用camelCase命名，数据库字段使用snake_case，服务层自动转换。

**更新** 所有API端点现在都受@auth_required装饰器保护，需要有效的认证令牌才能访问。

章节来源
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/services/bird_service.py:212-238](file://server/services/bird_service.py#L212-L238)

---

### 1) 获取鸟只列表
- 方法：GET
- URL：/api/birds
- 认证要求：需要有效的认证令牌
- 查询参数：
  - status：可选，枚举 keeping/transferred/deceased/all。all 时不生效（等价于不传）。
  - breedTagId：可选，字符串，按品种标签 ID 过滤。
  - search：可选，字符串，模糊匹配昵称或脚环号。
- 请求头：
  - Authorization: Bearer <token>
- 请求体：无
- 成功响应 data：数组，元素为鸟只视图对象（见字段说明）
- 错误码：
  - 400：参数非法（如 status 不在允许值）
  - 401：未认证或认证失败
  - 500：服务器异常
- 使用示例
  - 请求
    - GET /api/birds?status=keeping&breedTagId=t123&search=小蓝
    - Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
  - 响应
    - { "code": 0, "data": [ {...}, {...} ], "message": "ok" }

**更新** 列表查询现在会自动过滤当前用户的鸟只数据，用户只能看到自己创建的鸟只记录。

字段说明（列表项）
- id：字符串，主键
- name：字符串，昵称
- sex：枚举 male/female/unknown
- breedTagId：字符串，品种标签ID
- breedTag：对象或空，包含 name
- genotypeTagId：字符串或数组（兼容），基因型标签ID集合
- ringId：字符串，脚环号
- birthDateMode：枚举 unknown/year_only/year_month/full
- birthYear/birthMonth/birthDay：整数或空
- avatarPhotoId：字符串，头像照片ID
- source/notes：字符串
- status：枚举 keeping/transferred/deceased
- transferType/transferNote：当 status=transferred 时有效
- deathDate/deathCause/deathNote：当 status=deceased 时有效
- fatherType/fatherBirdId/fatherText：父方类型与引用
- motherType/motherBirdId/motherText：母方类型与引用
- createdAt/updatedAt：ISO 时间字符串

章节来源
- [server/routes/birds.py:12-18](file://server/routes/birds.py#L12-L18)
- [server/services/bird_service.py:36-64](file://server/services/bird_service.py#L36-L64)
- [server/db/schema.sql:21-53](file://server/db/schema.sql#L21-L53)

---

### 2) 获取单个鸟只详情
- 方法：GET
- URL：/api/birds/{bird_id}
- 认证要求：需要有效的认证令牌
- 路径参数：
  - bird_id：字符串，鸟只ID
- 请求头：
  - Authorization: Bearer <token>
- 请求体：无
- 成功响应 data：鸟只详情对象（在列表字段基础上扩展）
  - fatherBird：对象或空，仅当 fatherType=bird 且存在引用时返回
  - motherBird：对象或空，仅当 motherType=bird 且存在引用时返回
  - photos：数组，每项含 photoId、role、parentRole
  - galleryPhotoIds：数组，画廊照片ID列表
  - parentPhotos：对象，father/mother 分别对应照片ID数组
  - offspring：**已修复** 数组，后代基本信息，每个后代对象包含 camelCase 命名的 avatarPhotoId 字段
  - stages：数组，作为亲鸟参与的繁殖阶段时间线
- 错误码：
  - 401：未认证或认证失败
  - 403：无权访问该鸟只
  - 404：鸟只不存在
  - 500：服务器异常
- 使用示例
  - 请求
    - GET /api/birds/bird_xxx
    - Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
  - 响应
    - { "code": 0, "data": { /* 详情字段 */ }, "message": "ok" }

**更新** 详情查询会验证当前用户是否有权访问该鸟只，如果鸟不属于当前用户将返回403错误。

**更新** 后代对象现在正确包含 avatarPhotoId 字段（camelCase），前端可以安全访问该属性而不会出现 undefined 错误。

章节来源
- [server/routes/birds.py:21-26](file://server/routes/birds.py#L21-L26)
- [server/services/bird_service.py:67-72](file://server/services/bird_service.py#L67-L72)
- [server/services/bird_service.py:241-286](file://server/services/bird_service.py#L241-L286)

---

### 3) 创建新鸟只档案
- 方法：POST
- URL：/api/birds
- 认证要求：需要有效的认证令牌
- 请求头：
  - Content-Type: application/json
  - Authorization: Bearer <token>
- 请求体字段（均为可选，除 name 必填）：
  - name：字符串，必填，长度≤10
  - sex：枚举 male/female/unknown，默认 unknown
  - breedTagId：字符串，品种标签ID
  - genotypeTagId：字符串或数组（最多6个），前端以 JSON 字符串提交
  - ringId：字符串，长度≤15，全局唯一
  - birthDateMode：枚举 unknown/year_only/year_month/full，默认 unknown
  - birthYear/birthMonth/birthDay：整数或空
  - avatarPhotoId：字符串，头像照片ID（先上传照片后传入）
  - source：字符串，长度≤20
  - notes：字符串，长度≤50
  - status：枚举 keeping/transferred/deceased，默认 keeping
  - transferType：枚举 bird_friend/friend/colleague（status=transferred 时有效）
  - transferNote：字符串，长度≤20（status=transferred 时有效）
  - deathDate：日期字符串 YYYY-MM-DD（status=deceased 时有效）
  - deathCause：枚举 illness/accident/natural（status=deceased 时有效）
  - deathNote：字符串，长度≤50（status=deceased 时有效）
  - fatherType：枚举 bird/text/null
  - fatherBirdId：字符串，当 fatherType=bird 时有效
  - fatherText：字符串，长度≤20，当 fatherType=text 时有效
  - motherType：枚举 bird/text/null
  - motherBirdId：字符串，当 motherType=bird 时有效
  - motherText：字符串，长度≤20，当 motherType=text 时有效
  - galleryPhotoIds：字符串数组，画廊照片ID列表
  - parentPhotos：对象，{ father: [id...], mother: [id...] }
- 成功响应 data：鸟只详情对象（同"获取详情"）
- 错误码：
  - 400：name 为空、脚环号重复、父/母设置形成循环引用、其他业务校验失败
  - 401：未认证或认证失败
  - 500：服务器异常
- 使用示例
  - 请求体
    - {
      "name": "小蓝",
      "sex": "male",
      "breedTagId": "t_breed_01",
      "genotypeTagId": "[\"g1\",\"g2\"]",
      "ringId": "R123456",
      "birthDateMode": "year_month",
      "birthYear": 2023,
      "birthMonth": 5,
      "status": "keeping",
      "galleryPhotoIds": ["p1","p2"],
      "parentPhotos": {"father": [], "mother": []}
    }
  - 响应
    - { "code": 0, "data": { "id": "bird_xxx", "name": "小蓝", ... }, "message": "ok" }

**更新** 新创建的鸟只会自动关联到当前认证用户的ID，确保数据所有权清晰。

章节来源
- [server/routes/birds.py:29-38](file://server/routes/birds.py#L29-L38)
- [server/services/bird_service.py:75-112](file://server/services/bird_service.py#L75-L112)
- [server/db/schema.sql:21-53](file://server/db/schema.sql#L21-L53)

---

### 4) 更新鸟只信息
- 方法：PUT
- URL：/api/birds/{bird_id}
- 认证要求：需要有效的认证令牌
- 路径参数：
  - bird_id：字符串，鸟只ID
- 请求头：
  - Content-Type: application/json
  - Authorization: Bearer <token>
- 请求体字段：与创建相同，但全部可选；未提供的字段保持原值不变
- 成功响应 data：鸟只详情对象（同"获取详情"）
- 错误码：
  - 400：脚环号重复（排除自身）、父/母设置形成循环引用、其他业务校验失败
  - 401：未认证或认证失败
  - 403：无权修改该鸟只
  - 404：鸟只不存在
  - 500：服务器异常
- 使用示例
  - 请求体
    - { "notes": "已绝育", "status": "transferred", "transferType": "friend", "transferNote": "转给好友" }
  - 响应
    - { "code": 0, "data": { "id": "bird_xxx", "status": "transferred", ... }, "message": "ok" }

**更新** 更新操作会验证当前用户是否为鸟只的所有者，如果不是所有者将返回403权限错误。

章节来源
- [server/routes/birds.py:41-48](file://server/routes/birds.py#L41-L48)
- [server/services/bird_service.py:115-157](file://server/services/bird_service.py#L115-L157)

---

### 5) 删除鸟只记录
- 方法：DELETE
- URL：/api/birds/{bird_id}
- 认证要求：需要有效的认证令牌
- 路径参数：
  - bird_id：字符串，鸟只ID
- 请求头：
  - Authorization: Bearer <token>
- 请求体：无
- 成功响应 data：
  - deleted：布尔
  - removedOssKeys：数组，被清理的OSS对象键
  - offspringCount：整数，后代数量
  - eventCount：整数，关联繁殖事件数量
- 错误码：
  - 401：未认证或认证失败
  - 403：无权删除该鸟只
  - 404：鸟只不存在
  - 500：服务器异常
- 使用示例
  - 请求
    - DELETE /api/birds/bird_xxx
    - Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
  - 响应
    - { "code": 0, "data": { "deleted": true, "removedOssKeys": [...], "offspringCount": 2, "eventCount": 1 }, "message": "ok" }

**更新** 删除操作会严格验证当前用户是否为鸟只的所有者，防止越权删除。

章节来源
- [server/routes/birds.py:51-56](file://server/routes/birds.py#L51-L56)
- [server/services/bird_service.py:160-190](file://server/services/bird_service.py#L160-L190)

---

### 数据验证规则与业务约束
- 必填与长度
  - name：必填，最大长度 10
  - ringId：最大长度 15，全局唯一
  - source：最大长度 20
  - notes：最大长度 50
  - fatherText/motherText：最大长度 20
  - transferNote：最大长度 20
- 枚举校验
  - sex：male/female/unknown
  - birthDateMode：unknown/year_only/year_month/full
  - status：keeping/transferred/deceased
  - transferType：bird_friend/friend/colleague
  - deathCause：illness/accident/natural
  - fatherType/motherType：bird/text/null
- 业务约束
  - 脚环号唯一性：创建与更新均需检查，更新时排除自身
  - 循环引用检测：禁止将自身设为父/母；禁止祖先链成环（E8/E9）
  - 删除级联：
    - 解除后代对已删鸟的父/母引用
    - 删除其参与的所有繁殖事件及阶段
    - 删除关联照片记录并尝试清理 OSS 文件
- 前端输入校验（参考）
  - 出生年份范围、月份/日期范围、离世日期不得晚于今天等
- **认证与权限约束**
  - 所有API端点都需要有效的认证令牌
  - 用户只能访问和操作属于自己的鸟只数据
  - 跨用户的数据访问会被拒绝并返回403错误

**更新** 版本52确保了后代数据序列化的字段命名一致性，避免了前端访问 avatarPhotoId 时的 undefined 错误。同时新增了完整的认证和权限控制机制。

章节来源
- [server/services/bird_service.py:14-33](file://server/services/bird_service.py#L14-L33)
- [server/services/bird_service.py:75-112](file://server/services/bird_service.py#L75-L112)
- [server/services/bird_service.py:115-157](file://server/services/bird_service.py#L115-L157)
- [server/services/bird_service.py:160-190](file://server/services/bird_service.py#L160-L190)
- [client/js/pages/bird-form.js:196-269](file://client/js/pages/bird-form.js#L196-L269)

## 依赖关系分析
```mermaid
classDiagram
class BirdsRoute {
+list_birds()
+get_bird(bird_id)
+create_bird()
+update_bird(bird_id)
+delete_bird(bird_id)
}
class BirdService {
+list_birds(status,breed_tag_id,search,user_id)
+get_bird(bird_id,user_id)
+create_bird(payload,user_id)
+update_bird(bird_id,payload,user_id)
+delete_bird(bird_id,user_id)
-_check_cyclic(...)
-_link_photos(...)
-_relink_photos(...)
-_bird_view(...)
-_bird_detail(...)
-_verify_ownership(user_id,bird_id)
}
class ResponseLib {
+success(data,message)
+error_response(code,message,http_status)
+not_found(message)
}
class AuthDecorator {
+__call__(func)
-_validate_token(request)
-_inject_user_context(request)
}
class Schema {
<<table>> bird
<<table>> tag
<<table>> photo
<<table>> breeding_event
<<table>> breeding_stage
<<table>> bird_photo
}
BirdsRoute --> BirdService : "调用"
BirdsRoute --> ResponseLib : "返回"
BirdsRoute --> AuthDecorator : "装饰"
BirdService --> Schema : "读写"
AuthDecorator --> ResponseLib : "错误响应"
```

图表来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)

章节来源
- [server/routes/birds.py:1-57](file://server/routes/birds.py#L1-L57)
- [server/services/bird_service.py:1-287](file://server/services/bird_service.py#L1-L287)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)

## 性能与一致性
- 列表查询优化：通过 LEFT JOIN 一次性加载品种名称，避免 N+1 查询。
- 详情查询优化：批量加载繁殖阶段，减少多次往返。
- 索引建议：bird.status、bird.breed_tag_id、bird.father_bird_id、bird.mother_bird_id、bird.user_id 已有索引。
- 删除操作涉及多表清理与 OSS 文件删除，注意事务边界与异常容错（已做 try/except 忽略单文件删除异常）。
- **字段命名一致性**：所有对外API响应使用camelCase命名，数据库字段使用snake_case，服务层自动转换，确保前后端数据契约稳定。
- **认证性能**：认证令牌验证在中间件层完成，避免在每个路由中重复验证逻辑。

章节来源
- [server/services/bird_service.py:36-64](file://server/services/bird_service.py#L36-L64)
- [server/services/bird_service.py:266-286](file://server/services/bird_service.py#L266-L286)
- [server/db/schema.sql:50-53](file://server/db/schema.sql#L50-L53)

## 故障排查指南
- 常见错误码
  - 400：参数缺失或非法（如 name 为空、脚环号重复、父/母循环引用）
  - 401：未认证或认证失败（检查Authorization头是否正确设置）
  - 403：权限不足（尝试访问其他用户的鸟只数据）
  - 404：资源不存在（查询或更新/删除时）
  - 500：服务端异常（需查看日志）
- 前端错误处理
  - api.js 会将后端 code≠0 转换为 Error，携带 code 与 message
  - 网络异常会标记 offline=true，便于展示离线提示
  - 认证失败时会重定向到登录页面
- 定位步骤
  - 确认请求路径与方法是否正确
  - 检查查询参数是否满足枚举与格式要求
  - 验证Authorization头是否包含有效的Bearer令牌
  - 查看响应中的 message 与 code
  - 若为删除失败，检查是否存在强外键或 OSS 权限问题
- **头像显示问题排查**
  - 确认后端返回的后代对象包含 avatarPhotoId 字段（camelCase）
  - 检查前端组件是否正确访问 avatarPhotoId 而非 avatar_photo_id
  - 验证图片URL构建逻辑是否正确处理空值情况
- **认证问题排查**
  - 确认前端是否正确设置了Authorization头
  - 检查令牌是否过期或无效
  - 验证用户会话状态是否正常

**更新** 版本52修复了后代数据序列化问题，如果仍遇到头像显示问题，请检查前端组件的字段访问逻辑。同时新增了认证相关的错误处理和调试支持。

章节来源
- [server/lib/response.py:15-23](file://server/lib/response.py#L15-L23)
- [client/js/api.js:44-58](file://client/js/api.js#L44-L58)
- [server/services/bird_service.py:264-265](file://server/services/bird_service.py#L264-L265)

## 结论
本模块提供了完整的鸟只档案 CRUD 能力，具备严格的业务校验（脚环号唯一、循环引用检测）、完善的级联清理（后代引用、繁殖事件、照片与 OSS 文件），以及前后端一致的响应规范与错误处理机制。**版本52特别修复了后代数据序列化问题，确保头像ID字段命名与前端期望一致，避免了undefined属性访问错误。同时新增了基于@auth_required装饰器的完整认证和权限控制机制，确保用户数据的安全性和隔离性**。建议在后续版本中增加分页、更细粒度的权限控制与审计日志。

## 附录：前端集成与最佳实践
- 列表页
  - 使用 GET /api/birds 配合 status、breedTagId、search 进行筛选与搜索
  - 根据返回的 breedTag.name 显示品种标签
  - **认证集成**：在请求头中自动添加Authorization: Bearer <token>
- 详情页
  - 使用 GET /api/birds/{id} 获取详情，渲染亲鸟、照片画廊、繁殖阶段与后代
  - **后代头像显示**：确保后代对象包含 avatarPhotoId 字段，使用 Card.birdCard 组件渲染
  - 点击删除按钮调用 DELETE /api/birds/{id}，成功后跳转首页
  - **权限处理**：捕获403错误并提示用户无权限访问
- 新增/编辑页
  - 新增：POST /api/birds，提交表单组装的 payload
  - 编辑：PUT /api/birds/{id}，仅提交变更字段
  - 头像与照片：先上传至 /api/photos/upload，再传入 avatarPhotoId/galleryPhotoIds/parentPhotos
  - **认证集成**：确保所有写操作都包含有效的认证令牌
- 表单校验
  - 前端先行校验（长度、枚举、日期范围），提升用户体验
  - 后端仍须执行最终校验，防止绕过
- 错误处理
  - 捕获 api.js 抛出的 Error，读取 e.message 与 e.code 进行提示
  - 针对 offline 场景展示离线提示与重试入口
  - **认证错误处理**：401错误时重定向到登录页面，403错误时显示权限不足提示
- **字段命名最佳实践**
  - 始终使用 camelCase 字段名访问后端数据（如 avatarPhotoId 而非 avatar_photo_id）
  - 对于可能为空的字段，使用前进行空值检查
  - 利用 TypeScript 或 JSDoc 定义接口类型，提高开发体验
- **认证最佳实践**
  - 在应用启动时检查本地存储的令牌有效性
  - 令牌过期时自动刷新或重定向到登录页面
  - 敏感操作前再次验证用户身份
  - 避免在前端日志中记录敏感认证信息

**更新** 版本52修复了后代数据序列化问题，前端现在可以安全地访问后代对象的 avatarPhotoId 字段进行头像显示。同时新增了完整的认证集成指南和最佳实践。

章节来源
- [client/js/pages/bird-detail.js:22-36](file://client/js/pages/bird-detail.js#L22-L36)
- [client/js/pages/bird-detail.js:117-122](file://client/js/pages/bird-detail.js#L117-122)
- [client/js/pages/bird-detail.js:271-274](file://client/js/pages/bird-detail.js#L271-L274)
- [client/js/pages/bird-form.js:196-269](file://client/js/pages/bird-form.js#L196-L269)
- [client/js/api.js:25-58](file://client/js/api.js#L25-L58)
- [client/js/components/card.js:9-16](file://client/js/components/card.js#L9-L16)
- [server/services/bird_service.py:264-265](file://server/services/bird_service.py#L264-L265)