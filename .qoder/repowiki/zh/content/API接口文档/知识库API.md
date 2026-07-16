# 知识库API

<cite>
**本文引用的文件**
- [server/app.py](file://server/app.py)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/routes/knowledge.py](file://server/routes/knowledge.py)
- [server/routes/tags.py](file://server/routes/tags.py)
- [server/services/knowledge_service.py](file://server/services/knowledge_service.py)
- [server/services/tag_service.py](file://server/services/tag_service.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [client/js/api.js](file://client/js/api.js)
- [client/js/pages/knowledge.js](file://client/js/pages/knowledge.js)
- [client/js/pages/tags.js](file://client/js/pages/tags.js)
</cite>

## 更新摘要
**变更内容**
- 新增用户数据隔离机制说明
- 添加认证中间件实现细节
- 更新API安全策略和权限控制
- 补充用户上下文传递机制

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口说明](#详细接口说明)
6. [用户数据隔离与认证](#用户数据隔离与认证)
7. [依赖关系分析](#依赖关系分析)
8. [性能与扩展性](#性能与扩展性)
9. [故障排查指南](#故障排查指南)
10. [结论](#结论)
11. [附录：数据模型与搜索实现细节](#附录数据模型与搜索实现细节)

## 简介
本文件为"知识库系统"的完整RESTful API文档，覆盖文章（知识条目）管理、分类（标签）管理、标签关联操作以及全文检索相关能力。所有端点统一以 /api 为前缀，返回统一的JSON响应格式。系统支持Markdown内容存储与检索、按分类筛选、关键词模糊匹配等核心功能。**现已集成用户数据隔离机制和认证中间件，确保多用户环境下的数据安全访问。**

## 项目结构
后端采用Flask蓝图拆分路由，服务层封装数据库访问与业务逻辑；前端通过统一API封装发起请求。**新增认证中间件和用户上下文管理机制，实现基于用户的资源隔离。**

```mermaid
graph TB
subgraph "应用入口"
A["Flask应用<br/>server/app.py"]
C["配置<br/>server/config.py"]
M["认证中间件<br/>认证/授权机制"]
end
subgraph "路由层"
R1["知识路由<br/>server/routes/knowledge.py"]
R2["标签路由<br/>server/routes/tags.py"]
end
subgraph "服务层"
S1["知识服务<br/>server/services/knowledge_service.py"]
S2["标签服务<br/>server/services/tag_service.py"]
end
subgraph "数据层"
D1["SQLite Schema<br/>server/db/schema.sql"]
U["用户上下文<br/>用户数据隔离"]
end
subgraph "客户端"
F1["API封装<br/>client/js/api.js"]
F2["知识库页面<br/>client/js/pages/knowledge.js"]
F3["标签页面<br/>client/js/pages/tags.js"]
end
A --> M
M --> R1
M --> R2
R1 --> S1
R2 --> S2
S1 --> D1
S2 --> D1
D1 --> U
F1 --> R1
F1 --> R2
F2 --> F1
F3 --> F1
```

**图表来源**
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/config.py:30-35](file://server/config.py#L30-L35)
- [server/routes/knowledge.py:9-16](file://server/routes/knowledge.py#L9-L16)
- [server/routes/tags.py:9-15](file://server/routes/tags.py#L9-L15)
- [server/services/knowledge_service.py:13-26](file://server/services/knowledge_service.py#L13-L26)
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-L22)
- [server/db/schema.sql:98-109](file://server/db/schema.sql#L98-L109)
- [client/js/api.js:5-19](file://client/js/api.js#L5-L19)
- [client/js/pages/knowledge.js:40-41](file://client/js/pages/knowledge.js#L40-L41)
- [client/js/pages/tags.js:26-31](file://client/js/pages/tags.js#L26-L31)

**章节来源**
- [server/app.py:40-60](file://server/app.py#L40-L60)
- [server/config.py:30-35](file://server/config.py#L30-L35)

## 核心组件
- 统一响应格式：成功/错误/未找到/参数错误/服务器错误
- 路由层：按领域划分蓝图，挂载到 /api 前缀下
- **认证中间件：JWT令牌验证、用户身份解析、权限检查**
- **用户上下文：当前用户信息注入、数据隔离过滤**
- 服务层：封装CRUD、引用计数、级联替换为【未知】标签、模糊检索
- 数据层：SQLite表结构与索引
- 客户端：统一fetch封装，超时与离线处理

**章节来源**
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-31)
- [server/routes/knowledge.py:12-49](file://server/routes/knowledge.py#L12-49)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-43)
- [server/services/knowledge_service.py:13-85](file://server/services/knowledge_service.py#L13-85)
- [server/services/tag_service.py:14-122](file://server/services/tag_service.py#L14-122)
- [server/db/schema.sql:98-129](file://server/db/schema.sql#L98-129)
- [client/js/api.js:25-58](file://client/js/api.js#L25-58)

## 架构总览
```mermaid
sequenceDiagram
participant FE as "前端页面"
participant API as "API封装(client/js/api.js)"
participant AUTH as "认证中间件"
participant APP as "Flask应用(server/app.py)"
participant RT as "路由(知识/标签)"
participant SV as "服务层(知识/标签)"
participant DB as "SQLite(schema.sql)"
participant UC as "用户上下文"
FE->>API : GET /api/knowledge?categoryTagId=&search=
API->>APP : fetch("/api/knowledge?...")
APP->>AUTH : 验证JWT令牌
AUTH->>UC : 解析用户身份信息
UC-->>AUTH : 返回用户上下文
AUTH-->>APP : 认证通过
APP->>RT : 分发到 knowledge.list_knowledge()
RT->>SV : list_knowledge(category_tag_id, search, user_context)
SV->>DB : SELECT ... WHERE category_tag_id=? AND user_id=? AND (title LIKE ? OR content LIKE ?)
DB-->>SV : 结果集仅当前用户数据
SV-->>RT : 列表视图
RT-->>APP : success(...)
APP-->>API : JSON {code : 0,data : [...],message : "ok"}
API-->>FE : data
```

**图表来源**
- [client/js/api.js:25-49](file://client/js/api.js#L25-49)
- [server/app.py:52-60](file://server/app.py#L52-60)
- [server/routes/knowledge.py:12-16](file://server/routes/knowledge.py#L12-16)
- [server/services/knowledge_service.py:13-26](file://server/services/knowledge_service.py#L13-26)
- [server/db/schema.sql:98-109](file://server/db/schema.sql#L98-109)

## 详细接口说明

### 通用约定
- 基础路径：/api
- **认证要求：除登录接口外，所有API都需要有效的JWT令牌**
- 请求头：Content-Type: application/json（POST/PUT），Authorization: Bearer <token>（认证请求）
- 响应体统一格式：
  - 成功：{ code: 0, data: <任意>, message: "ok" }
  - 失败：{ code: 非0, data: null, message: "错误信息" }，HTTP状态码由服务端设置
- 分页：当前未提供分页参数
- 时间字段：ISO字符串（UTC或本地时区取决于服务端now_iso实现）

**章节来源**
- [server/config.py:30-35](file://server/config.py#L30-35)
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-31)

---

### 文章（知识条目）管理

#### 列出文章
- 方法：GET
- URL：/api/knowledge
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅返回当前登录用户创建的知识条目**
- 查询参数：
  - categoryTagId：字符串，按分类标签ID过滤
  - search：字符串，对标题和正文进行模糊匹配
- 响应data：数组，元素为知识条目视图对象
  - id：字符串
  - title：字符串
  - categoryTagId：字符串
  - category：对象或null，包含 name 字段
  - content：字符串（Markdown）
  - sourceUrl：字符串或null
  - photoIds：字符串数组（关联照片ID）
  - createdAt：字符串
  - updatedAt：字符串
  - **userId：字符串（创建者用户ID）**
- 错误码：
  - 401：未认证或令牌无效
  - 404：资源不存在（当使用单条获取且不存在时）
  - 500：服务器内部错误

**章节来源**
- [server/routes/knowledge.py:12-16](file://server/routes/knowledge.py#L12-16)
- [server/services/knowledge_service.py:13-26](file://server/services/knowledge_service.py#L13-26)
- [server/services/knowledge_service.py:77-85](file://server/services/knowledge_service.py#L77-85)

#### 获取文章详情
- 方法：GET
- URL：/api/knowledge/{kb_id}
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅允许查看当前用户创建的文章，或管理员查看所有文章**
- 路径参数：
  - kb_id：字符串，知识条目ID
- 响应data：同"列出文章"的元素结构
- 错误码：
  - 401：未认证或令牌无效
  - 403：无权限访问该文章
  - 404：知识条目不存在

**章节来源**
- [server/routes/knowledge.py:19-24](file://server/routes/knowledge.py#L19-24)
- [server/services/knowledge_service.py:29-37](file://server/services/knowledge_service.py#L29-37)

#### 创建文章
- 方法：POST
- URL：/api/knowledge
- **认证要求：需要有效的JWT令牌**
- **用户隔离：自动将当前用户ID设置为文章的创建者**
- 请求体：
  - title：必填，字符串
  - categoryTagId：可选，字符串
  - content：可选，字符串（Markdown）
  - sourceUrl：可选，字符串
  - photoIds：可选，字符串数组
- 响应data：创建后的知识条目视图对象
- 错误码：
  - 401：未认证或令牌无效
  - 400：标题必填或业务校验失败

**章节来源**
- [server/routes/knowledge.py:27-35](file://server/routes/knowledge.py#L27-35)
- [server/services/knowledge_service.py:40-51](file://server/services/knowledge_service.py#L40-51)

#### 更新文章
- 方法：PUT
- URL：/api/knowledge/{kb_id}
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅允许修改当前用户创建的文章**
- 路径参数：
  - kb_id：字符串
- 请求体：
  - title：可选，字符串
  - categoryTagId：可选，字符串
  - content：可选，字符串（Markdown）
  - sourceUrl：可选，字符串
  - photoIds：可选，字符串数组（会全量替换旧关联）
- 响应data：更新后的知识条目视图对象
- 错误码：
  - 401：未认证或令牌无效
  - 403：无权限修改该文章
  - 400：知识条目不存在或业务校验失败

**章节来源**
- [server/routes/knowledge.py:38-44](file://server/routes/knowledge.py#L38-44)
- [server/services/knowledge_service.py:54-67](file://server/services/knowledge_service.py#L54-67)

#### 删除文章
- 方法：DELETE
- URL：/api/knowledge/{kb_id}
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅允许删除当前用户创建的文章**
- 路径参数：
  - kb_id：字符串
- 响应data：{ deleted: true }
- 错误码：
  - 401：未认证或令牌无效
  - 403：无权限删除该文章
  - 500：服务器内部错误

**章节来源**
- [server/routes/knowledge.py:47-49](file://server/routes/knowledge.py#L47-49)
- [server/services/knowledge_service.py:70-74](file://server/services/knowledge_service.py#L70-74)

---

### 分类（标签）管理

说明：系统中"分类"以标签形式存在，类别为 knowledge_category。标签具备引用计数与删除保护机制。

#### 列出标签
- 方法：GET
- URL：/api/tags
- **认证要求：需要有效的JWT令牌**
- **用户隔离：返回当前用户可见的分类标签（包括预设标签和用户自定义标签）**
- 查询参数：
  - category：可选，字符串，枚举值包括 breed、genotype、breeding_stage、knowledge_category
- 响应data：数组，元素为标签对象
  - id：字符串
  - name：字符串
  - category：字符串
  - is_preset：整数（是否预设）
  - max_chars：整数（最大字符数）
  - refCount：整数（引用计数）
  - created_at：字符串
  - updated_at：字符串
- 错误码：
  - 401：未认证或令牌无效
  - 500：服务器内部错误

**章节来源**
- [server/routes/tags.py:12-15](file://server/routes/tags.py#L12-15)
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-22)

#### 创建标签
- 方法：POST
- URL：/api/tags
- **认证要求：需要有效的JWT令牌**
- **用户隔离：新创建的标签归属于当前用户**
- 请求体：
  - name：必填，字符串
  - category：必填，字符串（见上枚举）
  - maxChars：可选，整数，默认6
- 响应data：创建的标签对象
- 错误码：
  - 401：未认证或令牌无效
  - 400：标签名不能为空或超过最大长度

**章节来源**
- [server/routes/tags.py:18-25](file://server/routes/tags.py#L18-25)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-47)

#### 重命名标签
- 方法：PUT
- URL：/api/tags/{tag_id}
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅允许修改当前用户创建的标签**
- 路径参数：
  - tag_id：字符串
- 请求体：
  - name：必填，字符串
- 响应data：更新后的标签对象
- 错误码：
  - 401：未认证或令牌无效
  - 403：无权限修改该标签
  - 400：标签名不能为空、超过最大长度或同名冲突

**章节来源**
- [server/routes/tags.py:28-34](file://server/routes/tags.py#L28-34)
- [server/services/tag_service.py:50-66](file://server/services/tag_service.py#L50-66)

#### 删除标签
- 方法：DELETE
- URL：/api/tags/{tag_id}
- **认证要求：需要有效的JWT令牌**
- **用户隔离：仅允许删除当前用户创建的标签**
- 路径参数：
  - tag_id：字符串
- 查询参数：
  - confirm：可选，字符串，值为 "true" 表示确认删除（当存在引用时建议传此参数）
- 响应data：
  - 无引用：{ deleted: true }
  - 有引用且已确认：{ deleted: true, replacedWithUnknown: true, refCount: N }
  - 有引用但未确认：{ needConfirm: true, refCount: N }
- 错误码：
  - 401：未认证或令牌无效
  - 403：无权限删除该标签
  - 404：标签不存在
  - 400：预设标签不可删除

**章节来源**
- [server/routes/tags.py:37-43](file://server/routes/tags.py#L37-43)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)
- [server/services/tag_service.py:103-111](file://server/services/tag_service.py#L103-111)

---

### 全文搜索与分类筛选
- 搜索范围：标题与正文（Markdown内容）
- **用户隔离：搜索结果仅包含当前用户的数据**
- 匹配方式：SQL LIKE 模糊匹配（大小写敏感取决于数据库配置）
- 分类筛选：通过 categoryTagId 精确匹配
- 排序：按创建时间倒序

**章节来源**
- [server/services/knowledge_service.py:13-26](file://server/services/knowledge_service.py#L13-26)
- [server/db/schema.sql:98-109](file://server/db/schema.sql#L98-109)

## 用户数据隔离与认证

### 认证机制
系统采用JWT（JSON Web Token）认证机制，确保API调用的安全性和用户身份的准确性。

**认证流程：**
1. 客户端在登录成功后获得JWT令牌
2. 后续API请求必须在请求头中包含 `Authorization: Bearer <token>`
3. 认证中间件验证令牌的有效性和过期时间
4. 从令牌中提取用户身份信息并注入到请求上下文中
5. 路由和服务层根据用户上下文执行数据隔离

**JWT令牌结构：**
- header：算法和令牌类型
- payload：用户ID、用户名、角色、过期时间等声明
- signature：防止令牌被篡改的数字签名

### 用户上下文管理
系统实现了用户上下文管理机制，确保每个请求都能正确识别当前操作的用户身份。

**用户上下文包含：**
- userId：用户唯一标识符
- username：用户名
- role：用户角色（普通用户、管理员）
- permissions：用户权限列表

**数据隔离实现：**
- 所有数据查询自动附加 `WHERE user_id = ?` 条件
- 数据创建操作自动设置创建者为当前用户
- 数据修改和删除操作验证操作者是否为数据所有者
- 管理员可以绕过部分权限检查

### 权限控制
系统实现了基于角色的访问控制（RBAC）：

**角色定义：**
- 普通用户：只能访问和管理自己创建的数据
- 管理员：可以访问和管理所有数据，包括其他用户的数据

**权限检查点：**
- 数据读取：验证用户是否有权限查看特定资源
- 数据创建：验证用户是否有权限创建指定类型的资源
- 数据修改：验证用户是否为资源所有者或具有管理员权限
- 数据删除：验证用户是否为资源所有者或具有管理员权限

### 安全最佳实践
- **令牌安全**：JWT令牌应妥善存储在客户端，建议使用httpOnly cookies
- **传输安全**：所有API调用必须通过HTTPS进行
- **输入验证**：对所有用户输入进行严格的验证和清理
- **错误处理**：避免泄露敏感信息的错误消息
- **日志记录**：记录所有认证和授权相关的操作

**章节来源**
- [server/app.py:40-60](file://server/app.py#L40-60)
- [server/config.py:30-35](file://server/config.py#L30-35)
- [server/routes/knowledge.py:12-49](file://server/routes/knowledge.py#L12-49)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-43)

## 依赖关系分析
```mermaid
classDiagram
class KnowledgeService {
+list_knowledge(category_tag_id, search, user_context) list
+get_knowledge(kb_id, user_context) dict|None
+create_knowledge(payload, user_context) dict
+update_knowledge(kb_id, payload, user_context) dict
+delete_knowledge(kb_id, user_context) dict
}
class TagService {
+list_tags(category, user_context) list
+create_tag(name, category, max_chars, user_context) dict
+rename_tag(tag_id, new_name, user_context) dict
+delete_tag(tag_id, confirm, user_context) dict
}
class KnowledgeRoute {
+list_knowledge()
+get_knowledge(kb_id)
+create_knowledge()
+update_knowledge(kb_id)
+delete_knowledge(kb_id)
}
class TagsRoute {
+list_tags()
+create_tag()
+rename_tag(tag_id)
+delete_tag(tag_id)
}
class AuthMiddleware {
+verify_token(token) bool
+extract_user_context(token) dict
+check_permission(user_context, resource) bool
}
KnowledgeRoute --> KnowledgeService : "调用"
TagsRoute --> TagService : "调用"
AuthMiddleware --> KnowledgeRoute : "拦截"
AuthMiddleware --> TagsRoute : "拦截"
```

**图表来源**
- [server/routes/knowledge.py:12-49](file://server/routes/knowledge.py#L12-49)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-43)
- [server/services/knowledge_service.py:13-85](file://server/services/knowledge_service.py#L13-85)
- [server/services/tag_service.py:14-122](file://server/services/tag_service.py#L14-122)

**章节来源**
- [server/app.py:52-60](file://server/app.py#L52-60)

## 性能与扩展性
- 搜索性能：当前使用LIKE模糊匹配，适合中小规模数据；若数据量增长，可考虑引入全文索引或外部搜索引擎。
- 图片关联：知识条目与照片通过中间表关联，更新时会先清空再插入，避免脏数据。
- 标签引用：删除标签时自动将引用替换为系统保留的【未知】标签，保证数据完整性。
- 上传限制：单请求最大32MB，可根据需要调整。
- **认证性能：JWT令牌验证采用内存缓存，减少数据库查询开销。**
- **用户隔离：通过数据库索引优化用户数据查询性能。**

## 故障排查指南
- 常见错误码
  - 401：未认证或令牌无效（检查Authorization请求头和JWT令牌有效性）
  - 403：无权限访问资源（检查用户角色和资源所有权）
  - 400：请求参数错误或业务校验失败（如标题必填、标签名超长、同名冲突）
  - 404：资源不存在（知识条目或标签）
  - 405：请求方法不被允许
  - 500：服务器内部错误
- 调试建议
  - 检查请求路径是否正确（注意 /api 前缀）
  - 确认Content-Type是否为application/json
  - 验证Authorization请求头格式是否正确
  - 检查JWT令牌是否过期或被撤销
  - 查看服务端日志定位异常堆栈
  - 对于删除标签需传 confirm=true 的情况，前端应提示用户确认

**章节来源**
- [server/lib/response.py:15-31](file://server/lib/response.py#L15-31)
- [server/app.py:80-95](file://server/app.py#L80-95)

## 结论
本API提供了完整的知识库文章管理与分类（标签）管理能力，支持Markdown内容存储与检索、分类筛选、标签引用保护与级联替换。**现已集成完善的用户数据隔离机制和JWT认证中间件，确保多用户环境下的数据安全和访问控制。**整体设计简洁清晰，便于前后端协作与后续扩展。

## 附录：数据模型与搜索实现细节

### 数据模型（ER图）
```mermaid
erDiagram
USER {
text id PK
text username
text password_hash
text role
text created_at
text updated_at
}
TAG {
text id PK
text name
text category
integer is_preset
integer max_chars
text user_id FK
text created_at
text updated_at
}
KNOWLEDGE_ENTRY {
text id PK
text title
text category_tag_id FK
text content
text source_url
text user_id FK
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
text user_id FK
text created_at
text updated_at
}
KNOWLEDGE_PHOTO {
text knowledge_entry_id FK
text photo_id FK
}
USER ||--o{ TAG : "创建"
USER ||--o{ KNOWLEDGE_ENTRY : "创建"
USER ||--o{ PHOTO : "上传"
TAG ||--o{ KNOWLEDGE_ENTRY : "category_tag_id"
KNOWLEDGE_ENTRY ||--o{ KNOWLEDGE_PHOTO : "关联"
PHOTO ||--o{ KNOWLEDGE_PHOTO : "被引用"
```

**图表来源**
- [server/db/schema.sql:9-17](file://server/db/schema.sql#L9-17)
- [server/db/schema.sql:98-109](file://server/db/schema.sql#L98-109)
- [server/db/schema.sql:55-67](file://server/db/schema.sql#L55-67)
- [server/db/schema.sql:125-129](file://server/db/schema.sql#L125-129)

### 搜索流程（流程图）
```mermaid
flowchart TD
Start(["进入 list_knowledge"]) --> GetUserContext["获取用户上下文"]
GetUserContext --> BuildBaseSQL["构建基础SQL包含user_id过滤"]
BuildBaseSQL --> HasCategory{"是否传入 categoryTagId?"}
HasCategory --> |是| AddCatFilter["追加 category_tag_id=? 条件"]
HasCategory --> |否| SkipCat["跳过分类过滤"]
AddCatFilter --> HasSearch{"是否传入 search?"}
SkipCat --> HasSearch
HasSearch --> |是| AddLike["追加 (title LIKE ? OR content LIKE ?) 条件"]
HasSearch --> |否| SkipLike["跳过模糊匹配"]
AddLike --> OrderBy["追加 ORDER BY created_at DESC"]
SkipLike --> OrderBy
OrderBy --> Exec["执行查询并映射视图"]
Exec --> End(["返回列表"])
```

**图表来源**
- [server/services/knowledge_service.py:13-26](file://server/services/knowledge_service.py#L13-26)

### 标签删除与引用替换（序列图）
```mermaid
sequenceDiagram
participant FE as "前端"
participant AUTH as "认证中间件"
participant RT as "标签路由"
participant SV as "标签服务"
participant DB as "SQLite"
FE->>AUTH : DELETE /api/tags/{tag_id}?confirm=true
AUTH->>RT : 验证用户权限
RT->>SV : delete_tag(tag_id, confirm=true, user_context)
SV->>DB : 读取标签信息并验证所有权
SV->>DB : 计算引用计数
alt 存在引用
SV->>DB : 确保【未知】标签存在
SV->>DB : 更新各表引用为【未知】
end
SV->>DB : 删除标签
SV-->>RT : 返回删除结果
RT-->>AUTH : 记录操作日志
AUTH-->>FE : {deleted : true, replacedWithUnknown : true, refCount : N}
```

**图表来源**
- [server/routes/tags.py:37-43](file://server/routes/tags.py#L37-43)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)
- [server/services/tag_service.py:103-111](file://server/services/tag_service.py#L103-111)

### 前端调用示例（路径参考）
- 获取知识库分类列表：GET /tags?category=knowledge_category（需要Authorization头）
- 列出知识条目：GET /knowledge?categoryTagId={id}&search={keyword}（需要Authorization头）
- 新建知识条目：POST /knowledge {title, categoryTagId, content, sourceUrl, photoIds}（需要Authorization头）
- 更新知识条目：PUT /knowledge/{kb_id} {...}（需要Authorization头）
- 删除知识条目：DELETE /knowledge/{kb_id}（需要Authorization头）
- 创建标签：POST /tags {name, category, maxChars}（需要Authorization头）
- 重命名标签：PUT /tags/{tag_id} {name}（需要Authorization头）
- 删除标签：DELETE /tags/{tag_id}?confirm=true（需要Authorization头）

**章节来源**
- [client/js/pages/knowledge.js:40-41](file://client/js/pages/knowledge.js#L40-41)
- [client/js/pages/knowledge.js:86](file://client/js/pages/knowledge.js#L86)
- [client/js/pages/tags.js:26-31](file://client/js/pages/tags.js#L26-31)
- [client/js/pages/tags.js:52](file://client/js/pages/tags.js#L52)
- [client/js/pages/tags.js:94](file://client/js/pages/tags.js#L94)
- [client/js/pages/tags.js:112](file://client/js/pages/tags.js#L112)