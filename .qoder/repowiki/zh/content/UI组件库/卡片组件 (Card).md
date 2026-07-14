# 卡片组件 (Card)

<cite>
**本文引用的文件**   
- [card.js](file://client/js/components/card.js)
- [components.css](file://client/css/components.css)
- [variables.css](file://client/css/variables.css)
- [base.css](file://client/css/base.css)
- [home.js](file://client/js/pages/home.js)
- [knowledge.js](file://client/js/pages/knowledge.js)
- [breeding.js](file://client/js/pages/breeding.js)
- [bird-detail.js](file://client/js/pages/bird-detail.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与优化建议](#性能与优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：使用示例与代码片段路径](#附录使用示例与代码片段路径)

## 简介
本文件面向萌宠档案项目的通用卡片组件，系统性说明 birdCard、knowledgeCard、pairCard、stageItem 四个核心方法的职责、数据契约、事件处理机制、视觉设计模式（磨砂白底卡片、性别标识、状态标签、头像显示等）、响应式适配策略、样式定制与主题扩展方式、数据绑定与动态渲染流程，以及性能优化与最佳实践。文档同时提供页面级集成示例与代码片段路径，便于快速上手与二次开发。

## 项目结构
卡片组件位于客户端组件层，由 JS 负责 DOM 生成与事件绑定，CSS 负责统一视觉风格与交互反馈，变量集中管理色彩与尺寸，页面模块负责调用并注入到各自列表或详情区域。

```mermaid
graph TB
subgraph "组件层"
CJS["card.js<br/>卡片工厂方法"]
CSSC["components.css<br/>卡片/标签/时间线样式"]
VAR["variables.css<br/>设计系统变量"]
BASE["base.css<br/>基础布局/响应式"]
end
subgraph "页面层"
HOME["home.js<br/>首页鸟只列表"]
KB["knowledge.js<br/>知识库列表"]
BR["breeding.js<br/>繁殖列表"]
DETAIL["bird-detail.js<br/>鸟只详情/时间线/后代"]
end
CJS --> CSSC
CSSC --> VAR
BASE --> CSSC
HOME --> CJS
KB --> CJS
BR --> CJS
DETAIL --> CJS
```

图表来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-222](file://client/css/base.css#L1-L222)
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)
- [knowledge.js:1-117](file://client/js/pages/knowledge.js#L1-L117)
- [breeding.js:1-67](file://client/js/pages/breeding.js#L1-L67)
- [bird-detail.js:1-265](file://client/js/pages/bird-detail.js#L1-L265)

章节来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-222](file://client/css/base.css#L1-L222)

## 核心组件
- birdCard(bird, onClick)：渲染“鸟只卡片”，包含头像、昵称、性别标签、品种标签、状态标签与右侧箭头；点击触发回调。
- knowledgeCard(kb, onClick)：渲染“知识卡片”，包含标题、分类标签、日期与右侧箭头；点击触发回调。
- pairCard(pair, onClick)：渲染“配对卡片”，展示公母头像、名称组合、繁殖次数与出壳数；点击触发回调。
- stageItem(stage, tagName)：渲染“阶段时间线项”，按阶段类型映射颜色徽章与圆点，支持编辑/删除按钮占位与可选内容/统计字段。

公共能力
- esc(s)：对字符串进行 HTML 转义，避免 XSS。
- SEX_LABEL / STATUS_LABEL：性别与状态的中文映射常量。

章节来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)

## 架构总览
卡片组件采用“工厂函数 + 纯 DOM 插入”的轻量实现，页面层通过 window.Card 暴露的方法创建节点并挂载到容器。所有视觉样式通过 CSS 变量与类名驱动，确保主题一致性与可维护性。

```mermaid
sequenceDiagram
participant Page as "页面(如 home.js)"
participant Card as "Card 工厂(card.js)"
participant DOM as "DOM 容器"
participant Router as "Router(路由)"
Page->>Card : birdCard(bird, onClick)
Card-->>Page : 返回 .bird-card 节点
Page->>DOM : 将节点 append 到列表
Page->>Page : 为卡片添加入场动画
Note over Page,DOM : 用户点击卡片
Page->>Router : go(`/bird/${bird.id}`)
```

图表来源
- [home.js:101-106](file://client/js/pages/home.js#L101-L106)
- [card.js:18-44](file://client/js/components/card.js#L18-L44)

## 详细组件分析

### 鸟只卡片 birdCard
- 输入数据契约
  - bird.name：昵称（必填）
  - bird.sex：male/female/unknown（用于性别标签与默认头像选择）
  - bird.status：keeping/transferred/deceased（用于状态标签）
  - bird.breedTag.name：品种标签文本
  - bird.avatarPhotoId：头像图片 ID（若为空则回退到性别默认图）
- 输出与行为
  - 返回 .ccard.bird-card 节点
  - 内部包含头像、昵称行（含性别标签）、副信息行（品种与状态）、右箭头
  - 若传入 onClick，则在卡片根节点上绑定 click，回调参数为 bird 对象
- 视觉要点
  - 磨砂白底卡片背景与边框、阴影、悬停/按压动效
  - 头像优先使用缩略图接口，否则使用性别默认图（带白底细蓝边）
  - 性别与状态以不同语义色标签呈现
- 使用示例（页面集成）
  - 在首页列表中循环调用 birdCard，并将回调指向路由跳转
  - 参考路径：[home.js:101-106](file://client/js/pages/home.js#L101-L106)

章节来源
- [card.js:18-44](file://client/js/components/card.js#L18-L44)
- [home.js:101-106](file://client/js/pages/home.js#L101-L106)

### 知识卡片 knowledgeCard
- 输入数据契约
  - kb.title：标题
  - kb.category.name：分类标签
  - kb.createdAt：创建时间（仅取前 10 位作为日期）
- 输出与行为
  - 返回 .ccard.kb-card 节点
  - 包含标题行（含右箭头）、副信息行（分类标签与日期）
  - 若传入 onClick，则在卡片根节点上绑定 click，回调参数为 kb 对象
- 使用示例（页面集成）
  - 在知识库列表页中循环调用 knowledgeCard，并将回调指向路由跳转
  - 参考路径：[knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)

章节来源
- [card.js:46-61](file://client/js/components/card.js#L46-L61)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)

### 配对卡片 pairCard
- 输入数据契约
  - pair.fatherBird / pair.motherBird：父/母鸟对象（可能为空），包含 name、sex、avatarPhotoId
  - pair.eventCount：窝数
  - pair.totalHatch：出壳总数
- 输出与行为
  - 返回 .ccard.pair-card 节点
  - 包含双头像（× 符号分隔）、名称组合、统计标签（窝数、出壳数）、右箭头
  - 若传入 onClick，则在 .pair-body 子节点上绑定 click，回调参数为 pair 对象
- 使用示例（页面集成）
  - 在繁殖列表页中循环调用 pairCard，并根据是否存在 events 决定跳转目标
  - 参考路径：[breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)

章节来源
- [card.js:63-88](file://client/js/components/card.js#L63-L88)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)

### 阶段时间线项 stageItem
- 输入数据契约
  - stage.id：唯一标识（用于后续编辑/删除操作定位）
  - stage.date：日期（仅取前 10 位）
  - stage.content：可选内容文本
  - stage.eggCount / stage.hatchCount：可选统计数字
  - tagName：阶段名称（用于颜色映射与标签显示）
- 输出与行为
  - 返回 .timeline-item 节点，包含彩色圆点、标签徽章、日期、可选内容与统计区
  - 内置编辑/删除按钮（当前为占位逻辑，实际业务可在页面层接管）
  - 根据 tagName 映射颜色类与圆点色值
- 使用示例（页面集成）
  - 在鸟只详情页的时间线区域，将 stages 数组映射为 stageItem 节点集合
  - 参考路径：[bird-detail.js:195-197](file://client/js/pages/bird-detail.js#L195-L197)

章节来源
- [card.js:90-127](file://client/js/components/card.js#L90-L127)
- [bird-detail.js:195-197](file://client/js/pages/bird-detail.js#L195-L197)

### 视觉设计模式与 UI 元素
- 磨砂白底卡片
  - 背景高不透明度白色 + backdrop-filter 模糊 + 半透明边框 + 柔和阴影
  - 悬停上浮、按压缩放，增强交互反馈
- 性别标识
  - 公/母/未知三种标签，分别对应不同语义色
- 状态标签
  - 在养/已转/安息三态固定色，保证一致性
- 头像显示
  - 优先使用缩略图接口，缺失时回退至性别默认图（白底细蓝边）
- 时间线阶段
  - 按阶段类型映射渐变色标签与圆点色，形成直观的阶段区分

章节来源
- [components.css:8-81](file://client/css/components.css#L8-L81)
- [variables.css:26-57](file://client/css/variables.css#L26-L57)

### 事件处理机制
- 卡片点击
  - birdCard/knowledgeCard：在卡片根节点绑定 click，回调接收完整数据对象
  - pairCard：在 .pair-body 子节点绑定 click，回调接收 pair 对象
- 时间线操作
  - stageItem 内嵌编辑/删除按钮，页面层可在渲染后遍历 .timeline-item 并绑定具体业务逻辑（例如删除阶段记录）
- 路由跳转
  - 页面层在卡片回调中调用 Router.go 完成导航

章节来源
- [card.js:18-88](file://client/js/components/card.js#L18-L88)
- [bird-detail.js:125-150](file://client/js/pages/bird-detail.js#L125-L150)
- [home.js:101-106](file://client/js/pages/home.js#L101-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)

### 响应式设计与移动端适配
- 基础布局
  - 内容区绝对定位、滚动条隐藏、触摸滚动优化
  - 底部导航在桌面端切换为左侧垂直栏，FAB 位置自适应
- 断点
  - 768px 以上启用左右分栏布局与侧边导航
- 卡片与标签
  - 卡片间距、字号、标签高度在小屏下保持可读性，配合 flex 换行与最小宽度约束

章节来源
- [base.css:109-180](file://client/css/base.css#L109-L180)
- [components.css:24-58](file://client/css/components.css#L24-L58)

### 样式定制与主题扩展
- 全局变量
  - 通过 variables.css 中的 --card-bg-strong、--tag-*、--status-*、--grad-* 等变量控制卡片底色、标签色、状态色与渐变
- 局部覆盖
  - 针对特定卡片类型可通过 .bird-card/.kb-card/.pair-card 追加样式
  - 阶段标签颜色通过 .t-stage-* 类扩展新的阶段类型
- 安全区与层级
  - 使用 z-index 变量统一管理层级，避免遮挡问题

章节来源
- [variables.css:26-74](file://client/css/variables.css#L26-L74)
- [components.css:8-81](file://client/css/components.css#L8-L81)

### 数据绑定与动态内容渲染
- 数据到视图
  - 工厂方法直接读取数据对象字段并生成 HTML 片段，使用 esc 进行转义
- 条件渲染
  - 头像存在与否、品种/分类是否为空、阶段内容/统计是否提供均做条件判断
- 列表渲染
  - 页面层循环调用工厂方法，拼接 outerHTML 或直接 appendChild，并附加入场动画延迟

章节来源
- [card.js:18-127](file://client/js/components/card.js#L18-L127)
- [home.js:101-106](file://client/js/pages/home.js#L101-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- [bird-detail.js:195-201](file://client/js/pages/bird-detail.js#L195-L201)

## 依赖关系分析
- 组件依赖
  - card.js 依赖 CSS 变量与组件样式类名
  - 页面模块依赖 window.Card 暴露的方法与 window.Router 路由
- 样式依赖
  - components.css 依赖 variables.css 的设计变量
  - base.css 提供基础布局与响应式断点

```mermaid
graph LR
CARD["card.js"] --> CSSC["components.css"]
CSSC --> VAR["variables.css"]
BASE["base.css"] --> CSSC
HOME["home.js"] --> CARD
KB["knowledge.js"] --> CARD
BR["breeding.js"] --> CARD
DETAIL["bird-detail.js"] --> CARD
```

图表来源
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [components.css:1-225](file://client/css/components.css#L1-L225)
- [variables.css:1-75](file://client/css/variables.css#L1-L75)
- [base.css:1-222](file://client/css/base.css#L1-L222)
- [home.js:1-162](file://client/js/pages/home.js#L1-L162)
- [knowledge.js:1-117](file://client/js/pages/knowledge.js#L1-L117)
- [breeding.js:1-67](file://client/js/pages/breeding.js#L1-L67)
- [bird-detail.js:1-265](file://client/js/pages/bird-detail.js#L1-L265)

## 性能与优化建议
- 减少重排重绘
  - 批量创建节点后再一次性插入容器，避免频繁 reflow
  - 使用 outerHTML 拼接列表时注意内存占用，长列表考虑虚拟滚动
- 图片加载
  - 使用缩略图接口降低带宽与渲染开销
  - 对大量头像可采用懒加载与占位骨架屏
- 事件委托
  - 对于超长列表，建议使用事件委托而非每个卡片单独绑定，降低监听器数量
- 动画性能
  - 使用 transform/opacity 动画，避免触发布局属性变化
- 防抖搜索
  - 列表页搜索输入已使用防抖，避免频繁请求

章节来源
- [home.js:146-150](file://client/js/pages/home.js#L146-L150)
- [components.css:18-22](file://client/css/components.css#L18-L22)

## 故障排查指南
- 卡片未显示
  - 检查数据字段是否齐全（name、sex、status、category 等）
  - 确认容器节点存在且未被其他样式覆盖
- 点击无响应
  - 确认 onClick 回调是否正确传入
  - 检查是否在正确的子节点上绑定事件（pairCard 绑定在 .pair-body）
- 样式异常
  - 检查 CSS 变量是否被覆盖
  - 确认 backdrop-filter 兼容性（部分旧浏览器不支持）
- 时间线操作无效
  - 确认页面层是否遍历 .timeline-item 并绑定编辑/删除逻辑
  - 检查 stage.id 是否正确传递

章节来源
- [card.js:18-127](file://client/js/components/card.js#L18-L127)
- [bird-detail.js:125-150](file://client/js/pages/bird-detail.js#L125-L150)

## 结论
卡片组件以简洁的工厂方法与统一的样式体系，实现了鸟只、知识、配对与阶段时间线的标准化展示。通过 CSS 变量与设计系统，保证了视觉一致性与主题可扩展性；结合页面层的列表渲染与路由跳转，形成了完整的交互闭环。遵循本文的性能与最佳实践建议，可进一步提升用户体验与可维护性。

## 附录：使用示例与代码片段路径
- 首页鸟只列表
  - 调用 birdCard 并绑定路由跳转
  - 参考路径：[home.js:101-106](file://client/js/pages/home.js#L101-L106)
- 知识库列表
  - 调用 knowledgeCard 并绑定路由跳转
  - 参考路径：[knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- 繁殖列表
  - 调用 pairCard 并依据是否有 events 决定跳转
  - 参考路径：[breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- 鸟只详情时间线与后代
  - 调用 stageItem 渲染时间线，调用 birdCard 渲染后代列表
  - 参考路径：[bird-detail.js:195-201](file://client/js/pages/bird-detail.js#L195-L201)