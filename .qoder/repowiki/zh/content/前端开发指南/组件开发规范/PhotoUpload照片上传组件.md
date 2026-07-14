# PhotoUpload照片上传组件

<cite>
**本文引用的文件列表**
- [photo-upload.js](file://client/js/components/photo-upload.js)
- [cropper.js](file://client/js/components/cropper.js)
- [app.js](file://client/js/app.js)
- [photos.py](file://server/routes/photos.py)
- [photo_service.py](file://server/services/photo_service.py)
- [image_utils.py](file://server/lib/image_utils.py)
- [oss_client.py](file://server/lib/oss_client.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
PhotoUpload 是一个面向移动端优化的前端照片上传组件，支持批量选择、缩略图预览、上传进度提示与失败反馈；配合后端图片处理服务完成格式统一（WebP）、尺寸限制与压缩、缩略图生成、存储与数据库落盘。同时提供头像裁切能力（CropperWrap），用于头像场景的方形裁剪与上传。

本组件当前实现：
- 多文件选择与批量上传（单次最多 6 张）
- 上传中状态提示与成功/失败反馈
- 缩略图展示与删除
- 头像裁切弹窗（CropperWrap）
- 服务端图片压缩、缩略图生成、OSS/本地双写与缓存

未在当前代码中实现的特性（可作为后续扩展方向）：
- 拖拽上传、粘贴上传
- 断点续传
- 细粒度队列管理与并发控制
- 客户端侧图片压缩与格式校验

## 项目结构
与 PhotoUpload 相关的核心文件分布如下：
- 前端组件
  - client/js/components/photo-upload.js：批量上传网格、选择、上传、进度与反馈
  - client/js/components/cropper.js：头像裁切弹窗封装
  - client/js/app.js：全局 Toast、网络监听等基础能力
- 后端接口与服务
  - server/routes/photos.py：上传、信息、原图、缩略图、删除路由
  - server/services/photo_service.py：上传编排、存储写入、数据库落盘、URL 生成
  - server/lib/image_utils.py：图片压缩、缩略图、头像裁切工具
  - server/lib/oss_client.py：对象存储抽象（OSS/本地降级）

```mermaid
graph TB
subgraph "前端"
PU["photo-upload.js"]
CR["cropper.js"]
APP["app.js"]
end
subgraph "后端"
RPH["routes/photos.py"]
SVC["services/photo_service.py"]
IMG["lib/image_utils.py"]
OSS["lib/oss_client.py"]
end
PU --> RPH
CR --> PU
APP --> PU
RPH --> SVC
SVC --> IMG
SVC --> OSS
```

图表来源
- [photo-upload.js:1-81](file://client/js/components/photo-upload.js#L1-L81)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [app.js:1-210](file://client/js/app.js#L1-L210)
- [photos.py:1-112](file://server/routes/photos.py#L1-L112)
- [photo_service.py:1-148](file://server/services/photo_service.py#L1-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)

章节来源
- [photo-upload.js:1-81](file://client/js/components/photo-upload.js#L1-L81)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [app.js:1-210](file://client/js/app.js#L1-L210)
- [photos.py:1-112](file://server/routes/photos.py#L1-L112)
- [photo_service.py:1-148](file://server/services/photo_service.py#L1-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)

## 核心组件
- 批量上传组件（PhotoUpload）
  - 功能要点
    - 已上传项以缩略图形式展示，支持删除并回调 onUploaded
    - 点击添加按钮触发系统文件选择器，支持多选
    - 自动限制本次可选数量（剩余配额 = MAX - 已有数量）
    - 上传时显示“上传中…”提示，成功后刷新视图并回调
    - 失败时通过全局 toast 提示错误信息（含离线提示）
  - 关键配置
    - existing：已有 photoId 列表
    - onUploaded：上传完成后回调，传入当前所有 photoId 列表
    - single：是否单张模式（当前组件主要用于画廊，头像使用 CropperWrap）
  - 返回 API
    - el：组件根节点
    - getIds：获取当前所有 photoId
    - clear：清空内部状态并重绘

- 头像裁切组件（CropperWrap）
  - 功能要点
    - 动态加载 Cropper.js 资源
    - 打开模态框，支持正方形裁剪与确认/取消
    - 返回裁剪后的 Blob、dataUrl 以及裁剪框坐标（供后端二次裁切）

- 全局能力（app.js）
  - toast：统一的轻提示
  - 网络状态监听：在线/离线事件提示

章节来源
- [photo-upload.js:1-81](file://client/js/components/photo-upload.js#L1-L81)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [app.js:1-210](file://client/js/app.js#L1-L210)

## 架构总览
从用户操作到数据落盘的端到端流程如下：

```mermaid
sequenceDiagram
participant U as "用户"
participant PU as "PhotoUpload(前端)"
participant API as "API.post(前端)"
participant R as "路由 /api/photos/upload"
participant S as "photo_service.upload_files"
participant I as "image_utils(压缩/缩略图)"
participant O as "oss_client(存储)"
participant DB as "SQLite(photo表)"
U->>PU : 选择文件(≤6张)
PU->>PU : 计算剩余配额并截取
PU->>API : POST /photos/upload (FormData, files[])
API-->>R : 转发请求
R->>S : 调用 upload_files(files)
loop 逐文件处理
S->>I : compress_image(raw)
S->>I : make_thumbnail(raw)
S->>O : put_object(orig_key, compressed)
S->>O : put_object(thumb_key, thumb)
S->>DB : INSERT photo(记录元数据)
end
S-->>R : 返回结果列表
R-->>API : 响应 {id,...}
API-->>PU : 返回结果
PU->>PU : 更新视图/回调 onUploaded
PU->>U : toast("上传成功")
```

图表来源
- [photo-upload.js:51-73](file://client/js/components/photo-upload.js#L51-L73)
- [photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)

## 详细组件分析

### 前端：PhotoUpload 组件
- 交互流程
  - 渲染已上传缩略图与删除按钮
  - 当未满上限时渲染“添加”按钮，隐藏原生 input[type=file]，支持 multiple
  - change 事件：读取 files，按剩余配额截断，构造 FormData，POST 到 /photos/upload
  - 成功：追加 id 列表，重绘，回调 onUploaded，toast 成功
  - 失败：隐藏进度提示，toast 错误（区分 offline）
- 状态管理
  - ids：当前已上传的 photoId 列表
  - 上传中：显示“上传中…”文本
  - 成功/失败：通过 toast 反馈
- 预览与编辑集成
  - 缩略图通过 /api/photos/{id}/thumb 获取
  - 头像场景使用 CropperWrap 进行裁切，再交由后端处理

```mermaid
flowchart TD
Start(["开始"]) --> Render["渲染已上传项与添加按钮"]
Render --> Change{"选择文件?"}
Change --> |否| End(["结束"])
Change --> |是| Limit["按剩余配额截取文件"]
Limit --> BuildFD["构建 FormData(files[])"]
BuildFD --> ShowProgress["显示上传中…"]
ShowProgress --> Post["POST /photos/upload"]
Post --> Resp{"响应成功?"}
Resp --> |是| Update["追加id/重绘/回调onUploaded"]
Update --> ToastOk["toast('上传成功')"]
ToastOk --> End
Resp --> |否| HideProg["隐藏进度提示"]
HideProg --> ToastErr["toast(错误信息)"]
ToastErr --> End
```

图表来源
- [photo-upload.js:23-75](file://client/js/components/photo-upload.js#L23-L75)

章节来源
- [photo-upload.js:1-81](file://client/js/components/photo-upload.js#L1-L81)

### 前端：CropperWrap 头像裁切
- 功能要点
  - 懒加载 Cropper.js 资源
  - 打开模态框，设置 aspectRatio=1，viewMode=1，autoCropArea=0.9
  - 确认时输出 400x400 的 Blob 与 dataUrl，并返回裁剪框坐标（原图坐标系）
- 与 PhotoUpload 的关系
  - 头像场景可先由 CropperWrap 裁切，再将裁剪结果提交至后端（或结合现有上传流程）

```mermaid
classDiagram
class CropperWrap {
+open(file) Promise~{blob,dataUrl,box}|null~
}
class Modal {
+custom(node, options)
+close()
}
CropperWrap --> Modal : "使用"
```

图表来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)

章节来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)

### 后端：上传路由与图片服务
- 路由层（photos.py）
  - POST /photos/upload：接收 files[]，限制单次最多 6 张，调用 photo_service.upload_files
  - GET /<id>/full：返回原图（带本地缓存与浏览器缓存头）
  - GET /<id>/thumb：返回缩略图（带本地缓存与浏览器缓存头）
  - DELETE /<id>：删除照片及关联
- 服务层（photo_service.py）
  - upload_files：对每个文件执行压缩、生成缩略图、写入存储、落库；异常时回滚已写入的对象
  - upload_avatar：支持额外裁切头像（正方形 400x400）
  - _photo_view：为每条记录附加 url/thumbUrl/croppedUrl（签名 URL）
- 图片处理（image_utils.py）
  - compress_image：最大宽度 1080px，质量 85%，输出 WebP
  - make_thumbnail：居中裁剪为正方形，缩放至 400x400，质量 75%，输出 WebP
  - crop_square：按前端传入 box 裁切后再次居中裁剪为正方形，输出 400x400，质量 80%
  - get_size：读取处理后图片尺寸
- 存储抽象（oss_client.py）
  - 根据环境变量启用 OSS，否则降级为本地文件系统
  - 提供 put/get/delete/get_url/gen_key/is_oss_ref 等统一接口

```mermaid
classDiagram
class PhotosRoute {
+upload()
+photo_info(id)
+photo_full(id)
+photo_thumb(id)
+delete_photo(id)
}
class PhotoService {
+upload_files(files) list
+upload_avatar(file, crop_box) dict
+get_photo(id) dict
+get_full_url(id) string
+get_thumb_url(id) string
+delete_photo(id) dict
}
class ImageUtils {
+compress_image(data) bytes
+make_thumbnail(data) bytes
+crop_square(data, box) bytes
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
PhotoService --> OssClient : "使用"
```

图表来源
- [photos.py:52-112](file://server/routes/photos.py#L52-L112)
- [photo_service.py:22-148](file://server/services/photo_service.py#L22-L148)
- [image_utils.py:42-98](file://server/lib/image_utils.py#L42-L98)
- [oss_client.py:132-163](file://server/lib/oss_client.py#L132-L163)

章节来源
- [photos.py:1-112](file://server/routes/photos.py#L1-L112)
- [photo_service.py:1-148](file://server/services/photo_service.py#L1-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)

## 依赖关系分析
- 前端依赖
  - PhotoUpload 依赖 window.API 发起 HTTP 请求，依赖 window.toast 做提示
  - CropperWrap 依赖外部 Cropper.js 资源与 Modal 组件
- 后端依赖
  - routes 依赖 services 与 lib 工具
  - services 依赖 image_utils 与 oss_client
  - oss_client 根据配置在 OSS 与本地之间切换

```mermaid
graph LR
PU["photo-upload.js"] --> API["window.API"]
PU --> TOAST["window.toast(app.js)"]
CR["cropper.js"] --> MODAL["Modal(外部)"]
CR --> CROPPERJS["Cropper.js(CDN)"]
R["routes/photos.py"] --> SVC["services/photo_service.py"]
SVC --> IMG["lib/image_utils.py"]
SVC --> OSS["lib/oss_client.py"]
```

图表来源
- [photo-upload.js:51-73](file://client/js/components/photo-upload.js#L51-L73)
- [app.js:24-37](file://client/js/app.js#L24-L37)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [photo_service.py:22-62](file://server/services/photo_service.py#L22-L62)
- [image_utils.py:42-63](file://server/lib/image_utils.py#L42-L63)
- [oss_client.py:132-147](file://server/lib/oss_client.py#L132-L147)

章节来源
- [photo-upload.js:1-81](file://client/js/components/photo-upload.js#L1-L81)
- [app.js:1-210](file://client/js/app.js#L1-L210)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photos.py:1-112](file://server/routes/photos.py#L1-L112)
- [photo_service.py:1-148](file://server/services/photo_service.py#L1-L148)
- [image_utils.py:1-98](file://server/lib/image_utils.py#L1-L98)
- [oss_client.py:1-163](file://server/lib/oss_client.py#L1-L163)

## 性能考量
- 前端
  - 批量上传一次性发送 FormData，减少往返次数
  - 仅显示“上传中…”文本，避免复杂进度条带来的开销
  - 缩略图通过服务端统一接口获取，利于缓存命中
- 后端
  - 图片统一转 WebP，显著减小体积
  - 原图最大宽度限制 1080px，避免超大图传输与处理
  - 缩略图 400x400 正方形，适合列表与卡片展示
  - 本地缓存目录缓存 OSS 内容，降低重复下载成本
  - 浏览器缓存头（Cache-Control）提升静态资源命中率
- 存储
  - OSS 优先，不可用时自动降级本地存储，保证可用性

[本节为通用性能建议，不直接分析具体文件]

## 故障排查指南
- 无网络连接
  - 现象：toast 提示“无网络连接”，上传中断
  - 定位：前端捕获 err.offline 分支
  - 解决：恢复网络后重试
- 上传失败
  - 现象：toast 提示“上传失败”或后端错误消息
  - 定位：检查后端路由与服务层异常返回
  - 解决：查看服务端日志，确认存储可用性与权限
- 图片无法显示
  - 现象：缩略图/原图 404 或空白
  - 定位：检查 /api/photos/{id}/thumb 与 /api/photos/{id}/full 返回
  - 解决：确认 OSS/本地路径存在，检查缓存目录与浏览器缓存
- 裁切弹窗无法打开
  - 现象：Cropper.js 加载失败或弹窗不出现
  - 定位：检查 CDN 资源加载与 Modal 初始化
  - 解决：确保网络可达，检查控制台错误

章节来源
- [photo-upload.js:69-72](file://client/js/components/photo-upload.js#L69-L72)
- [app.js:24-37](file://client/js/app.js#L24-L37)
- [photos.py:52-63](file://server/routes/photos.py#L52-L63)
- [photos.py:74-103](file://server/routes/photos.py#L74-L103)
- [cropper.js:18-22](file://client/js/components/cropper.js#L18-L22)

## 结论
PhotoUpload 组件在前端实现了简洁可靠的批量上传体验，配合后端强大的图片处理能力，形成完整的上传链路。当前版本聚焦于稳定与易用性，后续可在以下方面增强：
- 增加拖拽上传与粘贴上传以提升便捷性
- 引入客户端图片压缩与格式校验，进一步降低带宽压力
- 完善队列管理与并发控制，支持更复杂的上传场景
- 探索断点续传方案，提升大文件上传稳定性

[本节为总结性内容，不直接分析具体文件]

## 附录

### 配置选项与自定义扩展
- 前端组件参数
  - existing：string[]，初始已上传的 photoId 列表
  - onUploaded：function(allIds)，上传完成回调
  - single：boolean，是否单张模式（当前组件主要作为画廊）
- 后端图片处理参数（可通过 image_utils 常量调整）
  - 原图：最大宽度 1080px，质量 85%，WebP
  - 缩略图：400x400 正方形，质量 75%，WebP
  - 头像：400x400 正方形，质量 80%，WebP
- 存储策略
  - 若启用 OSS，则使用云端存储；否则降级为本地文件系统
  - 本地缓存目录用于缓存 OSS 内容，有效期 1 天

章节来源
- [photo-upload.js:8-21](file://client/js/components/photo-upload.js#L8-L21)
- [image_utils.py:15-21](file://server/lib/image_utils.py#L15-L21)
- [oss_client.py:110-124](file://server/lib/oss_client.py#L110-L124)