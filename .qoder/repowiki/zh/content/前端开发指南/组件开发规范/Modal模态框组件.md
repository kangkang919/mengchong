# Modal模态框组件

<cite>
**本文引用的文件**   
- [modal.js](file://client/js/components/modal.js)
- [components.css](file://client/css/components.css)
- [bird-detail.js](file://client/js/pages/bird-detail.js)
- [cropper.js](file://client/js/components/cropper.js)
- [report.js](file://client/js/components/report.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可访问性](#性能与可访问性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：配置与事件接口](#附录配置与事件接口)

## 简介
本文件面向前端开发者，系统化梳理项目中 Modal 模态框组件的实现、使用方式与扩展建议。内容覆盖生命周期管理（初始化、显示、隐藏、销毁）、层级与堆叠、键盘与焦点处理现状、内容注入机制、样式与动画、事件回调接口，以及最佳实践与常见问题排查。

## 项目结构
Modal 相关代码主要位于客户端组件与页面中：
- 组件实现：client/js/components/modal.js
- 弹窗样式：client/css/components.css
- 使用示例：
  - 确认对话框：client/js/pages/bird-detail.js
  - 自定义内容弹层（裁剪器）：client/js/components/cropper.js
  - 自定义内容弹层（报告预览）：client/js/components/report.js

```mermaid
graph TB
subgraph "组件"
M["Modal 组件<br/>confirm/custom"]
C["CropperWrap 封装"]
R["Report 生成与预览"]
end
subgraph "页面"
BD["BirdDetailPage 详情页"]
end
subgraph "样式"
CSS["components.css<br/>.modal-mask/.modal-sheet"]
end
BD --> M
C --> M
R --> M
M --> CSS
```

图表来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [components.css:180-205](file://client/css/components.css#L180-L205)
- [bird-detail.js:131-136](file://client/js/pages/bird-detail.js#L131-L136)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)

章节来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [components.css:180-205](file://client/css/components.css#L180-L205)
- [bird-detail.js:131-136](file://client/js/pages/bird-detail.js#L131-L136)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)

## 核心组件
- Modal.confirm(opts)
  - 用途：弹出标准确认/提示对话框，支持危险操作高亮、居中或底部弹出。
  - 参数说明：title、message、confirmText、cancelText、danger、center、onConfirm、onCancel。
  - 返回值：Promise<boolean>，点击“确认”返回 true，“取消”或点击遮罩返回 false。
- Modal.custom(node, { center })
  - 用途：将任意 DOM 节点作为内容放入模态框容器，适合表单、图片查看器等复杂场景。
  - 返回值：对象 { close(), el }，close() 用于关闭并销毁 DOM。

章节来源
- [modal.js:16-51](file://client/js/components/modal.js#L16-L51)
- [modal.js:53-71](file://client/js/components/modal.js#L53-L71)

## 架构总览
Modal 采用单根挂载策略：所有模态框统一插入到 body 下的 #modal-root 容器中，通过 .modal-mask 和 .modal-sheet 组合呈现。显示时通过添加 show 类触发过渡动画；隐藏时移除 show 并在短暂延迟后从 DOM 移除元素，确保动画完整播放后再销毁。

```mermaid
sequenceDiagram
participant Page as "调用方(页面/组件)"
participant Modal as "Modal.confirm/custom"
participant Root as "#modal-root"
participant Mask as ".modal-mask"
participant Sheet as ".modal-sheet"
Page->>Modal : 调用 confirm/custom
Modal->>Root : ensureRoot() 获取或创建根节点
Modal->>Mask : 创建遮罩并设置 class
Modal->>Sheet : 创建内容卡片并插入遮罩
Root->>Mask : appendChild(mask)
Modal->>Mask : requestAnimationFrame(() => addClass('show'))
Note over Mask,Sheet : 动画开始(透明度/位移)
Page-->>Modal : 用户交互(按钮/遮罩点击)
Modal->>Mask : removeClass('show')
Modal->>Mask : setTimeout(remove, 280ms)
Note over Mask,Sheet : 动画结束后销毁DOM
```

图表来源
- [modal.js:6-14](file://client/js/components/modal.js#L6-L14)
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)
- [modal.js:54-71](file://client/js/components/modal.js#L54-L71)
- [components.css:181-198](file://client/css/components.css#L181-L198)

## 详细组件分析

### 生命周期管理
- 初始化
  - 首次调用 ensureRoot() 会在 body 下创建 #modal-root 容器，后续复用。
- 显示
  - 创建 .modal-mask 与 .modal-sheet，插入 DOM 后在下一帧添加 show 类以触发过渡。
- 隐藏
  - 移除 show 类，等待约 280ms 后从 DOM 移除，保证动画播放完毕。
- 销毁
  - 通过 mask.remove() 彻底释放节点与事件监听。

章节来源
- [modal.js:6-14](file://client/js/components/modal.js#L6-L14)
- [modal.js:39-50](file://client/js/components/modal.js#L39-L50)
- [modal.js:62-70](file://client/js/components/modal.js#L62-L70)

### 层级管理与堆叠
- 当前实现将所有模态框置于同一 #modal-root 下，z-index 由 CSS 的 --z-mask 控制。
- 未维护多实例 z-index 递增逻辑，因此多个 Modal 同时打开时不会自动提升最上层实例的层级。
- 建议：为每个新实例分配递增 z-index，并将焦点集中在最新实例上。

章节来源
- [components.css:181-186](file://client/css/components.css#L181-L186)
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)

### 键盘与焦点管理（无障碍）
- 当前实现
  - 未注册全局 ESC 键关闭逻辑。
  - 未实现 Tab 焦点循环（在模态内聚焦元素间循环）。
  - 未对 aria-* 属性进行增强。
- 建议改进
  - 监听 document keydown，当按下 ESC 且存在可见模态时关闭最顶层实例。
  - 捕获模态内的 Tab/Shift+Tab，实现焦点环回。
  - 为遮罩与内容区域增加 role="dialog"、aria-modal="true"，并记录与恢复打开前的 activeElement。

章节来源
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)
- [components.css:181-198](file://client/css/components.css#L181-L198)

### 内容注入机制
- 内置确认框：通过模板字符串渲染标题、消息与按钮。
- 自定义内容：custom(node, opts) 接受任意 DOM 节点，将其嵌入 .modal-sheet 中展示。
- 典型用法
  - 裁剪器：动态构建裁剪界面，传入 Modal.custom。
  - 报告预览：构建预览 DOM，传入 Modal.custom。

章节来源
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)
- [modal.js:54-71](file://client/js/components/modal.js#L54-L71)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)

### 样式与动画
- 遮罩：.modal-mask 固定定位全屏，背景半透明 + 模糊，默认底部对齐，居中模式通过 .center 切换。
- 面板：.modal-sheet 圆角卡片，带阴影与毛玻璃效果。
- 动画：通过 .show 类驱动 opacity 与 transform 过渡，时长约 280ms。

章节来源
- [components.css:181-205](file://client/css/components.css#L181-L205)

### 事件回调接口
- onConfirm：点击“确认”按钮后触发。
- onCancel：点击“取消”按钮后触发。
- 注意：confirm 返回 Promise，可在外部 await 结果；onConfirm/onCancel 仅做副作用钩子，不改变 Promise 值。

章节来源
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)

### 使用示例与最佳实践
- 确认删除档案
  - 调用 Modal.confirm 并 await 结果，根据返回值决定是否执行删除。
- 打开裁剪器
  - 构造裁剪器 DOM，使用 Modal.custom 包裹，内部自行处理取消/确认逻辑并调用 modal.close()。
- 报告预览
  - 生成图片后，用 Modal.custom 展示预览，并提供保存/分享操作。

章节来源
- [bird-detail.js:131-136](file://client/js/pages/bird-detail.js#L131-L136)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)

## 依赖关系分析
- Modal 组件
  - 依赖 DOM API 与 CSS 变量（--z-mask 等）。
  - 被多处业务模块消费：详情页、裁剪器、报告预览等。
- 使用者
  - bird-detail.js：使用 confirm 进行删除确认；使用 custom 打开编辑阶段表单。
  - cropper.js：使用 custom 承载裁剪器 UI。
  - report.js：使用 custom 承载报告预览 UI。

```mermaid
graph LR
M["Modal 组件"] --> BD["bird-detail.js"]
M --> CR["cropper.js"]
M --> RP["report.js"]
M --> CS["components.css"]
```

图表来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [bird-detail.js:131-136](file://client/js/pages/bird-detail.js#L131-L136)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)
- [components.css:181-205](file://client/css/components.css#L181-L205)

章节来源
- [modal.js:1-77](file://client/js/components/modal.js#L1-L77)
- [bird-detail.js:131-136](file://client/js/pages/bird-detail.js#L131-L136)
- [cropper.js:30-68](file://client/js/components/cropper.js#L30-L68)
- [report.js:124-157](file://client/js/components/report.js#L124-L157)
- [components.css:181-205](file://client/css/components.css#L181-L205)

## 性能与可访问性
- 性能
  - 使用 requestAnimationFrame 触发显示动画，避免布局抖动。
  - 隐藏时使用 setTimeout 延迟移除，确保动画播放完成。
  - 建议：若频繁创建/销毁大量模态，考虑复用根容器与最小化重排。
- 可访问性
  - 当前缺少 ESC 关闭与焦点环回，建议补充以提升无障碍体验。
  - 建议在打开前记录 activeElement，关闭后恢复焦点。

[本节为通用指导，无需源码引用]

## 故障排查指南
- 问题：点击遮罩无法关闭
  - 现象：仅在 confirm 中实现了遮罩点击关闭；custom 需自行实现。
  - 解决：在 custom 返回的对象中提供 close()，并在遮罩 click 事件中判断 e.target === mask 后调用 close()。
- 问题：多次打开后层级错乱
  - 现象：多个模态同时出现时，无法保证最上层实例获得最高 z-index。
  - 解决：为每个实例分配递增 z-index，并在显示时置前。
- 问题：ESC 无法关闭
  - 现象：未注册全局 ESC 监听。
  - 解决：在 document 上监听 keydown，当 key 为 Escape 时关闭最顶层实例。
- 问题：Tab 焦点跳出模态
  - 现象：未实现焦点环回。
  - 解决：收集模态内可聚焦元素，在 Tab/Shift+Tab 时循环焦点。

章节来源
- [modal.js:20-51](file://client/js/components/modal.js#L20-L51)
- [modal.js:54-71](file://client/js/components/modal.js#L54-L71)

## 结论
当前 Modal 组件提供了轻量、易用的确认框与自定义内容承载能力，满足多数业务场景。为进一步完善，建议补充多实例层级管理、ESC 关闭与焦点环回等无障碍特性，并对外暴露更丰富的配置项（如遮罩透明度、动画时长、是否允许点击外部关闭等），以便在不同场景下灵活定制。

[本节为总结性内容，无需源码引用]

## 附录：配置与事件接口

- Modal.confirm(opts)
  - 选项
    - title: string | undefined
    - message: string | undefined
    - confirmText: string | undefined
    - cancelText: string | undefined
    - danger: boolean | undefined（默认 true）
    - center: boolean | undefined（居中显示）
    - onConfirm: function | undefined
    - onCancel: function | undefined
  - 行为
    - 点击“确认”：resolve(true)，触发 onConfirm
    - 点击“取消”或遮罩：resolve(false)，触发 onCancel
- Modal.custom(node, { center })
  - 选项
    - center: boolean | default false
  - 返回值
    - close(): void
    - el: HTMLElement（遮罩节点）

章节来源
- [modal.js:16-51](file://client/js/components/modal.js#L16-L51)
- [modal.js:53-71](file://client/js/components/modal.js#L53-L71)