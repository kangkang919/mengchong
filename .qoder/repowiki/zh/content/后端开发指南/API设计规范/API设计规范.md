# API设计规范

<cite>
**本文引用的文件**
- [server/app.py](file://server/app.py)
- [server/config.py](file://server/config.py)
- [server/lib/response.py](file://server/lib/response.py)
- [client/js/api.js](file://client/js/api.js)
- [server/routes/birds.py](file://server/routes/birds.py)
- [server/routes/photos.py](file://server/routes/photos.py)
- [server/routes/tags.py](file://server/routes/tags.py)
- [server/routes/export.py](file://server/routes/export.py)
- [server/services/_db.py](file://server/services/_db.py)
- [server/services/photo_service.py](file://server/services/photo_service.py)
- [server/lib/image_utils.py](file://server/lib/image_utils.py)
- [server/lib/oss_client.py](file://server/lib/oss_client.py)
</cite>

## 更新摘要
**所做更改**
- 新增认证相关的请求头规范章节，详细说明JWT令牌传递机制
- 扩展接口权限控制与访问频率限制机制章节，包含完整的认证流程设计
- 更新受保护端点的访问控制规范，提供具体的实现建议
- 增强前端认证状态管理的最佳实践指导

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本规范面向萌宠档案项目的RESTful API，统一约定响应格式、错误码与HTTP状态码映射、请求参数校验规则、文件上传下载处理模式、分页/排序/筛选设计模式、API版本管理策略、文档生成与Swagger集成方案、权限控制与访问频率限制机制。所有约定均基于当前代码实现进行提炼与扩展建议，确保前后端一致性与可维护性。

## 项目结构
后端采用Flask蓝图按领域划分路由，服务层封装业务逻辑，工具库提供图片处理与对象存储抽象；前端通过统一的api.js发起请求并解析统一响应体。

```mermaid
graph TB
subgraph "客户端"
A["client/js/api.js"]
end
subgraph "服务端应用"
B["server/app.py"]
C["server/config.py"]
D["server/lib/response.py"]
end
subgraph "路由层"
R1["server/routes/birds.py"]
R2["server/routes/photos.py"]
R3["server/routes/tags.py"]
R4["server/routes/export.py"]
end
subgraph "服务层"
S1["server/services/_db.py"]
S2["server/services/photo_service.py"]
end
subgraph "工具与存储"
U1["server/lib/image_utils.py"]
U2["server/lib/oss_client.py"]
end
A --> B
B --> D
B --> R1
B --> R2
B --> R3
B --> R4
R1 --> S1
R2 --> S2
S2 --> U1
S2 --> U2
B --> C
```

图表来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-75](file://server/config.py#L30-L75)
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-L31)
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [server/routes/birds.py:12-56](file://server/routes/birds.py#L12-L56)
- [server/routes/photos.py:52-111](file://server/routes/photos.py#L52-L111)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-L43)
- [server/routes/export.py:15-32](file://server/routes/export.py#L15-L32)
- [server/services/_db.py:16-51](file://server/services/_db.py#L16-L51)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [server/lib/image_utils.py:42-88](file://server/lib/image_utils.py#L42-L88)
- [server/lib/oss_client.py:132-163](file://server/lib/oss_client.py#L132-L163)

章节来源
- [server/app.py:40-97](file://server/app.py#L40-L97)
- [server/config.py:30-75](file://server/config.py#L30-L75)

## 核心组件
- 统一响应与错误封装：定义成功与错误返回结构，并在全局错误处理器中保证JSON输出。
- 路由层：按资源划分蓝图，负责参数提取、调用服务层、返回统一响应。
- 服务层：业务编排（如照片上传的压缩、双写、落库与回滚）。
- 工具与存储：图片处理与OSS/本地双后端抽象。
- 前端请求封装：统一拼接路径、查询串、超时、错误解析与原始响应透传。

章节来源
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-L31)
- [server/app.py:79-96](file://server/app.py#L79-L96)
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)

## 架构总览
下图展示一次"鸟只新增"的端到端流程，体现路由→服务→存储→数据库的交互以及统一响应格式的应用。

```mermaid
sequenceDiagram
participant FE as "前端(api.js)"
participant APP as "Flask应用(app.py)"
participant RT as "路由(birds.py)"
participant SV as "服务(bird_service.py)"
participant DB as "SQLite(_db.py)"
participant PH as "服务(photo_service.py)"
participant IMG as "工具(image_utils.py)"
participant OSS as "存储(oss_client.py)"
FE->>APP : POST /api/photos/upload (multipart)
APP->>RT : 分发到 photos.upload
RT->>PH : upload(files)
loop 每个文件
PH->>IMG : 压缩/缩略图
IMG-->>PH : 字节流
PH->>OSS : put_object(orig, thumb)
OSS-->>PH : ossKey/thumbnailKey
end
PH->>DB : INSERT photo
DB-->>PH : photoId
PH-->>RT : [Photo{...}]
RT-->>FE : {code : 0,data : [...],message : "ok"}
FE->>APP : POST /api/birds (含photoId等)
APP->>RT : 分发到 birds.create
RT->>SV : create_bird(payload)
SV->>DB : INSERT bird + 关联
DB-->>SV : id
SV-->>RT : Bird{id}
RT-->>FE : {code : 0,data : {id,...},message : "ok"}
```

图表来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [server/lib/image_utils.py:42-88](file://server/lib/image_utils.py#L42-L88)
- [server/lib/oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)
- [server/services/_db.py:24-34](file://server/services/_db.py#L24-L34)
- [server/routes/birds.py:29-38](file://server/routes/birds.py#L29-L38)

## 详细组件分析

### 统一响应与错误处理
- 成功响应：{ code: 0, data: {...}, message: "ok" }
- 错误响应：{ code: 非0, data: null, message: "..." }，同时设置HTTP状态码
- 全局错误处理器：对400/404/405/500返回JSON，避免HTML错误页泄露
- 常见便捷方法：success、error_response、not_found、bad_request、server_error

```mermaid
flowchart TD
Start(["进入错误处理器"]) --> CheckType{"异常类型/状态码?"}
CheckType --> |400| BadReq["返回 {code:400,message:'请求参数错误'}"]
CheckType --> |404| NotFound["返回 {code:404,message:'资源不存在'}"]
CheckType --> |405| MethodNotAllowed["返回 {code:405,message:'请求方法不被允许'}"]
CheckType --> |500| ServerErr["返回 {code:500,message:'服务器内部错误'}"]
BadReq --> End(["结束"])
NotFound --> End
MethodNotAllowed --> End
ServerErr --> End
```

图表来源
- [server/app.py:79-96](file://server/app.py#L79-L96)
- [server/lib/response.py:15-31](file://server/lib/response.py#L15-L31)

章节来源
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-L31)
- [server/app.py:79-96](file://server/app.py#L79-L96)

### RESTful API 设计原则
- 资源命名：名词复数形式，使用小写字母与连字符分隔（示例：/api/birds、/api/tags、/api/knowledge）
- HTTP方法语义：GET读取、POST创建、PUT更新、DELETE删除
- 路径层级：子资源以父资源ID为前缀（如 /api/birds/:id）
- 查询参数：用于筛选、搜索、分页、排序（见后文"分页/排序/筛选"）
- 幂等性：GET/PUT/DELETE幂等；POST不幂等
- 内容协商：默认application/json；文件接口返回二进制或重定向URL
- 版本化：统一基础路径/api，未来可通过/api/v1/...演进

章节来源
- [server/app.py:52-60](file://server/app.py#L52-60)
- [server/routes/birds.py:12-56](file://server/routes/birds.py#L12-56)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-43)
- [server/routes/export.py:15-32](file://server/routes/export.py#L15-32)

### 统一响应格式标准
- 成功：{ code: 0, data: 任意, message: "ok" }
- 失败：{ code: 业务码, data: null, message: "人类可读消息" }
- HTTP状态码仅用于粗粒度分类（4xx/5xx），具体错误由code/message表达
- 前端统一解析：若json.code !== 0则抛出带code的错误对象；否则返回data

章节来源
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-31)
- [client/js/api.js:38-49](file://client/js/api.js#L38-49)

### 错误响应封装机制与HTTP状态码映射
- 400：请求参数错误（如必填缺失、格式非法）
- 404：资源不存在
- 405：请求方法不被允许
- 500：服务器内部错误
- 业务错误：在路由或服务层抛出ValueError或自定义异常，统一转为错误响应

章节来源
- [server/app.py:79-96](file://server/app.py#L79-96)
- [server/routes/birds.py:32-38](file://server/routes/birds.py#L32-38)
- [server/routes/tags.py:24-34](file://server/routes/tags.py#L24-34)

### 请求参数验证规则与数据格式规范
- JSON请求体：Content-Type: application/json；字段名采用驼峰（如 name、breedTagId、ringId）
- 必填校验：例如创建鸟只时name必填；缺失返回400
- 唯一性约束：如脚环号ringId全局唯一，重复返回400
- 枚举值：如birthDateMode、status等需遵循约定值
- 日期时间：ISO 8601 UTC字符串；date使用YYYY-MM-DD
- 表单上传：multipart/form-data，files字段为数组，单次最多6张

章节来源
- [server/routes/birds.py:31-38](file://server/routes/birds.py#L31-38)
- [server/services/bird_service.py:75-112](file://server/services/bird_service.py#L75-112)
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-63)
- [server/config.py:36-44](file://server/config.py#L36-44)

### 文件上传下载接口的统一处理方式
- 上传
  - 接口：POST /api/photos/upload，multipart/form-data，files[]
  - 限制：单次最多6张；单请求最大32MB
  - 处理：原图压缩（WebP，最大宽度1080px）、生成缩略图（400x400）
  - 存储：优先OSS，未配置自动降级本地；原子写入（双写成功后才落库，失败回滚已写对象）
  - 响应：返回包含id、ossKey、thumbnailKey等的Photo列表
- 下载
  - 信息：GET /api/photos/:id，返回Photo元数据（含签名URL）
  - 原图：GET /api/photos/:id/full，返回图片二进制（带缓存头）
  - 缩略图：GET /api/photos/:id/thumb，返回缩略图二进制（带缓存头）
  - 本地降级：静态路由 /static/uploads/<path> 直接暴露本地文件
- 删除
  - DELETE /api/photos/:id，级联解除引用并删除存储对象

```mermaid
flowchart TD
U(["上传入口"]) --> Parse["解析 multipart files[]"]
Parse --> Validate{"数量≤6且非空?"}
Validate --> |否| Err400["返回400错误"]
Validate --> |是| Compress["压缩原图+生成缩略图"]
Compress --> PutStore["写入OSS/本地(原图+缩略图)"]
PutStore --> WriteDB["INSERT photo记录"]
WriteDB --> Return["返回[Photo]"]
Err400 --> End(["结束"])
Return --> End
```

图表来源
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-63)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-62)
- [server/lib/image_utils.py:42-88](file://server/lib/image_utils.py#L42-88)
- [server/lib/oss_client.py:132-147](file://server/lib/oss_client.py#L132-147)
- [server/app.py:62-66](file://server/app.py#L62-66)

章节来源
- [server/routes/photos.py:52-111](file://server/routes/photos.py#L52-111)
- [server/services/photo_service.py:22-148](file://server/services/photo_service.py#L22-148)
- [server/lib/image_utils.py:42-98](file://server/lib/image_utils.py#L42-98)
- [server/lib/oss_client.py:30-104](file://server/lib/oss_client.py#L30-104)
- [server/config.py:36-44](file://server/config.py#L36-44)

### 分页查询、排序和筛选参数的设计模式
- 现状：当前列表接口支持筛选（如status、breedTagId、search）与默认排序（created_at DESC）
- 建议模式（向后兼容）：
  - 分页：page=1, page_size=20（默认）
  - 排序：sort_by=created_at, sort_order=desc（默认）
  - 筛选：沿用现有query参数，新增可选过滤项
- 响应结构扩展：{ code:0, data:{ items:[], total:N, page:P, pageSize:S } }

章节来源
- [server/routes/birds.py:12-18](file://server/routes/birds.py#L12-18)
- [server/services/bird_service.py:36-55](file://server/services/bird_service.py#L36-55)

### API版本管理策略与向后兼容性保证
- 当前策略：统一基础路径/api，通过蓝图url_prefix注册
- 演进建议：
  - 引入/api/v1/...作为首个稳定版本
  - 旧版保留至明确弃用公告期结束后下线
  - 变更遵循：新增字段保持可选；删除字段需废弃过渡期；破坏性变更必须升级主版本
- 前端兼容：api.js的BASE路径集中管理，便于切换版本前缀

章节来源
- [server/app.py:52-60](file://server/app.py#L52-60)
- [client/js/api.js:5-7](file://client/js/api.js#L5-7)

### API文档生成规范与Swagger集成方案
- 规范要点：
  - 每个接口描述：方法、路径、说明、请求参数、响应体、错误码
  - 统一响应体结构、错误码字典、示例请求/响应
- 集成建议：
  - 使用Flask-Swagger-UI或flasgger，从注解/注释生成OpenAPI 3.0
  - 将/api/docs挂载于开发环境，生产环境按需开关
  - 文档与代码同步：在路由函数注释中声明参数与响应模型

章节来源
- [server/app.py:52-60](file://server/app.py#L52-60)

### 接口权限控制与访问频率限制机制

#### 认证相关请求头规范
- **Authorization请求头**：Bearer Token认证方式
  - 格式：`Authorization: Bearer <JWT令牌>`
  - 令牌有效期：建议2小时，支持刷新机制
  - 令牌格式：JWT（JSON Web Token），包含用户ID、角色、过期时间等信息
- **Content-Type请求头**：
  - JSON数据：`application/json`
  - 文件上传：`multipart/form-data`
  - 表单提交：`application/x-www-form-urlencoded`
- **Accept请求头**：指定期望的响应格式，默认为`application/json`
- **X-Request-ID请求头**：请求追踪标识，用于日志关联和问题排查

#### JWT令牌传递机制
- **令牌获取**：
  - 登录接口：POST /api/auth/login，返回包含access_token和refresh_token的响应
  - 令牌格式：
    ```json
    {
      "code": 0,
      "data": {
        "access_token": "eyJhbGciOiJIUzI1NiIs...",
        "refresh_token": "dGhpcyBpcyBhIHJlZnJlc2ggdG9rZW4",
        "expires_in": 7200,
        "token_type": "Bearer"
      },
      "message": "登录成功"
    }
    ```
- **令牌刷新**：
  - 接口：POST /api/auth/refresh
  - 使用refresh_token获取新的access_token
  - 支持批量刷新和令牌轮换
- **令牌注销**：
  - 接口：POST /api/auth/logout
  - 使当前令牌失效，清理会话信息

#### 受保护端点的访问控制规范
- **认证中间件**：
  - 在路由装饰器中使用@require_auth装饰器
  - 自动验证Authorization请求头中的JWT令牌
  - 令牌无效或过期时返回401状态码
- **授权检查**：
  - 基于角色的访问控制（RBAC）
  - 细粒度权限控制到资源级别
  - 支持动态权限配置
- **权限等级**：
  - public：公开访问，无需认证
  - authenticated：需要登录认证
  - admin：管理员权限
  - resource_owner：资源所有者权限

```mermaid
sequenceDiagram
participant Client as "客户端"
participant Auth as "认证中间件"
participant Router as "路由处理器"
participant Service as "业务服务"
participant DB as "数据库"
Client->>Auth : 请求 + Authorization : Bearer token
Auth->>Auth : 验证JWT令牌有效性
alt 令牌有效
Auth->>Router : 转发请求携带用户信息
Router->>Service : 执行业务逻辑
Service->>DB : 数据操作
DB-->>Service : 返回结果
Service-->>Router : 业务结果
Router-->>Client : 统一响应格式
else 令牌无效或过期
Auth-->>Client : 401 Unauthorized
end
```

图表来源
- [server/app.py:47-48](file://server/app.py#L47-48)
- [server/config.py:36-44](file://server/config.py#L36-44)

#### 访问频率限制机制
- **限流策略**：
  - 基于IP地址的滑动窗口限流
  - 基于用户ID的请求计数限流
  - 区分不同接口的限流阈值
- **限流配置**：
  - 登录接口：每分钟10次
  - 普通API：每分钟60次
  - 文件上传：每分钟5次
- **限流响应**：
  - 超过限制时返回429 Too Many Requests
  - 响应头包含重试时间信息
  - 支持自定义限流消息

#### 安全最佳实践
- **HTTPS强制**：生产环境强制使用HTTPS传输
- **CORS配置**：白名单域名访问控制
- **请求大小限制**：防止大请求攻击
- **输入验证**：严格的参数验证和SQL注入防护
- **敏感信息保护**：密码加密存储，日志脱敏处理

**Section sources**
- [server/config.py:36-44](file://server/config.py#L36-44)
- [server/app.py:47-48](file://server/app.py#L47-48)

## 依赖分析
```mermaid
graph LR
App["app.py"] --> Resp["lib/response.py"]
App --> Birds["routes/birds.py"]
App --> Photos["routes/photos.py"]
App --> Tags["routes/tags.py"]
App --> Export["routes/export.py"]
Birds --> DB["_db.py"]
Photos --> PhotoSvc["services/photo_service.py"]
PhotoSvc --> Img["lib/image_utils.py"]
PhotoSvc --> OSS["lib/oss_client.py"]
App --> Conf["config.py"]
```

图表来源
- [server/app.py:52-60](file://server/app.py#L52-60)
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-31)
- [server/routes/birds.py:12-56](file://server/routes/birds.py#L12-56)
- [server/routes/photos.py:52-111](file://server/routes/photos.py#L52-111)
- [server/routes/tags.py:12-43](file://server/routes/tags.py#L12-43)
- [server/routes/export.py:15-32](file://server/routes/export.py#L15-32)
- [server/services/_db.py:16-51](file://server/services/_db.py#L16-51)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-62)
- [server/lib/image_utils.py:42-88](file://server/lib/image_utils.py#L42-88)
- [server/lib/oss_client.py:132-163](file://server/lib/oss_client.py#L132-163)
- [server/config.py:30-75](file://server/config.py#L30-75)

章节来源
- [server/app.py:52-60](file://server/app.py#L52-60)
- [server/config.py:30-75](file://server/config.py#L30-75)

## 性能考虑
- 图片处理：压缩与缩略图生成在上传阶段完成，减少带宽与渲染开销
- 存储缓存：图片下载增加Cache-Control，提升浏览器缓存命中率
- 数据库：WAL模式提升并发读性能；批量查询避免N+1
- 上传限制：MAX_CONTENT_LENGTH防止大请求拖垮服务
- 建议：
  - 引入CDN缓存静态资源
  - 对热点接口增加服务端缓存（如Redis）
  - 异步任务处理耗时操作（如大批量导出）

章节来源
- [server/routes/photos.py:82-85](file://server/routes/photos.py#L82-85)
- [server/services/_db.py:16-21](file://server/services/_db.py#L16-21)
- [server/config.py:36-44](file://server/config.py#L36-44)

## 故障排查指南
- 常见问题定位：
  - 400错误：检查必填字段、枚举值、唯一性约束
  - 404错误：确认资源ID是否存在
  - 405错误：核对HTTP方法与路由定义
  - 500错误：查看服务端日志与异常堆栈
- 上传失败：
  - 确认文件大小与数量限制
  - 检查OSS/本地存储可用性与权限
  - 观察是否触发回滚（孤儿文件清理）
- 图片无法加载：
  - 检查full/thumb接口是否返回有效二进制或签名URL
  - 确认浏览器缓存头与CDN命中情况
- 认证相关问题：
  - 检查Authorization请求头格式是否正确
  - 验证JWT令牌是否过期或无效
  - 确认用户权限是否足够访问目标资源

章节来源
- [server/app.py:79-96](file://server/app.py#L79-96)
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-63)
- [server/services/photo_service.py:55-62](file://server/services/photo_service.py#L55-62)

## 结论
本规范总结了当前项目的API设计实践与改进方向，重点围绕统一响应、错误处理、文件传输、版本管理与可扩展的分页/排序/筛选模式。建议在后续迭代中逐步引入鉴权、限流与自动化文档生成，以提升安全性、稳定性与协作效率。特别是认证机制的实现，将为系统提供完整的安全保障体系。

## 附录
- 统一响应字段字典：
  - code：整数，0表示成功，非0表示业务错误
  - data：任意类型，成功时为业务数据，失败时为null
  - message：字符串，人类可读的错误或成功提示
- 常用HTTP状态码与业务码映射：
  - 400 → code:400（参数错误）
  - 401 → code:401（未认证）
  - 403 → code:403（无权限）
  - 404 → code:404（资源不存在）
  - 405 → code:405（方法不允许）
  - 429 → code:429（请求过于频繁）
  - 500 → code:500（服务器内部错误）

章节来源
- [server/lib/response.py:11-31](file://server/lib/response.py#L11-31)
- [server/app.py:79-96](file://server/app.py#L79-96)