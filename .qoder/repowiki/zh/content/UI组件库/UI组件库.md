# UI组件库

<cite>
**本文引用的文件**   
- [card.js](file://client/js/components/card.js)
- [modal.js](file://client/js/components/modal.js)
- [cropper.js](file://client/js/components/cropper.js)
- [photo-upload.js](file://client/js/components/photo-upload.js)
- [tag-input.js](file://client/js/components/tag-input.js)
- [report.js](file://client/js/components/report.js)
- [state-view.js](file://client/js/components/state-view.js)
- [components.css](file://client/css/components.css)
- [variables.css](file://client/css/variables.css)
- [base.css](file://client/css/base.css)
- [api.js](file://client/js/api.js)
- [home.js](file://client/js/pages/home.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [组件详细分析](#组件详细分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可访问性](#性能与可访问性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：使用示例与集成要点](#附录使用示例与集成要点)

## 简介
本UI组件库面向“萌宠档案”前端应用，提供一套可复用的原生JS组件与配套样式。组件覆盖卡片展示、弹窗确认、图片裁剪、照片上传、标签选择、成长报告导出以及通用五态视图等高频场景。所有组件遵循统一的设计系统（变量体系、层级、圆角、阴影、动效），并内置无障碍基础支持（如aria-label）与响应式适配。

## 项目结构
- 组件脚本位于 client/js/components，每个文件对应一个独立模块，通过 window 全局暴露 API。
- 样式集中在 client/css/components.css，主题变量在 client/css/variables.css，基础布局与动画在 client/css/base.css。
- 页面层（pages）组合使用这些组件完成业务页面渲染。

```mermaid
graph TB
subgraph "组件脚本"
Card["Card<br/>card.js"]
Modal["Modal<br/>modal.js"]
CropperWrap["CropperWrap<br/>cropper.js"]
PhotoUpload["PhotoUpload<br/>photo-upload.js"]
TagInput["TagInput<br/>tag-input.js"]
Report["Report<br/>report.js"]
StateView["StateView<br/>state-view.js"]
end
subgraph "样式"
CSSComp["components.css"]
CSSVar["variables.css"]
CSSBase["base.css"]
end
subgraph "页面"
Home["HomePage<br/>home.js"]
end
Home --> Card
Home --> StateView
PhotoUpload --> Modal
CropperWrap --> Modal
Report --> Modal
Card --> CSSComp
Modal --> CSSComp
CropperWrap --> CSSComp
PhotoUpload --> CSSComp
TagInput --> CSSComp
Report --> CSSComp
StateView --> CSSComp
CSSComp --> CSSVar
CSSComp --> CSSBase
```

图表来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-200](file://client/css/base.css#L1-L200)
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)

章节来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-200](file://client/css/base.css#L1-L200)
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)

## 核心组件
- Card：鸟只卡、知识卡、配对卡、阶段时间线项的渲染器，负责数据到DOM的映射与点击回调。
- Modal：底部弹出/居中弹窗，提供确认框与自定义内容弹层，管理遮罩与过渡。
- CropperWrap：头像裁剪封装，按需加载Cropper.js，返回Blob与裁剪框信息。
- PhotoUpload：批量上传网格（最多6张），含删除、进度提示与上传回调。
- TagInput：标签选择器，支持多选/单选、新建标签、长度限制与变更回调。
- Report：成长报告生成与预览，离屏渲染+html2canvas导出PNG，支持分享/保存。
- StateView：五态视图（加载中/骨架屏/空状态/错误/无网络），统一占位体验。

章节来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)

## 架构总览
组件之间通过事件回调与API进行松耦合协作；样式由统一的CSS变量驱动，保证主题一致性。

```mermaid
sequenceDiagram
participant Page as "页面(Home)"
participant Card as "Card"
participant Modal as "Modal"
participant Upload as "PhotoUpload"
participant Cropper as "CropperWrap"
participant API as "API"
Page->>Card : 渲染列表/详情卡片
Card-->>Page : onClick(bird/kb/pair)
Page->>Modal : confirm({title,message,...})
Modal-->>Page : Promise<boolean>
Page->>Upload : create({existing,onUploaded,...})
Upload->>API : POST /photos/upload(FormData)
API-->>Upload : photoId[]
Upload-->>Page : onUploaded(ids)
Page->>Cropper : open(file)
Cropper->>Modal : custom(node,{center : true})
Cropper-->>Page : {blob,dataUrl,box}
```

图表来源
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [api.js:1-73](file://client/js/api.js#L1-L73)

## 组件详细分析

### Card 组件
- 视觉外观
  - 磨砂白底卡片，带圆角与柔和阴影，hover有轻微上浮与阴影加深，active缩放反馈。
  - 鸟只卡包含头像、名称、性别/品种/状态标签与右侧箭头；知识卡显示标题、分类与日期；配对卡展示双头像与繁殖统计；阶段项以彩色徽章+日期+可选内容的形式呈现。
- 行为模式
  - birdCard/knowledgeCard/pairCard 接收数据对象与onClick回调，返回可插入DOM的节点。
  - stageItem 根据阶段类型映射颜色类名与圆点色，并提供编辑/删除按钮（需上层绑定交互）。
- 用户交互
  - 点击卡片触发回调；阶段项内操作按钮可通过事件委托或子元素监听实现。
- 属性配置
  - 输入参数为数据模型与回调函数，无额外配置项。
- 事件处理
  - 通过传入的onClick将点击事件上抛至页面层处理。
- 插槽机制
  - 未提供插槽；如需扩展可在外层包裹容器或使用stageItem的内容字段。
- 响应式设计
  - 基于flex布局自适应宽度，移动端紧凑排列，桌面端保持间距。
- 无障碍访问
  - 头像img设置alt为空避免重复朗读；阶段项编辑/删除按钮提供aria-label。
- 状态管理与动画
  - 无内部状态；父级控制显隐与入场动画（如首页列表的fadeIn延迟）。
- 样式定制与主题
  - 完全依赖CSS变量与语义化类名，可通过覆盖变量或类名实现主题切换。
- 跨浏览器兼容性与性能
  - 使用标准DOM API与CSS backdrop-filter，现代浏览器良好支持；大量卡片渲染时建议配合虚拟滚动或分页。

```mermaid
classDiagram
class Card {
+birdCard(bird, onClick)
+knowledgeCard(kb, onClick)
+pairCard(pair, onClick)
+stageItem(stage, tagName)
+esc(s) string
+STATUS_LABEL object
+SEX_LABEL object
}
```

图表来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)

章节来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)

### Modal 组件
- 视觉外观
  - 半透明遮罩+磨砂白底面板，默认从底部滑入，支持center居中模式。
- 行为模式
  - confirm(opts) 返回Promise，resolve(true/false)表示确认/取消；custom(node,{center})用于任意内容弹层。
- 用户交互
  - 点击遮罩关闭；按钮分别触发onConfirm/onCancel回调。
- 属性配置
  - title/message/confirmText/cancelText/danger/center/onConfirm/onCancel。
- 事件处理
  - 内部绑定click事件，关闭后移除DOM节点。
- 插槽机制
  - custom方法接受任意DOM节点作为内容区，相当于插槽。
- 响应式设计
  - 最大宽度限制，移动端全屏宽度，桌面端居中。
- 无障碍访问
  - 图标与文本清晰表达意图；焦点管理可由上层补充。
- 状态管理与动画
  - 通过show类名控制透明度与位移过渡，关闭后延时移除。
- 样式定制与主题
  - 使用CSS变量定义背景、阴影、危险色等，便于主题替换。
- 跨浏览器兼容性与性能
  - 轻量DOM操作与CSS过渡，开销低。

```mermaid
sequenceDiagram
participant Caller as "调用方"
participant Modal as "Modal.confirm"
participant DOM as "DOM/遮罩"
Caller->>Modal : confirm({title,message,...})
Modal->>DOM : 创建遮罩与面板
Modal-->>Caller : Promise
Caller->>DOM : 点击取消/确认
DOM-->>Modal : 触发close(val)
Modal-->>Caller : resolve(val)
```

图表来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [components.css:180-205](file://client/css/components.css#L180-L205)

章节来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [components.css:180-205](file://client/css/components.css#L180-L205)

### CropperWrap 组件
- 视觉外观
  - 在Modal.custom中嵌入裁剪区域与操作栏，正方形裁切比例。
- 行为模式
  - open(file) 异步加载Cropper.js与样式，打开裁剪弹窗，返回裁剪结果（Blob、dataURL、裁剪框坐标）。
- 用户交互
  - 支持拖拽移动、缩放与确认裁剪；取消则销毁实例并关闭弹窗。
- 属性配置
  - 仅接收File对象；内部固定aspectRatio=1、viewMode=1、autoCropArea=0.9。
- 事件处理
  - 取消/确认按钮事件绑定，完成后销毁Cropper实例。
- 插槽机制
  - 无；通过Modal.custom承载内容。
- 响应式设计
  - 裁剪区域高度受视口约束，移动端友好。
- 无障碍访问
  - 图片alt为空，由上层提供上下文说明。
- 状态管理与动画
  - 依赖Modal的过渡；自身无持久状态。
- 样式定制与主题
  - 使用Cropper自带样式与组件容器类名，可按需覆盖。
- 跨浏览器兼容性与性能
  - 按需加载外部库，失败时抛出错误；裁剪输出400x400 PNG，兼顾质量与体积。

```mermaid
flowchart TD
Start(["open(file)"]) --> Ensure["确保Cropper资源已加载"]
Ensure --> CreateNode["创建裁剪节点与Modal"]
CreateNode --> ReadFile["读取File为DataURL"]
ReadFile --> InitCropper["初始化Cropper(1:1)"]
InitCropper --> UserAction{"用户点击"}
UserAction --> |取消| Destroy["销毁Cropper并关闭"]
UserAction --> |确认| Crop["获取Canvas并转Blob"]
Crop --> Resolve["返回{blob,dataUrl,box}"]
Destroy --> End(["结束"])
Resolve --> End
```

图表来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)

章节来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)

### PhotoUpload 组件
- 视觉外观
  - 网格缩略图+添加按钮，删除按钮悬浮于右上角，上传进度提示。
- 行为模式
  - create(opts) 返回{el,getIds,clear}；内部维护ids数组，支持已有id列表。
- 用户交互
  - 点击添加触发多文件选择，自动限制数量；点击删除移除对应项；上传成功/失败均有反馈。
- 属性配置
  - existing(string[])、onUploaded(allIds)、single(boolean)。
- 事件处理
  - change事件处理文件选择；删除事件更新ids并回调onUploaded。
- 插槽机制
  - 无；通过回调与getIds暴露状态。
- 响应式设计
  - flex-wrap换行，小屏自适应列数。
- 无障碍访问
  - 删除按钮提供aria-label。
- 状态管理与动画
  - 无动画；上传期间显示进度文案。
- 样式定制与主题
  - 使用组件类名与CSS变量，可覆盖边框、阴影与渐变。
- 跨浏览器兼容性与性能
  - 使用FormData与fetch上传；超时15s；失败时区分离线与网络错误。

```mermaid
sequenceDiagram
participant Page as "页面"
participant Upload as "PhotoUpload.create"
participant Input as "input[type=file]"
participant API as "API.post"
Page->>Upload : create({existing,onUploaded})
Upload-->>Page : {el,getIds,clear}
Page->>Input : 选择文件
Input-->>Upload : change(files)
Upload->>API : POST /photos/upload(FormData)
API-->>Upload : photoId[]
Upload-->>Page : onUploaded(newIds)
```

图表来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [api.js:1-73](file://client/js/api.js#L1-L73)

章节来源
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [api.js:1-73](file://client/js/api.js#L1-L73)
- [components.css:96-113](file://client/css/components.css#L96-L113)

### TagInput 组件
- 视觉外观
  - 标签芯片列表+新建输入行；选中态高亮，新增输入框带长度限制。
- 行为模式
  - create(opts) 异步拉取标签列表，渲染chip；支持多选/单选、新建标签与清空。
- 用户交互
  - 点击chip切换选中；新建输入回车或点击“添加”提交；变更触发onChange。
- 属性配置
  - category、maxChars、multiple、value、allowCreate、maxSelect、onClear、onChange。
- 事件处理
  - chip click、input keydown、button click 均触发状态更新与回调。
- 插槽机制
  - 无；通过getSelected/getSelectedId暴露当前值。
- 响应式设计
  - 标签换行，输入行自适应。
- 无障碍访问
  - 按钮type="button"，输入框placeholder明确用途。
- 状态管理与动画
  - 无动画；通过renderTags重绘。
- 样式定制与主题
  - active态使用渐变与阴影，符合设计系统。
- 跨浏览器兼容性与性能
  - 首次加载标签列表，后续本地渲染；新建标签通过API创建。

```mermaid
flowchart TD
Init["create(opts)"] --> Fetch["GET /tags?category"]
Fetch --> Render["renderTags()"]
Render --> ClickChip{"点击标签?"}
ClickChip --> |是| Toggle["更新selected并render"]
ClickChip --> |否| NewInput{"新建输入?"}
NewInput --> |提交| CreateTag["POST /tags(name,category,maxChars)"]
CreateTag --> UpdateList["追加新标签并选中"]
UpdateList --> Render
Toggle --> Change["onChange(selected)"]
Render --> Change
```

图表来源
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)

章节来源
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [components.css:83-95](file://client/css/components.css#L83-L95)

### Report 组件
- 视觉外观
  - 离屏构建750px宽HTML，封面、亲鸟、时间线与结尾区块，配色采用内联hex以确保截图一致。
- 行为模式
  - open(birdId) 拉取报告数据→构建DOM→html2canvas导出PNG→Modal预览→支持保存/分享。
- 用户交互
  - 预览弹窗内“保存到相册”“分享”按钮；不支持分享时回退下载。
- 属性配置
  - 仅接收birdId；内部请求路径固定。
- 事件处理
  - 保存/分享按钮事件绑定；异常捕获并toast提示。
- 插槽机制
  - 无；通过Modal.custom承载预览内容。
- 响应式设计
  - 导出尺寸固定750px，预览在Modal中自适应。
- 无障碍访问
  - 预览图片alt描述明确；按钮具备可识别文本。
- 状态管理与动画
  - 无动画；依赖Modal过渡。
- 样式定制与主题
  - 导出部分使用内联颜色以保证截图稳定；其余沿用变量体系。
- 跨浏览器兼容性与性能
  - 按需加载html2canvas；大图导出可能耗时，建议异步与用户提示。

```mermaid
sequenceDiagram
participant Page as "页面"
participant Report as "Report.open"
participant API as "API.get"
participant H2C as "html2canvas"
participant Modal as "Modal.custom"
Page->>Report : open(birdId)
Report->>API : GET /reports/bird/ : id
API-->>Report : data
Report->>Report : buildHtml(data)
Report->>H2C : canvas = html2canvas(host)
H2C-->>Report : dataUrl
Report->>Modal : custom(previewNode)
Modal-->>Page : 用户点击保存/分享
```

图表来源
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [api.js:1-73](file://client/js/api.js#L1-L73)

章节来源
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [api.js:1-73](file://client/js/api.js#L1-L73)

### StateView 组件
- 视觉外观
  - 统一占位区：加载中（旋转）、骨架屏（闪烁条）、空状态（吉祥物插画+引导）、错误（重试）、无网络（网络图标）。
- 行为模式
  - render(type,opts) 返回DOM；show(container,type,opts) 直接替换容器内容。
- 用户交互
  - 空状态可附加actionBtn；错误态支持onRetry。
- 属性配置
  - type:'loading'|'skeleton'|'empty'|'error'|'offline'；opts:title,desc,onRetry,icon,actionBtn。
- 事件处理
  - 动态绑定重试/动作按钮点击。
- 插槽机制
  - 无；通过opts注入按钮与文案。
- 响应式设计
  - 绝对定位覆盖内容区，居中显示。
- 无障碍访问
  - 图标与文字共同传达状态。
- 状态管理与动画
  - 使用CSS动画（spin/skeleton-loading/fade-in）。
- 样式定制与主题
  - 全部使用CSS变量与类名，易于主题化。
- 跨浏览器兼容性与性能
  - 纯CSS动画，开销极低。

```mermaid
flowchart TD
Show["show(container,type,opts)"] --> Render["render(type,opts)"]
Render --> TypeCheck{"type分支"}
TypeCheck --> |loading| Loading["spinner + 文案"]
TypeCheck --> |skeleton| Skeleton["骨架卡片×N"]
TypeCheck --> |empty| Empty["插画 + 标题 + 描述 + 可选按钮"]
TypeCheck --> |error| Error["错误图标 + 标题 + 描述 + 重试"]
TypeCheck --> |offline| Offline["网络图标 + 标题 + 描述"]
Loading --> Mount["挂载到container"]
Skeleton --> Mount
Empty --> Mount
Error --> Mount
Offline --> Mount
```

图表来源
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:151-178](file://client/css/components.css#L151-L178)

章节来源
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:151-178](file://client/css/components.css#L151-L178)

## 依赖关系分析
- 组件间依赖
  - CropperWrap 与 Report 依赖 Modal 作为载体。
  - PhotoUpload 依赖 API 进行上传。
  - TagInput 依赖 API 获取/创建标签。
  - Card 不依赖其他组件，仅依赖样式。
- 样式依赖
  - components.css 依赖 variables.css 与 base.css。
- 外部依赖
  - CropperWrap 按需加载 Cropper.js 与样式。
  - Report 按需加载 html2canvas。

```mermaid
graph LR
CropperWrap --> Modal
Report --> Modal
PhotoUpload --> API
TagInput --> API
Card -.-> components_css
Modal -.-> components_css
CropperWrap -.-> components_css
PhotoUpload -.-> components_css
TagInput -.-> components_css
Report -.-> components_css
StateView -.-> components_css
components_css --> variables_css
components_css --> base_css
```

图表来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-200](file://client/css/base.css#L1-L200)

章节来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-200](file://client/css/base.css#L1-L200)

## 性能与可访问性
- 性能优化策略
  - 按需加载第三方库（Cropper.js、html2canvas），减少首屏体积。
  - 列表渲染使用延迟动画与增量插入，避免一次性重排。
  - 图片上传使用压缩与进度提示，降低长任务阻塞。
  - 报告导出使用固定尺寸与scale=2，平衡清晰度与性能。
- 可访问性支持
  - 关键按钮提供aria-label；图标与文本共同表达含义。
  - 表单输入具有明确的placeholder与长度限制提示。
  - 状态视图通过标题与描述传达当前状态，便于屏幕阅读器理解。
- 响应式与主题
  - 基于CSS变量的主题体系，集中管理色彩、圆角、阴影与层级。
  - 断点适配桌面端左右分栏与导航形态变化。

章节来源
- [base.css:164-184](file://client/css/base.css#L164-L184)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [components.css:1-225](file://client/css/components.css#L1-L225)

## 故障排查指南
- 常见问题
  - 第三方库加载失败：CropperWrap/Report会抛出错误，检查网络与CDN可用性。
  - 上传失败：区分offline与服务器错误，查看API返回码与消息。
  - 报告导出空白：确认离屏DOM可见性、useCORS与图片跨域策略。
- 调试建议
  - 在页面层打印组件回调参数与错误对象。
  - 使用浏览器开发者工具观察网络请求与DOM树。
  - 对长列表启用分页或虚拟滚动以减少渲染压力。

章节来源
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [api.js:1-73](file://client/js/api.js#L1-L73)

## 结论
该UI组件库以原生JS与CSS变量为核心，提供了覆盖展示、交互、媒体处理与状态占位的完整能力。组件职责单一、依赖清晰、样式统一，适合在萌宠档案项目中快速复用与组合。通过合理的懒加载、错误处理与响应式适配，能够在多端环境下获得一致的体验。

## 附录：使用示例与集成要点
- 基础用法
  - 列表渲染：在页面中调用 Card.birdCard 并插入容器，点击回调跳转详情。
  - 确认弹窗：调用 Modal.confirm 返回Promise，根据结果执行删除等操作。
  - 头像裁剪：调用 CropperWrap.open(file)，在回调中处理blob并上传。
  - 照片上传：调用 PhotoUpload.create，监听 onUploaded 同步ID列表。
  - 标签选择：调用 TagInput.create，通过 getSelected 获取当前值。
  - 报告导出：调用 Report.open(birdId)，在Modal中预览并分享/保存。
  - 五态视图：调用 StateView.show(container,'loading'|'empty'|'error'|'offline')。
- 高级定制
  - 主题：修改 variables.css 中的色板与阴影，组件自动生效。
  - 样式覆盖：针对组件类名（如 .ccard、.modal-sheet、.tag-chip）编写更具体的规则。
  - 组合模式：在详情页组合 Card.stageItem 与 Modal.confirm 实现阶段记录编辑/删除流程。
- 集成指南
  - 在页面入口引入组件脚本与样式，确保 window.Card/Modal/CropperWrap/PhotoUpload/TagInput/Report/StateView 可用。
  - 使用 API 封装进行数据请求，统一错误处理与超时策略。
  - 在路由切换时清理组件实例（如销毁Cropper、移除Modal遮罩），避免内存泄漏。

章节来源
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [cropper.js:1-74](file://client/js/components/cropper.js#L1-L74)
- [photo-upload.js:1-82](file://client/js/components/photo-upload.js#L1-L82)
- [tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [report.js:1-163](file://client/js/components/report.js#L1-L163)
- [state-view.js:1-75](file://client/js/components/state-view.js#L1-L75)
- [api.js:1-73](file://client/js/api.js#L1-L73)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-200](file://client/css/base.css#L1-L200)