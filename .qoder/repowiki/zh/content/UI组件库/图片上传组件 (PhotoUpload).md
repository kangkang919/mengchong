# 图片上传组件 (PhotoUpload)

<cite>
**本文引用的文件**   
- [photo-upload.js](file://client/js/components/photo-upload.js)
- [api.js](file://client/js/api.js)
- [bird-form.js](file://client/js/pages/bird-form.js)
- [cropper.js](file://client/js/components/cropper.js)
- [components.css](file://client/css/components.css)
- [photos.py](file://server/routes/photos.py)
- [photo_service.py](file://server/services/photo_service.py)
- [image_utils.py](file://server/lib/image_utils.py)
- [oss_client.py](file://server/lib/oss_client.py)
- [config.py](file://server/config.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与体验优化](#性能与体验优化)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：API 与数据格式](#附录api-与数据格式)

## 简介
本文件面向萌宠档案项目的“图片上传”能力，围绕前端 PhotoUpload 组件、头像裁剪 Cropper、后端上传路由与服务层、图片处理工具与存储策略进行系统化说明。内容覆盖：
- 图片选择、预览、压缩与上传的完整流程
- 支持的图片格式、大小限制与质量设置
- 基础使用与自定义配置示例（以代码片段路径替代具体代码）
- 批量上传与删除机制（当前未实现拖拽）
- 进度提示与错误处理
- 缩略图生成与预览
- 文件类型验证与大小检查
- 与后端 API 的集成方式与数据传输格式
- 跨浏览器兼容性与移动端适配方案
- 性能优化与用户体验改进建议

## 项目结构
与图片上传相关的前端与后端关键位置如下：
- 前端组件
  - 批量上传网格：client/js/components/photo-upload.js
  - 头像裁剪弹窗：client/js/components/cropper.js
  - 页面集成示例：client/js/pages/bird-form.js
  - 样式：client/css/components.css
  - 网络请求封装：client/js/api.js
- 后端服务
  - 上传路由：server/routes/photos.py
  - 业务服务：server/services/photo_service.py
  - 图像处理：server/lib/image_utils.py
  - 存储客户端（OSS/本地降级）：server/lib/oss_client.py
  - 全局配置（上传限制、签名有效期等）：server/config.py

```mermaid
graph TB
subgraph "前端"
PU["PhotoUpload 组件<br/>批量上传网格"]
CR["CropperWrap 组件<br/>头像裁剪弹窗"]
BF["BirdForm 页面<br/>集成上传与保存"]
API["API 封装<br/>统一请求/超时/错误"]
CSS["组件样式<br/>上传网格/弹窗/查看器"]
end
subgraph "后端"
RPH["照片路由 /api/photos/*"]
SVC["照片服务 upload_files/get/delete"]
IMG["图像处理 compress/thumbnail/crop"]
OSS["OSS 客户端<br/>本地/OSS 双后端"]
CFG["配置 MAX_UPLOAD_FILES/SIGNED_URL_EXPIRES 等"]
end
PU --> API
CR --> BF
PU --> BF
API --> RPH
RPH --> SVC
SVC --> IMG
SVC --> OSS
RPH --> CFG
PU -.-> CSS
CR -.-> CSS
```

图表来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [cropper.js:1-73](file://client/js/components/cropper.js#L1-L73)
- [bird-form.js:1-444](file://client/js/pages/bird-form.js#L1-L444)
- [api.js:1-73](file://client/js/api.js#L1-L73)
- [components.css:96-112](file://client/css/components.css#L96-L112)
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)
- [config.py:36-47](file://server/config.py#L36-L47)

章节来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [bird-form.js:183-186](file://client/js/pages/bird-form.js#L183-L186)
- [components.css:96-112](file://client/css/components.css#L96-L112)
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)
- [config.py:36-47](file://server/config.py#L36-L47)

## 核心组件
- PhotoUpload 组件
  - 职责：提供最多 6 张的批量上传网格；渲染已上传缩略图；支持删除；触发上传并回调新 ID 列表。
  - 输入选项：existing（已有 photoId 列表）、onUploaded（上传成功回调）、single（是否单张模式，当前用于区分头像场景）。
  - 输出对象：el（挂载节点）、getIds（获取当前所有 photoId）、clear（清空内部状态）。
  - 交互：点击“+”打开系统文件选择器；支持多选；上传中显示文本提示；成功后刷新网格并回调。
- CropperWrap 组件
  - 职责：异步加载 Cropper.js，弹出正方形裁切窗口，返回裁剪后的 Blob、dataUrl 与原图坐标裁剪框。
  - 适用场景：头像上传前在客户端进行正方形裁切与预览。
- BirdForm 页面
  - 职责：集成头像上传（Cropper）、画廊上传（PhotoUpload），并在保存时提交 avatarPhotoId 与 galleryPhotoIds。

章节来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [cropper.js:1-73](file://client/js/components/cropper.js#L1-L73)
- [bird-form.js:141-151](file://client/js/pages/bird-form.js#L141-L151)
- [bird-form.js:183-186](file://client/js/pages/bird-form.js#L183-L186)
- [bird-form.js:227-237](file://client/js/pages/bird-form.js#L227-L237)

## 架构总览
从用户操作到数据落库的关键链路如下：

```mermaid
sequenceDiagram
participant U as "用户"
participant PU as "PhotoUpload 组件"
participant API as "API 封装"
participant R as "后端路由 /api/photos/upload"
participant S as "照片服务 upload_files"
participant I as "图像处理 compress/make_thumbnail"
participant O as "OSS 客户端 put_object"
participant DB as "数据库(写入 photo)"
U->>PU : 选择多张图片
PU->>PU : 限制数量 ≤6
PU->>API : POST /photos/upload (FormData, files[])
API-->>R : fetch 请求(含超时/离线检测)
R->>S : 调用 upload_files(files)
loop 逐文件处理
S->>I : compress_image(raw)
S->>I : make_thumbnail(raw)
S->>O : put_object(orig_key, compressed)
S->>O : put_object(thumb_key, thumb)
S->>DB : INSERT INTO photo(...)
end
S-->>R : 返回 [{id,url,thumbUrl,...}]
R-->>API : JSON {code : 0,data : [...]}
API-->>PU : data
PU->>PU : 更新网格/回调 onUploaded
PU-->>U : 显示“上传成功”
```

图表来源
- [photo-upload.js:51-73](file://client/js/components/photo-upload.js#L51-L73)
- [api.js:25-58](file://client/js/api.js#L25-L58)
- [photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)

## 详细组件分析

### PhotoUpload 组件
- 功能要点
  - 最大上传数量：6 张（常量 MAX）。
  - 已上传项：通过缩略图接口展示，并提供删除按钮，删除后触发 onUploaded 回调。
  - 新增入口：隐藏 input[type=file]，accept="image/*"，multiple=true。
  - 上传流程：将选中的文件追加到 FormData 字段 files[]，POST 至 /photos/upload，等待响应后将返回的 id 加入 ids 列表，重新渲染并回调。
  - 进度提示：上传期间显示“上传中…”文本；失败时隐藏提示并 toast 错误信息。
- 数据结构
  - 内部 ids：string[]，维护当前已上传的 photoId 列表。
  - 对外方法：getIds() 返回 ids 副本；clear() 清空 ids 并重新渲染。
- 事件与回调
  - change：选择文件后触发。
  - click(.pu-del)：删除某项后触发。
  - onUploaded(allIds)：由调用方传入，用于同步父级状态。

```mermaid
flowchart TD
Start(["进入 render"]) --> RenderExisting["遍历 ids 渲染缩略图与删除按钮"]
RenderExisting --> CheckLimit{"ids.length < MAX ?"}
CheckLimit --> |是| AddButton["创建 + 按钮与隐藏 input[file multiple]"]
CheckLimit --> |否| End(["结束"])
AddButton --> BindChange["绑定 input.change"]
BindChange --> BuildFD["构建 FormData(files[])"]
BuildFD --> PostReq["POST /photos/upload"]
PostReq --> RespOK{"响应成功?"}
RespOK --> |是| UpdateIDs["合并返回的 id 列表"]
UpdateIDs --> ReRender["重新渲染网格"]
ReRender --> Callback["调用 onUploaded(ids)"]
Callback --> End
RespOK --> |否| ShowErr["隐藏进度并 toast 错误"]
ShowErr --> End
```

图表来源
- [photo-upload.js:23-75](file://client/js/components/photo-upload.js#L23-L75)

章节来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [components.css:96-112](file://client/css/components.css#L96-L112)

### CropperWrap 组件（头像裁剪）
- 功能要点
  - 懒加载 Cropper.js 资源，避免首屏阻塞。
  - 打开模态窗口，展示原图，允许 1:1 正方形裁剪。
  - 确认裁剪后，生成 400x400 的 PNG Blob，同时记录原图坐标系下的裁剪框 box。
  - 返回 Promise<{blob, dataUrl, box}>，供上层决定后续上传策略。
- 使用场景
  - 头像上传：先裁剪再上传，确保头像为正方形且尺寸合适。

```mermaid
sequenceDiagram
participant U as "用户"
participant BF as "BirdForm 页面"
participant CR as "CropperWrap"
participant DOM as "DOM/Cropper"
U->>BF : 点击头像区域
BF->>CR : open(file)
CR->>CR : 动态加载 cropperjs 资源
CR->>DOM : 初始化 Cropper(1 : 1)
U->>DOM : 调整裁剪框
U->>CR : 点击“确认裁剪”
CR->>DOM : getCroppedCanvas(400x400)
CR-->>BF : {blob, dataUrl, box}
```

图表来源
- [cropper.js:30-67](file://client/js/components/cropper.js#L30-L67)
- [bird-form.js:143-151](file://client/js/pages/bird-form.js#L143-L151)

章节来源
- [cropper.js:1-73](file://client/js/components/cropper.js#L1-L73)
- [bird-form.js:141-151](file://client/js/pages/bird-form.js#L141-L151)

### 后端上传路由与服务
- 路由 /api/photos/upload
  - 接收 files[]，校验数量上限（≤6），调用服务层处理。
  - 异常时返回统一错误响应。
- 服务 upload_files
  - 对每个文件：读取原始字节 → 压缩原图（WebP，最大宽度 1080px，质量 85%）→ 生成缩略图（WebP，400x400，质量 75%）→ 写存储（OSS 或本地）→ 落库 photo 表 → 组装视图（包含 url、thumbUrl）。
  - 事务性保障：若任意步骤失败，回滚已写入的存储对象，避免孤儿文件。
- 图片处理 image_utils
  - compress_image：限制最大宽度，转 WebP，method=6。
  - make_thumbnail：居中裁剪为正方形，缩放至指定尺寸，转 WebP。
  - crop_square：按前端传来的 box 裁剪并输出正方形头像。
  - get_size：读取处理后图像的宽高。
- 存储 oss_client
  - 自动判断是否启用 OSS；未启用则降级为本地文件系统。
  - 提供 put/get/get_url/delete/gen_key/is_oss_ref 等通用接口。

```mermaid
classDiagram
class PhotosRoute {
+upload()
+photo_info()
+photo_full()
+photo_thumb()
+delete_photo()
}
class PhotoService {
+upload_files(files) dict[]
+upload_avatar(file, crop_box) dict
+get_photo(id) dict?
+delete_photo(id) dict
}
class ImageUtils {
+compress_image(data, fmt, max_width) bytes
+make_thumbnail(data, size, fmt) bytes
+crop_square(data, box, size, fmt) bytes
+get_size(data) tuple
}
class OssClient {
+put_object(key, data) string
+get_object(key) bytes
+get_access_url(key, expires) string
+delete_object(key) void
+gen_key(prefix, ext) string
}
PhotosRoute --> PhotoService : "调用"
PhotoService --> ImageUtils : "使用"
PhotoService --> OssClient : "持久化"
```

图表来源
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:42-93](file://server/lib/image_utils.py#L42-L93)
- [oss_client.py:132-163](file://server/lib/oss_client.py#L132-L163)

章节来源
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)

### 页面集成示例（BirdForm）
- 头像上传
  - 点击头像区域触发 Cropper 弹窗，确认后得到 blob 与裁剪框，随后作为普通文件上传至 /photos/upload，并将返回的 photo.id 保存到 avatarPhotoId。
- 画廊上传
  - 使用 PhotoUpload.create({ existing, onUploaded }) 挂载到页面，上传成功后更新 galleryPhotoIds。
- 保存逻辑
  - 提交表单时将 avatarPhotoId 与 galleryPhotoIds 一并提交给后端。

章节来源
- [bird-form.js:141-151](file://client/js/pages/bird-form.js#L141-L151)
- [bird-form.js:183-186](file://client/js/pages/bird-form.js#L183-L186)
- [bird-form.js:227-237](file://client/js/pages/bird-form.js#L227-L237)
- [bird-form.js:238-268](file://client/js/pages/bird-form.js#L238-L268)

## 依赖关系分析
- 前端耦合
  - PhotoUpload 依赖 API 封装进行网络请求，依赖 window.toast 进行反馈。
  - CropperWrap 依赖 Modal 组件与 Cropper.js 第三方库。
  - BirdForm 组合上述两个组件，负责业务上下文的状态管理。
- 后端耦合
  - 路由层仅做参数校验与转发，核心逻辑集中在服务层。
  - 服务层依赖图像处理与存储抽象，屏蔽 OSS/本地差异。
  - 配置集中管理上传限制与签名 URL 有效期。

```mermaid
graph LR
PU["photo-upload.js"] --> API["api.js"]
PU --> CSS["components.css"]
CR["cropper.js"] --> MODAL["modal.js(外部)"]
CR --> CDN["Cropper.js(CDN)"]
BF["bird-form.js"] --> PU
BF --> CR
R["routes/photos.py"] --> S["services/photo_service.py"]
S --> I["lib/image_utils.py"]
S --> O["lib/oss_client.py"]
R --> C["config.py"]
```

图表来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [api.js:1-73](file://client/js/api.js#L1-L73)
- [components.css:96-112](file://client/css/components.css#L96-L112)
- [cropper.js:1-73](file://client/js/components/cropper.js#L1-L73)
- [bird-form.js:1-444](file://client/js/pages/bird-form.js#L1-444)
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)
- [config.py:36-47](file://server/config.py#L36-L47)

章节来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [api.js:1-73](file://client/js/api.js#L1-L73)
- [bird-form.js:1-444](file://client/js/pages/bird-form.js#L1-444)
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)
- [config.py:36-47](file://server/config.py#L36-L47)

## 性能与体验优化
- 传输与存储
  - 统一转为 WebP，显著减小体积；原图最大宽度 1080px，缩略图 400x400，兼顾清晰度与带宽。
  - 服务端对 full/thumb 接口增加本地缓存（一天过期），降低重复下载开销。
- 前端体验
  - 上传中显示“上传中…”文本提示；失败时给出明确错误消息。
  - 头像裁剪弹窗懒加载 Cropper.js，减少首屏资源压力。
- 兼容性
  - 使用 accept="image/*" 与 multiple 提升移动端选择体验。
  - 对于不支持 WebP 的旧浏览器，后端仍会生成缩略图与访问链接，但建议在前端也做好降级提示。
- 可扩展点
  - 可引入真实进度条（XMLHttpRequest.upload.onprogress 或 fetch 流式监听）替代文本提示。
  - 可增加拖拽上传与粘贴上传以提升效率。
  - 可在前端增加文件大小预检与格式白名单校验，减少无效请求。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见问题
  - 无网络连接：API 封装检测到 navigator.onLine=false 时抛出 offline 标记的错误，组件捕获后 toast “无网络连接”。
  - 请求超时：默认 15s 超时，组件捕获后 toast “请求超时”。
  - 上传数量超限：后端校验单次最多 6 张，超出返回 400 错误。
  - 图片不存在：full/thumb 接口找不到记录时返回 not_found。
- 定位建议
  - 检查浏览器控制台的网络面板，确认请求路径、载荷与响应码。
  - 检查后端日志，确认上传是否进入服务层以及存储是否成功。
  - 确认 OSS 环境变量是否齐全，否则会自动降级本地存储。

章节来源
- [api.js:25-58](file://client/js/api.js#L25-L58)
- [photo-upload.js:69-72](file://client/js/components/photo-upload.js#L69-L72)
- [photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [photos.py:66-87](file://server/routes/photos.py#L66-L87)
- [photos.py:90-103](file://server/routes/photos.py#L90-L103)
- [config.py:36-47](file://server/config.py#L36-L47)

## 结论
PhotoUpload 组件与 CropperWrap 共同构成了萌宠档案的图片上传能力闭环：前端负责选择、裁剪与批量上传，后端负责压缩、缩略图生成、存储与落库。整体设计简洁清晰，具备良好扩展性。建议在现有基础上补充拖拽上传、真实进度条与更严格的前端校验，进一步提升用户体验与健壮性。

[本节为总结性内容，不直接分析具体文件]

## 附录：API 与数据格式

- 上传接口
  - 方法：POST
  - 路径：/api/photos/upload
  - Content-Type：multipart/form-data
  - 字段：files[]（多个图片文件）
  - 限制：单次最多 6 张
  - 成功响应：{ code: 0, data: [{ id, url, thumbUrl, ... }] }
  - 失败响应：{ code: 非0, message: "..." }

- 图片信息接口
  - GET /api/photos/{photo_id}
  - 返回照片元数据（包含 url、thumbUrl 等）

- 原图与缩略图
  - GET /api/photos/{photo_id}/full
  - GET /api/photos/{photo_id}/thumb
  - 返回二进制图片数据，附带缓存头

- 删除接口
  - DELETE /api/photos/{photo_id}
  - 返回删除结果

- 配置与限制
  - 最大上传数量：MAX_UPLOAD_FILES = 6
  - 单请求大小上限：MAX_CONTENT_LENGTH = 32MB
  - 允许的图片扩展名：.jpg/.jpeg/.png/.webp/.gif/.bmp
  - 签名 URL 有效期：SIGNED_URL_EXPIRES = 3600 秒

章节来源
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [config.py:36-47](file://server/config.py#L36-L47)