---
kind: frontend_style
name: 萌宠档案前端样式系统：CSS 变量 + 分层模块化 + 玻璃拟态风格
category: frontend_style
scope:
    - '**'
source_files:
    - client/css/variables.css
    - client/css/base.css
    - client/css/components.css
    - client/css/pages.css
    - client/css/fonts.css
    - client/index.html
---

## 1. 体系概览

本项目采用原生 CSS + CSS Variables（设计令牌）+ 分层模块化 的前端样式方案，不依赖任何 UI 框架或构建工具链。整体视觉风格为天空蓝 + 云白的玻璃拟态（Glassmorphism），通过 backdrop-filter、半透明背景与柔和阴影营造通透卡片质感，配合渐变强调色与时间线/标签等语义化色彩，形成统一的萌宠档案品牌调性。

## 2. 核心文件与包

- 设计令牌层：client/css/variables.css — 集中定义所有颜色、渐变、阴影、圆角、z-index 层级、字号断点等设计令牌，是全局唯一主题来源。
- 基础层：client/css/base.css — 包含 reset、字体加载（本地 woff2，零外链）、四层背景结构（bg-photo / bg-overlay / ray / bg-scrim）、底部导航、FAB、保存栏、Toast、响应式布局、开机页 splash、吉祥物浮动动画等。
- 组件层：client/css/components.css — 封装通用 UI 构件：卡片（ccard）、头像（bavatar）、标签 chips（tag / t-*）、TagInput、照片上传、区块标题（stitle）、字段标签（flabel）、输入框（finput）、五态视图（state-view）、骨架屏（skeleton）、弹窗（modal-mask/sheet）、裁剪器（cropper）、全屏图片查看器（viewer）。
- 页面层：client/css/pages.css — 按业务页面划分：首页 header/tab、档案详情（hero/info-grid/gallery/parent-row/timeline）、表单（form-group/seg/avatar-upzone）、繁殖列表与详情、知识库、设置/标签管理、成长报告预览、富文本编辑器等。
- 入口 HTML：client/index.html — 按顺序引入 variables → fonts → base → components → pages，并挂载 #app/#page-root 根容器、#bottomNav 底部导航、#toast-root 全局 Toast、#splash 开机页等 DOM 壳。
- 字体资源：client/assets/fonts/（Noto Sans SC / Noto Serif SC woff2），由 fonts.css 以 @font-face + font-display:swap 引入，确保离线可用且无外部网络依赖。

## 3. 架构与约定

### 3.1 分层组织（BEM 风格命名）
类名采用 模块-子元素--变体 的扁平 BEM 风格，如 .bird-card、.kb-body、.t-stage-egg、.nav-pill、.nitem.active，避免深层嵌套。每个 CSS 文件顶部有注释说明职责边界，禁止跨层硬编码颜色——所有颜色必须引用 variables.css 中的 var(--*)。

### 3.2 设计令牌（Design Tokens）
色板：天空蓝主色（--sky-top/mid/bottom）、水色系（--water-deep/mid/light）、暖强调色（--accent-warm/orange）、文字三阶（--text-dark/mid/light）、状态三态（在养/已转/安息）。
渐变：统一蓝色渐变（--grad-blue/deep）、橙色渐变（--grad-orange）、危险渐变（--grad-danger）、竖条渐变（--grad-vbar）。
阴影/圆角：卡片阴影（--card-shadow）、FAB 阴影（--fab-shadow）、圆角（--radius-card/input）。
z-index 层级：从 --z-bg(0) 到 --z-viewer(210) 严格分级，保证背景、内容、导航、FAB、遮罩、查看器等正确堆叠。
尺度：--maxw-content: 960px 控制桌面端最大宽度。

### 3.3 视觉风格规范
玻璃拟态：大量使用 backdrop-filter: blur() + 半透明白底 + 白色边框 + 柔和阴影，形成通透卡片效果。
渐变强调：按钮、激活态 Tab、FAB、时间线节点均使用渐变色，强化品牌识别。
安全区适配：使用 env(safe-area-inset-bottom, 0) 适配刘海屏/全面屏底部安全区。
响应式策略：基于 @media (min-width: 768px) 切换桌面布局——底部导航变为左侧垂直导航栏，内容区居中固定宽度。

### 3.4 动画与交互
统一使用 CSS transition 和 @keyframes，包括 Toast 进出、FAB 缩放、卡片 hover/active、开机页淡入淡出、吉祥物浮动等。骨架屏使用 background-position 动画模拟加载闪烁。

## 4. 开发者应遵循的规则

1. 严禁硬编码颜色：所有颜色值必须通过 var(--xxx) 引用 variables.css 中定义的令牌，新增颜色需先在 variables.css 中声明。
2. 保持分层清晰：基础样式放 base.css，通用组件放 components.css，页面特定样式放 pages.css，不得互相越界。
3. 遵循 z-index 层级表：新增浮层/遮罩时对照 variables.css 中的 --z-* 变量，避免层级冲突。
4. 移动端优先：默认样式面向移动端，桌面端通过媒体查询增强；新增布局需同时考虑两种断点。
5. 字体零外链：仅使用 client/assets/fonts/ 下的本地字体，禁止引用 Google Fonts 等外部 CDN。
6. 类名命名规范：使用 BEM 风格，模块前缀明确（如 .bird-*、.kb-*、.pair-*），状态类用 .active、.show、.is-hidden 等后缀。
7. PWA 兼容：所有样式需支持 Service Worker 缓存，静态资源通过 ?v=版本号 实现缓存失效。
8. 无障碍：关键交互元素保留 aria-live、aria-hidden 等属性，确保屏幕阅读器可读。