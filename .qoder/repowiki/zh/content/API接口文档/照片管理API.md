# 照片管理API

<cite>
**本文引用的文件**   
- [server/routes/photos.py](file://server/routes/photos.py)
- [server/services/photo_service.py](file://server/services/photo_service.py)
- [server/lib/image_utils.py](file://server/lib/image_utils.py)
- [server/lib/oss_client.py](file://server/lib/oss_client.py)
- [server/config.py](file://server/config.py)
- [server/app.py](file://server/app.py)
- [server/lib/response.py](file://server/lib/response.py)
- [server/services/_db.py](file://server/services/_db.py)
- [server/db/schema.sql](file://server/db/schema.sql)
- [client/js/api.js](file://client/js/api.js)
- [client/js/components/photo-upload.js](file://client/js/components/photo-upload.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口说明](#详细接口说明)
6. [依赖与关系分析](#依赖与关系分析)
7. [性能与优化建议](#性能与优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：数据模型与配置](#附录数据模型与配置)

## 简介
本文件为“照片管理系统”的完整 RESTful API 文档，覆盖图片上传、智能压缩、缩略图生成、双存储策略（阿里云 OSS + 本地文件系统降级）以及照片管理相关的所有端点。文档包含每个端点的 HTTP 方法、URL 模式、请求参数、响应数据结构、错误处理说明，并附带 Pillow 图像处理库使用方式、OSS 集成细节、本地降级策略、压缩算法配置、存储路径规则与性能优化建议。

## 项目结构
后端采用 Flask 蓝图组织路由，服务层编排业务逻辑，工具层封装图片处理与存储访问，配置集中管理环境变量与默认值。前端通过统一 API 客户端调用 /api 前缀下的接口。

```mermaid
graph TB
subgraph "前端"
UI["浏览器/SPA"]
UploadComp["photo-upload.js<br/>批量上传组件"]
end
subgraph "后端(Flask)"
App["app.py<br/>应用入口/静态托管/错误处理"]
PhotosBP["routes/photos.py<br/>照片路由"]
PhotoSvc["services/photo_service.py<br/>上传/删除/签名URL"]
ImgUtil["lib/image_utils.py<br/>Pillow压缩/裁剪/缩略图"]
OSS["lib/oss_client.py<br/>OSS/本地双后端"]
Resp["lib/response.py<br/>统一JSON响应"]
DB["_db.py<br/>SQLite连接/事务"]
end
subgraph "存储"
OSSStore["阿里云OSS(可选)"]
LocalFS["本地文件系统<br/>server/static/uploads"]
end
UI --> UploadComp
UploadComp --> App
App --> PhotosBP
PhotosBP --> PhotoSvc
PhotoSvc --> ImgUtil
PhotoSvc --> OSS
PhotoSvc --> DB
OSS --> OSSStore
OSS --> LocalFS
App --> LocalFS
```

图表来源
- [server/app.py:40-77](file://server/app.py#L40-L77)
- [server/routes/photos.py:14-112](file://server/routes/photos.py#L14-L112)
- [server/services/photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [server/lib/image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [server/lib/oss_client.py:30-163](file://server/lib/oss_client.py#L30-L163)
- [server/lib/response.py:11-32](file://server/lib/response.py#L11-L32)
- [server/services/_db.py:16-52](file://server/services/_db.py#L16-L52)

章节来源
- [server/app.py:40-77](file://server/app.py#L40-L77)
- [server/config.py:30-75](file://server/config.py#L30-L75)

## 核心组件
- 路由层：定义 /api/photos 下所有端点，负责参数校验、缓存代理、返回统一响应。
- 服务层：编排上传流程（压缩→双写存储→落库），提供删除、获取信息、生成签名 URL 等能力。
- 图片处理：基于 Pillow 实现 WebP 压缩、缩略图生成、头像裁切与尺寸读取。
- 存储后端：根据环境变量自动选择阿里云 OSS 或本地文件系统；对外暴露统一的 put/get/delete/url 接口。
- 数据库：SQLite WAL 模式，事务上下文管理，记录照片元信息与关联关系。
- 统一响应：code=0 成功，非 0 业务错误；HTTP 状态码用于粗粒度错误分类。

章节来源
- [server/routes/photos.py:14-112](file://server/routes/photos.py#L14-L112)
- [server/services/photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [server/lib/image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [server/lib/oss_client.py:30-163](file://server/lib/oss_client.py#L30-L163)
- [server/services/_db.py:16-52](file://server/services/_db.py#L16-L52)
- [server/lib/response.py:11-32](file://server/lib/response.py#L11-L32)

## 架构总览
下图展示一次典型上传请求从前端到后端的完整调用链，包括图片压缩、双存储写入、数据库落盘与签名 URL 生成。

```mermaid
sequenceDiagram
participant FE as "前端(photo-upload.js)"
participant API as "Flask路由(/api/photos/upload)"
participant SVC as "PhotoService.upload_files"
participant IMG as "image_utils(Pillow)"
participant OSS as "oss_client(双后端)"
participant DB as "_db(SQLite)"
FE->>API : POST /api/photos/upload (multipart/form-data, files[])
API->>SVC : upload_files(files)
loop 对每个文件
SVC->>IMG : compress_image(raw)
SVC->>IMG : make_thumbnail(raw)
SVC->>OSS : put_object(orig_key, compressed)
SVC->>OSS : put_object(thumb_key, thumb)
SVC->>DB : INSERT photo(oss_key, thumbnail_key, size, w, h, ts)
end
SVC-->>API : 返回照片列表
API-->>FE : {code : 0, data : [...], message : "ok"}
```

图表来源
- [client/js/components/photo-upload.js:51-73](file://client/js/components/photo-upload.js#L51-L73)
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [server/lib/image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [server/lib/oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)
- [server/services/_db.py:24-34](file://server/services/_db.py#L24-L34)

## 详细接口说明

### 通用约定
- 基础路径：/api
- 统一响应体：{ code: 0|非0, data: {...}|null, message: "..." }
- 错误处理：HTTP 状态码用于粗粒度错误（4xx/5xx），业务错误通过 code 表达
- 超时：前端默认 15s，服务端最大请求体 32MB

章节来源
- [client/js/api.js:25-59](file://client/js/api.js#L25-L59)
- [server/lib/response.py:11-32](file://server/lib/response.py#L11-L32)
- [server/app.py:47-47](file://server/app.py#L47-L47)

---

### 上传照片（批量）
- 方法：POST
- URL：/api/photos/upload
- 请求头：Content-Type: multipart/form-data
- 表单字段：
  - files: File[]（支持多张，单次最多 6 张）
- 响应体：
  - data: Array<{ id, url, thumbUrl, width, height, original_size }>
  - code: 0 表示成功
- 错误：
  - 400：未找到文件或超过数量限制
  - 500：服务器内部错误（如存储失败、处理异常）

```mermaid
flowchart TD
Start(["进入 /api/photos/upload"]) --> CheckFiles["检查files是否为空"]
CheckFiles --> FilesEmpty{"为空?"}
FilesEmpty --> |是| Err400["返回400: 未找到上传文件"]
FilesEmpty --> |否| CheckCount["检查数量<=6"]
CheckCount --> OverLimit{"超过6张?"}
OverLimit --> |是| Err400b["返回400: 单次最多上传6张"]
OverLimit --> |否| LoopFiles["遍历每个文件"]
LoopFiles --> Compress["compress_image(raw)"]
Compress --> Thumb["make_thumbnail(raw)"]
Thumb --> PutOrig["put_object(orig_key, compressed)"]
PutOrig --> PutThumb["put_object(thumb_key, thumb)"]
PutThumb --> InsertDB["INSERT photo(oss_key, thumbnail_key, size, w, h, ts)"]
InsertDB --> NextFile{"还有文件?"}
NextFile --> |是| LoopFiles
NextFile --> |否| ReturnList["返回照片列表"]
Err400 --> End(["结束"])
Err400b --> End
ReturnList --> End
```

图表来源
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [server/lib/image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [server/lib/oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)
- [server/services/_db.py:24-34](file://server/services/_db.py#L24-L34)

章节来源
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/services/photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [client/js/components/photo-upload.js:51-73](file://client/js/components/photo-upload.js#L51-L73)

---

### 获取照片信息
- 方法：GET
- URL：/api/photos/{photo_id}
- 路径参数：
  - photo_id: 字符串（UUID风格）
- 响应体：
  - data: { id, oss_key, thumbnail_key, original_size, width, height, is_avatar, cropped_key, created_at, updated_at, url, thumbUrl[, croppedUrl] }
  - code: 0 表示成功
- 错误：
  - 404：照片不存在

章节来源
- [server/routes/photos.py:66-71](file://server/routes/photos.py#L66-L71)
- [server/services/photo_service.py:95-97](file://server/services/photo_service.py#L95-L97)
- [server/services/photo_service.py:138-147](file://server/services/photo_service.py#L138-L147)

---

### 获取原图（服务器代理+本地缓存）
- 方法：GET
- URL：/api/photos/{photo_id}/full
- 路径参数：
  - photo_id: 字符串
- 行为：
  - 优先从本地缓存目录读取（键映射自 OSS key），若不存在或过期则从 OSS 下载并缓存
  - 返回 image/jpeg 流，设置浏览器缓存头
- 响应：
  - 二进制图片数据
- 错误：
  - 404：照片不存在
  - 500：获取图片失败

```mermaid
sequenceDiagram
participant C as "客户端"
participant R as "路由(full)"
participant S as "服务(get_photo)"
participant L as "本地缓存(_get_cached_or_download)"
participant O as "OSS(get_object)"
C->>R : GET /api/photos/{id}/full
R->>S : get_photo(id)
S-->>R : {oss_key,...}
R->>L : _get_cached_or_download(oss_key)
alt 命中且未过期
L-->>R : 返回缓存字节
else 未命中或过期
L->>O : get_object(key)
O-->>L : 返回字节
L-->>R : 返回字节(并写入缓存)
end
R-->>C : 200 image/jpeg + Cache-Control
```

图表来源
- [server/routes/photos.py:74-87](file://server/routes/photos.py#L74-L87)
- [server/routes/photos.py:29-49](file://server/routes/photos.py#L29-L49)
- [server/lib/oss_client.py:138-141](file://server/lib/oss_client.py#L138-L141)

章节来源
- [server/routes/photos.py:74-87](file://server/routes/photos.py#L74-L87)
- [server/routes/photos.py:29-49](file://server/routes/photos.py#L29-L49)

---

### 获取缩略图（服务器代理+本地缓存）
- 方法：GET
- URL：/api/photos/{photo_id}/thumb
- 路径参数：
  - photo_id: 字符串
- 行为：
  - 优先从本地缓存目录读取（键映射自 thumbnail_key），若不存在或过期则从 OSS 下载并缓存
  - 返回 image/jpeg 流，设置浏览器缓存头
- 响应：
  - 二进制图片数据
- 错误：
  - 404：照片不存在
  - 500：获取缩略图失败

章节来源
- [server/routes/photos.py:90-103](file://server/routes/photos.py#L90-L103)
- [server/routes/photos.py:29-49](file://server/routes/photos.py#L29-L49)

---

### 删除照片
- 方法：DELETE
- URL：/api/photos/{photo_id}
- 路径参数：
  - photo_id: 字符串
- 响应体：
  - data: { deleted: true, ossKeys: [orig_key, thumb_key, cropped_key?] }
  - code: 0 表示成功
- 错误：
  - 404：照片不存在

章节来源
- [server/routes/photos.py:106-111](file://server/routes/photos.py#L106-L111)
- [server/services/photo_service.py:116-135](file://server/services/photo_service.py#L116-L135)

---

### 获取原图直链（签名URL）
- 方法：GET
- URL：/api/photos/{photo_id}/url
- 路径参数：
  - photo_id: 字符串
- 响应体：
  - data: string | null（可访问的签名URL）
  - code: 0 表示成功
- 错误：
  - 404：照片不存在

章节来源
- [server/services/photo_service.py:100-105](file://server/services/photo_service.py#L100-L105)

---

### 获取缩略图直链（签名URL）
- 方法：GET
- URL：/api/photos/{photo_id}/thumb-url
- 路径参数：
  - photo_id: 字符串
- 响应体：
  - data: string | null（可访问的签名URL）
  - code: 0 表示成功
- 错误：
  - 404：照片不存在

章节来源
- [server/services/photo_service.py:108-113](file://server/services/photo_service.py#L108-L113)

---

### 上传头像（带可选裁切框）
- 方法：POST
- URL：/api/photos/avatar
- 请求头：Content-Type: multipart/form-data
- 表单字段：
  - file: File（单张图片）
  - crop_box: JSON 字符串，形如 {"x": number, "y": number, "width": number, "height": number}（可选）
- 响应体：
  - data: { id, url, thumbUrl, croppedUrl?, ... }
  - code: 0 表示成功
- 错误：
  - 400：参数错误
  - 500：服务器内部错误

章节来源
- [server/services/photo_service.py:65-92](file://server/services/photo_service.py#L65-92)
- [server/lib/image_utils.py:66-88](file://server/lib/image_utils.py#L66-88)

注意：当前路由文件中未显式注册 /api/photos/avatar 端点，如需启用请补充对应路由。

## 依赖与关系分析

```mermaid
classDiagram
class PhotoRoute {
+upload()
+photo_info(photo_id)
+photo_full(photo_id)
+photo_thumb(photo_id)
+delete_photo(photo_id)
}
class PhotoService {
+upload_files(files) list
+upload_avatar(file, crop_box) dict
+get_photo(photo_id) dict
+get_full_url(photo_id) str
+get_thumb_url(photo_id) str
+delete_photo(photo_id) dict
}
class ImageUtils {
+compress_image(data, fmt, max_width) bytes
+make_thumbnail(data, size, fmt) bytes
+crop_square(data, box, size, fmt) bytes
+get_size(data) tuple
}
class OSSClient {
+put_object(key, data) str
+get_object(key) bytes
+get_access_url(key, expires) str
+delete_object(key) void
+gen_key(prefix, ext) str
}
class DB {
+db_connection() ctx
+fetch_one(sql, params) dict
}
PhotoRoute --> PhotoService : "调用"
PhotoService --> ImageUtils : "使用"
PhotoService --> OSSClient : "使用"
PhotoService --> DB : "读写"
```

图表来源
- [server/routes/photos.py:14-112](file://server/routes/photos.py#L14-L112)
- [server/services/photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [server/lib/image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [server/lib/oss_client.py:132-163](file://server/lib/oss_client.py#L132-L163)
- [server/services/_db.py:24-52](file://server/services/_db.py#L24-L52)

章节来源
- [server/routes/photos.py:14-112](file://server/routes/photos.py#L14-L112)
- [server/services/photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [server/lib/image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [server/lib/oss_client.py:132-163](file://server/lib/oss_client.py#L132-L163)
- [server/services/_db.py:24-52](file://server/services/_db.py#L24-L52)

## 性能与优化建议
- 图片格式与压缩
  - 统一输出 WebP，原图质量 85%，缩略图质量 75%，头像质量 80%
  - 原图最大宽度 1080px，缩略图/头像边长 400px
  - 使用 Lanczos 重采样提升缩放质量
- 存储策略
  - 优先使用阿里云 OSS，缺失环境配置时自动降级到本地文件系统
  - 本地上传目录 server/static/uploads 由应用直接托管，便于开发调试
- 传输与缓存
  - 原图/缩略图在服务器侧增加本地缓存（有效期 1 天），减少重复 OSS 下载
  - 浏览器侧设置 Cache-Control，提高二次加载速度
- 并发与事务
  - SQLite 使用 WAL 模式提升并发读性能
  - 上传过程使用事务上下文，失败回滚并清理已写入对象，避免孤儿文件
- 体积控制
  - 单请求上限 32MB，防止大文件拖慢服务
  - 可根据业务调整 IMAGE_COMPRESS_THRESHOLD_BYTES 与 IMAGE_MAX_BYTES

章节来源
- [server/lib/image_utils.py:15-21](file://server/lib/image_utils.py#L15-L21)
- [server/lib/image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [server/lib/oss_client.py:30-60](file://server/lib/oss_client.py#L30-L60)
- [server/routes/photos.py:16-19](file://server/routes/photos.py#L16-L19)
- [server/app.py:47-47](file://server/app.py#L47-L47)
- [server/services/_db.py:16-21](file://server/services/_db.py#L16-L21)

## 故障排查指南
- 上传失败
  - 检查是否携带 files 字段且数量不超过 6
  - 查看服务端日志中的异常堆栈，确认存储后端是否正常（OSS 凭据或本地目录权限）
- 图片无法显示
  - 确认 photo_id 是否存在
  - 检查 /api/photos/{id}/full 与 /api/photos/{id}/thumb 的返回状态码
  - 若使用 OSS，验证签名 URL 是否过期
- 本地降级问题
  - 确认 server/static/uploads 目录存在且有写权限
  - 确认 LOCAL_UPLOAD_ROUTE 挂载正确（默认 /static/uploads）
- 数据库异常
  - 检查 SQLite 文件路径与权限
  - 关注事务回滚是否触发（上传失败会回滚并清理已写对象）

章节来源
- [server/routes/photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [server/routes/photos.py:74-87](file://server/routes/photos.py#L74-L87)
- [server/routes/photos.py:90-103](file://server/routes/photos.py#L90-L103)
- [server/lib/oss_client.py:110-124](file://server/lib/oss_client.py#L110-L124)
- [server/services/photo_service.py:55-62](file://server/services/photo_service.py#L55-L62)

## 结论
该照片管理 API 以简洁清晰的 REST 设计实现了图片上传、压缩、缩略图生成、双存储策略与基本管理能力。通过 Pillow 与 OSS 客户端的解耦封装，系统具备良好的可扩展性与容错性。结合本地缓存与浏览器缓存策略，可在移动端场景下获得较好的性能表现。

## 附录：数据模型与配置

### 数据模型（photo 表）
- 字段：
  - id: TEXT 主键
  - oss_key: TEXT 原图存储键
  - thumbnail_key: TEXT 缩略图存储键
  - original_size: INTEGER 原图大小（字节）
  - width: INTEGER 原图宽度
  - height: INTEGER 原图高度
  - is_avatar: INTEGER 是否头像
  - cropped_key: TEXT 裁切头像键（可选）
  - created_at: TEXT 创建时间
  - updated_at: TEXT 更新时间

章节来源
- [server/db/schema.sql:55-67](file://server/db/schema.sql#L55-L67)

### 配置项与环境变量
- 上传限制
  - MAX_UPLOAD_FILES: 6
  - MAX_CONTENT_LENGTH: 32MB
  - ALLOWED_IMAGE_EXT: jpg/jpeg/png/webp/gif/bmp
- 图片阈值
  - IMAGE_COMPRESS_THRESHOLD_BYTES: 1MB
  - IMAGE_MAX_BYTES: 1MB
  - THUMBNAIL_SIZE: 200（配置中定义，实际缩略图生成使用 400）
- 签名 URL 有效期
  - SIGNED_URL_EXPIRES: 3600 秒
- OSS 配置（仅从环境变量读取）
  - OSS_ACCESS_KEY_ID
  - OSS_ACCESS_KEY_SECRET
  - OSS_BUCKET
  - OSS_ENDPOINT
  - OSS_ENABLED: 四项齐全才启用，否则降级本地
- 本地存储
  - UPLOAD_DIR: server/static/uploads
  - LOCAL_UPLOAD_ROUTE: /static/uploads

章节来源
- [server/config.py:36-75](file://server/config.py#L36-L75)
- [server/lib/image_utils.py:15-21](file://server/lib/image_utils.py#L15-L21)