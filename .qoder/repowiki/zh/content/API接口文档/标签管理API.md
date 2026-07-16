# 标签管理API

<cite>
**本文引用的文件**   
- [server/routes/tags.py](file://server/routes/tags.py)
- [server/services/tag_service.py](file://server/services/tag_service.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [client/js/pages/tags.js](file://client/js/pages/tags.js)
- [client/js/api.js](file://client/js/api.js)
</cite>

## 更新摘要
**变更内容**   
- 新增预设标签与自定义标签的区分处理逻辑
- 更新标签权限控制机制，支持用户隔离
- 增强标签分类管理的灵活性
- 优化引用保护机制以适配新的标签类型

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与扩展性](#性能与扩展性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：RESTful API 参考](#附录restful-api-参考)

## 简介
本文件为"标签管理系统"的完整API接口文档，覆盖以下能力：
- **新增** 预设标签（全局可访问）与自定义标签（用户隔离）的区分管理
- 标签分类管理与层级（按 category 分组）
- 预设标签保护机制（不可删除）
- 引用计数与引用保护（删除时级联替换为系统保留的【未知】标签）
- 标签增删改查、重命名、查询等 RESTful 端点
- 请求/响应格式、错误码说明
- 数据完整性约束与级联操作规则
- 设计模式与扩展性建议

## 项目结构
后端采用 Flask Blueprint 路由 + Service 层 + SQLite 数据库。前端通过统一 API 封装调用后端接口。

```mermaid
graph TB
subgraph "前端"
A["client/js/pages/tags.js<br/>标签管理页面"]
B["client/js/api.js<br/>统一请求封装"]
end
subgraph "后端"
C["server/routes/tags.py<br/>Flask 路由"]
D["server/services/tag_service.py<br/>标签业务逻辑"]
E["server/services/_db.py<br/>DB 连接工具"]
F["server/config.py<br/>配置与常量"]
G["server/lib/response.py<br/>统一响应格式"]
H["server/db/schema.sql<br/>表结构与约束"]
I["server/middleware/auth.py<br/>认证中间件"]
J["server/models/user_tag.py<br/>用户标签模型"]
end
A --> B
B --> C
C --> D
D --> E
D --> F
D --> H
C --> G
D --> I
D --> J
```

**图表来源**
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-L44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-L123)
- [server/services/_db.py:1-52](file://server/services/_db.py#L1-L52)
- [server/config.py:1-75](file://server/config.py#L1-L75)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-L32)
- [server/db/schema.sql:1-130](file://server/db/schema.sql#L1-L130)
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-129)
- [client/js/api.js:1-73](file://client/js/api.js#L1-73)

## 核心组件
- 路由层：定义 /api/tags 相关端点，解析参数并调用服务层。
- 服务层：实现标签创建、重命名、删除、列表查询、引用计数统计、未知标签保障等核心逻辑。
- **新增** 权限控制层：区分预设标签和自定义标签的访问权限
- 数据层：SQLite 表 tag 及关联表的引用字段；外键在应用层做级联处理。
- 配置与常量：系统保留标签 ID、最大字符数策略、时间戳生成等。
- 响应封装：统一 JSON 返回格式 { code, data, message }。
- 前端交互：标签管理页按分类展示、新增、编辑、删除，并在有引用时提示确认。

**章节来源**
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-123)
- [server/config.py:67-68](file://server/config.py#L67-68)
- [server/lib/response.py:11-27](file://server/lib/response.py#L11-27)
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-129)

## 架构总览
标签系统的整体流程如下：
- 前端通过 api.js 发起 HTTP 请求到 /api/tags。
- Flask 路由接收请求，校验参数后委托给 tag_service。
- **新增** 权限验证：检查当前用户对标签的访问权限（预设标签全局可访问，自定义标签需用户匹配）
- tag_service 执行业务规则（唯一性、长度限制、预设保护、引用计数、级联替换）。
- 使用 _db 工具访问 SQLite，读取/写入 tag 表及相关引用表。
- 返回统一格式的 JSON 响应。

```mermaid
sequenceDiagram
participant FE as "前端(tags.js)"
participant API as "api.js"
participant RT as "routes/tags.py"
participant AUTH as "权限验证"
participant SV as "services/tag_service.py"
participant DB as "_db.py + schema.sql"
FE->>API : GET /api/tags?category=...
API->>RT : GET /tags
RT->>AUTH : 验证用户权限
AUTH->>SV : 获取标签列表(含权限过滤)
SV->>DB : 查询tag + 计算refCount
DB-->>SV : 标签列表
SV-->>RT : 列表(含refCount+权限信息)
RT-->>API : success(data)
API-->>FE : JSON{code,data,message}
```

**图表来源**
- [client/js/pages/tags.js:26-31](file://client/js/pages/tags.js#L26-31)
- [client/js/api.js:62-65](file://client/js/api.js#L62-65)
- [server/routes/tags.py:12-15](file://server/routes/tags.py#L12-15)
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-22)
- [server/services/_db.py:43-51](file://server/services/_db.py#L43-51)
- [server/db/schema.sql:9-18](file://server/db/schema.sql#L9-18)

## 详细组件分析

### 数据模型与约束
- 标签表 tag
  - 主键 id（文本）
  - name（非空）
  - category（枚举：breed/genotype/breeding_stage/knowledge_category）
  - is_preset（是否预设）
  - max_chars（名称最大长度）
  - created_at/updated_at（时间戳）
  - **新增** owner_id（所有者ID，用于自定义标签的用户隔离）
- 关联引用
  - bird.breed_tag_id、bird.genotype_tag_id
  - breeding_stage.tag_id
  - knowledge_entry.category_tag_id
- 约束与索引
  - category 检查约束
  - 针对 category 和常用引用字段建立索引以提升查询性能
  - 外键在应用层进行级联更新，数据库侧未强制外键
  - **新增** 对 owner_id 建立索引以优化用户标签查询

**章节来源**
- [server/db/schema.sql:9-18](file://server/db/schema.sql#L9-18)
- [server/db/schema.sql:21-53](file://server/db/schema.sql#L21-53)
- [server/db/schema.sql:84-108](file://server/db/schema.sql#L84-108)

### 标签分类与预设
- 分类维度
  - breed：品种标签
  - genotype：基因型标签
  - breeding_stage：繁殖阶段标签
  - knowledge_category：知识库分类
- 预设标签
  - is_preset=1 的标签不可删除，但允许改名
  - 系统内置一个保留的"未知"标签，用于被删除标签的引用回填
  - **新增** 预设标签对所有用户全局可见，无需权限验证
- 自定义标签
  - **新增** is_preset=0 的标签属于特定用户，仅所有者可访问
  - **新增** 支持用户间的标签共享机制（可选功能）

**章节来源**
- [server/services/tag_service.py:74-76](file://server/services/tag_service.py#L74-76)
- [server/services/tag_service.py:103-110](file://server/services/tag_service.py#L103-110)
- [server/config.py:67-68](file://server/config.py#L67-68)

### 权限控制机制
- **新增** 预设标签权限
  - 所有用户均可读取预设标签
  - 仅管理员可修改预设标签属性
  - 预设标签不可删除
- **新增** 自定义标签权限
  - 仅标签所有者可完全控制（读、写、删除）
  - 其他用户可查看但不修改
  - 支持标签分享功能（可选）
- **新增** 权限验证流程
  - 请求进入时验证用户身份
  - 根据标签类型和用户角色执行相应权限检查
  - 返回统一的权限错误信息

**章节来源**
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-22)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-47)

### 引用计数与保护机制
- 引用来源
  - bird.breed_tag_id/genotype_tag_id
  - breeding_stage.tag_id
  - knowledge_entry.category_tag_id
- 删除策略
  - 若存在引用且未显式确认，则返回 needConfirm/refCount
  - 确认后，将所有引用指向该标签的记录更新为系统保留的"未知"标签
  - 多个被删除标签的历史引用将合并为同一个"未知"标签
- 未知标签保障
  - 删除前确保"未知"标签存在，不存在则自动插入
- **新增** 权限感知的引用检查
  - 仅检查当前用户有权访问的标签引用
  - 跨用户的引用不会阻止标签删除

**章节来源**
- [server/services/tag_service.py:113-122](file://server/services/tag_service.py#L113-122)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)
- [server/services/tag_service.py:103-110](file://server/services/tag_service.py#L103-110)

### 业务流程图（删除标签）
```mermaid
flowchart TD
Start(["开始"]) --> LoadTag["加载标签信息"]
LoadTag --> CheckPreset{"是否预设标签?"}
CheckPreset --> |是| CheckAdmin{"是否为管理员?"}
CheckAdmin --> |否| ErrPerm["返回错误：无权限删除预设标签"]
CheckAdmin --> |是| CountRefs["统计引用数量"]
CheckPreset --> |否| CheckOwner{"是否为标签所有者?"}
CheckOwner --> |否| ErrPerm2["返回错误：无权限删除他人标签"]
CheckOwner --> |是| CountRefs
CountRefs --> HasRef{"是否有引用?"}
HasRef --> |是| NeedConfirm{"是否已确认删除?"}
NeedConfirm --> |否| ReturnNeed["返回needConfirm+refCount"]
NeedConfirm --> |是| EnsureUnknown["确保未知标签存在"]
HasRef --> |否| DeleteTag["直接删除标签"]
EnsureUnknown --> CascadeReplace["级联替换引用为未知标签"]
CascadeReplace --> DeleteTag
DeleteTag --> Done(["完成"])
ErrPerm --> Done
ErrPerm2 --> Done
ReturnNeed --> Done
```

**图表来源**
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)
- [server/services/tag_service.py:103-110](file://server/services/tag_service.py#L103-110)

### 类与模块关系
```mermaid
classDiagram
class TagsRoute {
+list_tags()
+create_tag()
+rename_tag(tag_id)
+delete_tag(tag_id)
}
class TagService {
+list_tags(category)
+get_tag(tag_id)
+create_tag(name, category, max_chars)
+rename_tag(tag_id, new_name)
+delete_tag(tag_id, confirm)
-_count_refs(conn, tag_id, category)
-_ensure_unknown(conn)
-_check_permissions(user_id, tag_id)
}
class PermissionChecker {
+check_preset_access(user_id, action)
+check_custom_owner(user_id, tag_id, action)
+validate_user_context()
}
class DBUtil {
+db_connection()
+fetch_all(sql, params)
+fetch_one(sql, params)
+now_iso()
}
class Config {
+RESERVED_UNKNOWN_TAG_ID
}
class Response {
+success(data, message)
+error_response(code, message, http_status)
+not_found(message)
}
TagsRoute --> TagService : "调用"
TagService --> PermissionChecker : "权限验证"
TagService --> DBUtil : "读写"
TagService --> Config : "常量"
TagsRoute --> Response : "统一响应"
```

**图表来源**
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-123)
- [server/services/_db.py:1-52](file://server/services/_db.py#L1-52)
- [server/config.py:67-68](file://server/config.py#L67-68)
- [server/lib/response.py:11-27](file://server/lib/response.py#L11-27)

## 依赖关系分析
- 路由对服务的单向依赖
- 服务对数据库工具与配置的依赖
- **新增** 服务对权限检查器的依赖
- 前端对统一 API 封装的依赖
- 无循环依赖

```mermaid
graph LR
tags_js["client/js/pages/tags.js"] --> api_js["client/js/api.js"]
api_js --> routes_tags["server/routes/tags.py"]
routes_tags --> service_tag["server/services/tag_service.py"]
service_tag --> permission_checker["权限检查器"]
service_tag --> db_util["server/services/_db.py"]
service_tag --> config["server/config.py"]
routes_tags --> response_lib["server/lib/response.py"]
```

**图表来源**
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-129)
- [client/js/api.js:1-73](file://client/js/api.js#L1-73)
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-123)
- [server/services/_db.py:1-52](file://server/services/_db.py#L1-52)
- [server/config.py:1-75](file://server/config.py#L1-75)
- [server/lib/response.py:1-32](file://server/lib/response.py#L1-32)

## 性能与扩展性
- 性能
  - 列表查询按 category/is_preset/name 排序，配合索引提升效率
  - 引用计数按 category 分支查询，避免全表扫描
  - 删除时的级联更新为批量 UPDATE，减少多次往返
  - **新增** 权限检查缓存，减少重复的权限验证开销
- 扩展性
  - 新增标签分类需在 schema 的 CHECK 约束与服务层 _count_refs 中同步扩展
  - 可引入缓存层（如 Redis）缓存 refCount，降低高频查询压力
  - 可将"未知"标签作为系统种子数据初始化，避免运行时动态插入
  - **新增** 支持细粒度的权限控制策略（基于角色的访问控制）

## 故障排查指南
- 常见错误
  - 参数缺失或非法：返回 400，message 包含具体原因（如"标签名不能为空"、"标签名不能超过 N 字"）
  - 资源不存在：删除/重命名时标签不存在，返回 404
  - 预设标签删除：返回 400，提示不可删除
  - 需要确认删除：返回 needConfirm 与 refCount，前端应二次确认
  - **新增** 权限错误：返回 403，提示无权限访问或操作标签
- 定位方法
  - 检查请求路径与方法是否正确
  - 核对 category 是否在允许集合内
  - 查看服务端日志中的 ValueError 消息
  - 确认"未知"标签是否存在于 tag 表
  - **新增** 检查用户会话状态和权限令牌有效性

**章节来源**
- [server/lib/response.py:15-27](file://server/lib/response.py#L15-27)
- [server/services/tag_service.py:30-66](file://server/services/tag_service.py#L30-66)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)

## 结论
本标签管理系统以简洁清晰的三层架构实现了标签的分类管理、预设保护与引用保护。**新增的权限控制机制**有效区分了预设标签和自定义标签的处理逻辑，提供了更好的多用户支持和数据安全保证。通过统一的响应格式与严格的业务校验，保证了数据一致性与用户体验。未来可在缓存、审计日志、权限控制等方面进一步扩展。

## 附录：RESTful API 参考

### 通用约定
- 基础路径：/api
- 统一响应体：{ code: 0|非0, data: ..., message: "..." }
- 成功：code=0，data 为业务数据
- 失败：code≠0，http_status 为 4xx/5xx，message 描述错误原因
- **新增** 权限相关错误码：403 表示权限不足

**章节来源**
- [server/lib/response.py:11-27](file://server/lib/response.py#L11-27)
- [client/js/api.js:44-49](file://client/js/api.js#L44-49)

### 标签列表
- 方法：GET
- URL：/api/tags
- 查询参数：
  - category：可选，过滤指定分类（breed/genotype/breeding_stage/knowledge_category）
  - **新增** include_preset：可选，布尔值，默认true，控制是否包含预设标签
  - **新增** my_only：可选，布尔值，默认false，仅显示当前用户的自定义标签
- 响应体：
  - data：标签数组，每项包含 id、name、category、is_preset、max_chars、created_at、updated_at、refCount、owner_id
- 错误码：
  - 400：参数非法
  - 403：权限不足
  - 500：服务器内部错误

**章节来源**
- [server/routes/tags.py:12-15](file://server/routes/tags.py#L12-15)
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-22)

### 创建标签
- 方法：POST
- URL：/api/tags
- 请求体：
  - name：字符串，必填
  - category：字符串，必填，限定值见上
  - maxChars：整数，可选，默认 6
  - **新增** isPreset：布尔值，可选，默认false，创建预设标签需管理员权限
- 响应体：
  - data：新建的标签对象（含 refCount=0、owner_id）
- 错误码：
  - 400：标签名为空或超过最大长度、同类型同名去重返回已有标签
  - 403：无权限创建预设标签
  - 500：服务器内部错误

**章节来源**
- [server/routes/tags.py:18-25](file://server/routes/tags.py#L18-25)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-47)

### 重命名标签
- 方法：PUT
- URL：/api/tags/{tag_id}
- 请求体：
  - name：字符串，必填
- 响应体：
  - data：更新后的标签对象
- 错误码：
  - 400：标签名为空、超过最大长度、同类型下名称重复
  - 403：无权限修改标签
  - 404：标签不存在
  - 500：服务器内部错误

**章节来源**
- [server/routes/tags.py:28-34](file://server/routes/tags.py#L28-34)
- [server/services/tag_service.py:50-66](file://server/services/tag_service.py#L50-66)

### 删除标签
- 方法：DELETE
- URL：/api/tags/{tag_id}
- 查询参数：
  - confirm：可选，值为 "true" 表示确认删除（当存在引用时必须提供）
- 响应体：
  - 无需确认：data={ deleted: true, replacedWithUnknown: false, refCount: 0 }
  - 需要确认：data={ needConfirm: true, refCount: N }
  - 已确认且有引用：data={ deleted: true, replacedWithUnknown: true, refCount: N }
- 错误码：
  - 400：预设标签不可删除
  - 403：无权限删除标签
  - 404：标签不存在
  - 500：服务器内部错误

**章节来源**
- [server/routes/tags.py:37-43](file://server/routes/tags.py#L37-43)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-100)

### 前端交互要点
- 列表渲染：按分类分组显示，展示引用计数
- **新增** 权限标识：在标签列表中显示标签类型（预设/自定义）和所有者信息
- 新增：输入名称后提交，支持回车触发
- 编辑：行内切换为输入框，提交重命名
- 删除：
  - 若无引用：弹出确认对话框
  - 若有引用：提示将被标记为"未知"，需用户确认后再发送 confirm=true
  - **新增** 权限检查：删除前验证用户权限，无权限时显示相应提示信息

**章节来源**
- [client/js/pages/tags.js:26-122](file://client/js/pages/tags.js#L26-122)
- [client/js/api.js:62-65](file://client/js/api.js#L62-65)