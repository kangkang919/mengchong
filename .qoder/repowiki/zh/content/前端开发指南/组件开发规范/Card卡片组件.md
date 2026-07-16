# Card卡片组件

<cite>
**本文引用的文件**   
- [card.js](file://client/js/components/card.js)
- [components.css](file://client/css/components.css)
- [variables.css](file://client/css/variables.css)
- [home.js](file://client/js/pages/home.js)
- [knowledge.js](file://client/js/pages/knowledge.js)
- [breeding.js](file://client/js/pages/breeding.js)
- [bird-detail.js](file://client/js/pages/bird-detail.js)
- [breeding-detail.js](file://client/js/pages/breeding-detail.js)
</cite>

## 更新摘要
**变更内容**   
- 时间线操作按钮尺寸从28px增大到36px，提升触摸目标可访问性
- SVG图标尺寸从14px放大到16px，增强视觉清晰度
- 采用玻璃拟态样式(var(--glass-bg))和边框(var(--glass-border))设计
- 按钮间距从6px优化到10px，改善操作区域布局
- 新增无障碍标签(aria-label)支持屏幕阅读器

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：使用与扩展示例](#附录使用与扩展示例)

## 简介
本文件面向前端开发者，系统化梳理"Card卡片组件"的设计模式与实现原理，覆盖以下四类卡片：
- birdCard 鸟只卡片
- knowledgeCard 知识卡片
- pairCard 配对卡片（繁殖列表）
- stageItem 阶段时间线项

文档重点说明：
- 数据绑定机制：性别标签、状态标签、品种标签的动态渲染
- 事件处理逻辑：点击事件的绑定与回调函数传递
- 样式类名映射：性别颜色、状态颜色、阶段类型的视觉区分
- 安全处理机制：XSS防护策略
- 性能优化建议与最佳实践
- 组件使用示例与自定义扩展方法

## 项目结构
卡片组件位于客户端组件层，页面层通过全局对象调用其渲染函数。样式集中在通用组件样式与设计变量中，确保一致的视觉语言。

```mermaid
graph TB
subgraph "组件层"
CJS["card.js<br/>Card 模块"]
end
subgraph "页面层"
HJS["home.js<br/>首页"]
KJS["knowledge.js<br/>知识库"]
BJS["breeding.js<br/>繁殖列表"]
BDJS["bird-detail.js<br/>鸟详情"]
BRDJS["breeding-detail.js<br/>繁殖详情"]
end
subgraph "样式层"
CSS["components.css<br/>组件样式"]
VAR["variables.css<br/>设计变量"]
end
HJS --> CJS
KJS --> CJS
BJS --> CJS
BDJS --> CJS
BRDJS --> CJS
CJS --> CSS
CSS --> VAR
```

**图示来源**
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [home.js:100-106](file://client/js/pages/home.js#L100-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- [bird-detail.js:241-266](file://client/js/pages/bird-detail.js#L241-L266)
- [breeding-detail.js:74-120](file://client/js/pages/breeding-detail.js#L74-L120)
- [components.css:8-82](file://client/css/components.css#L8-L82)
- [variables.css:31-57](file://client/css/variables.css#L31-L57)

**章节来源**
- [card.js:1-137](file://client/js/components/card.js#L1-L137)
- [components.css:8-82](file://client/css/components.css#L8-L82)
- [variables.css:31-57](file://client/css/variables.css#L31-L57)

## 核心组件
Card 模块以工厂函数形式暴露四个渲染器：
- birdCard(bird, onClick)
- knowledgeCard(kb, onClick)
- pairCard(pair, onClick)
- stageItem(stage, tagName)

同时提供：
- esc(s)：文本转义工具，用于防止 XSS
- SEX_LABEL、STATUS_LABEL：标签映射常量

关键特性
- 所有文字均置于磨砂白底卡片内，保证可读性
- 头像优先使用缩略图接口，无头像时回退到性别默认图
- 标签采用语义化 class 命名，便于样式控制
- 事件通过回调函数注入，保持组件解耦
- **版本55.1更新**：时间线操作按钮采用玻璃拟态设计，提升触摸体验和无障碍支持

**章节来源**
- [card.js:5-134](file://client/js/components/card.js#L5-L134)

## 架构总览
从页面到组件的调用链如下：页面负责数据获取与状态管理，将数据与回调传递给 Card 渲染函数；Card 返回 DOM 节点，页面将其插入列表或详情区域。

```mermaid
sequenceDiagram
participant Page as "页面(如 home.js)"
participant API as "API 服务"
participant Card as "Card 模块(card.js)"
participant Router as "路由(Router)"
Page->>API : 获取数据(/birds 等)
API-->>Page : 返回数据数组
loop 遍历数据
Page->>Card : birdCard/knowledgeCard/pairCard(stageItem)
Card-->>Page : 返回 DOM 节点
Page->>Page : 插入到列表容器
end
Page->>Card : 为卡片绑定 onClick 回调
Card-->>Page : 点击触发回调
Page->>Router : 导航到详情页
```

**图示来源**
- [home.js:100-106](file://client/js/pages/home.js#L100-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- [card.js:18-88](file://client/js/components/card.js#L18-L88)

## 详细组件分析

### birdCard 鸟只卡片
职责
- 展示鸟的基本信息：头像、昵称、性别、品种、状态
- 支持点击跳转至鸟详情

数据绑定
- 性别标签：根据 sex 字段选择 t-male/t-female/t-unknown 类名
- 状态标签：根据 status 字段选择 t-keeping/t-transferred/t-deceased 类名
- 品种标签：若存在 breedTag.name，则显示 t-breed 标签，否则显示占位提示

事件处理
- 可选 onClick 回调，点击卡片后传入 bird 对象

样式映射
- 性别颜色：t-male/t-female/t-unknown
- 状态颜色：t-keeping/t-transferred/t-deceased
- 品种颜色：t-breed

```mermaid
flowchart TD
Start(["进入 birdCard"]) --> Init["初始化基础属性<br/>initial / sexClass / statusClass / breed"]
Init --> BuildHTML["构建 HTML 片段<br/>头像 + 元信息 + 箭头图标"]
BuildHTML --> BindClick{"是否提供 onClick?"}
BindClick --> |是| AddListener["添加 click 监听并传入 bird"]
BindClick --> |否| Skip["不绑定事件"]
AddListener --> ReturnNode["返回 DOM 节点"]
Skip --> ReturnNode
```

**图示来源**
- [card.js:18-44](file://client/js/components/card.js#L18-L44)
- [components.css:24-34](file://client/css/components.css#L24-L34)
- [components.css:61-81](file://client/css/components.css#L61-L81)

**章节来源**
- [card.js:18-44](file://client/js/components/card.js#L18-L44)
- [components.css:24-34](file://client/css/components.css#L24-L34)
- [components.css:61-81](file://client/css/components.css#L61-L81)

### knowledgeCard 知识卡片
职责
- 展示知识标题、分类、创建日期
- 支持点击跳转至知识详情

数据绑定
- 分类标签：category.name 使用 t-breed 类名
- 日期：createdAt 截取前10位显示

事件处理
- 可选 onClick 回调，点击卡片后传入 kb 对象

样式映射
- 分类颜色：t-breed
- 标题与副信息字体层级由 .kb-title-row/.kb-sub 控制

```mermaid
flowchart TD
Start(["进入 knowledgeCard"]) --> Init["读取 category.name / createdAt"]
Init --> BuildHTML["构建标题行 + 副信息行"]
BuildHTML --> BindClick{"是否提供 onClick?"}
BindClick --> |是| AddListener["添加 click 监听并传入 kb"]
BindClick --> |否| Skip["不绑定事件"]
AddListener --> ReturnNode["返回 DOM 节点"]
Skip --> ReturnNode
```

**图示来源**
- [card.js:46-61](file://client/js/components/card.js#L46-L61)
- [components.css:47-51](file://client/css/components.css#L47-L51)

**章节来源**
- [card.js:46-61](file://client/js/components/card.js#L46-L61)
- [components.css:47-51](file://client/css/components.css#L47-L51)

### pairCard 配对卡片（繁殖列表）
职责
- 展示父鸟与母鸟头像、名称、繁殖次数与出壳总数
- 支持点击跳转至对应繁殖事件或新建繁殖表单

数据绑定
- 父/母鸟头像：优先使用 avatarPhotoId 缩略图，否则按性别选择默认图
- 统计标签：eventCount 显示"窝数"，totalHatch 显示"出壳数"

事件处理
- 点击 .pair-body 区域触发 onClick(pair)

样式映射
- 头像尺寸：bavatar.sm
- 中间符号：pair-x
- 统计标签：t-stage、t-breed

```mermaid
flowchart TD
Start(["进入 pairCard"]) --> Init["解析 father/mother 基本信息"]
Init --> BuildAvatars["生成左右头像 + × 符号"]
BuildAvatars --> BuildMeta["生成名称行 + 统计标签"]
BuildMeta --> BindClick{"是否提供 onClick?"}
BindClick --> |是| AddListener["为 .pair-body 添加 click 监听并传入 pair"]
BindClick --> |否| Skip["不绑定事件"]
AddListener --> ReturnNode["返回 DOM 节点"]
Skip --> ReturnNode
```

**图示来源**
- [card.js:63-88](file://client/js/components/card.js#L63-L88)
- [components.css:53-58](file://client/css/components.css#L53-58)
- [components.css:61-81](file://client/css/components.css#L61-L81)

**章节来源**
- [card.js:63-88](file://client/js/components/card.js#L63-L88)
- [components.css:53-58](file://client/css/components.css#L53-58)
- [components.css:61-81](file://client/css/components.css#L61-L81)

### stageItem 阶段时间线项
职责
- 渲染单个繁殖阶段条目：标签徽章、日期、内容、操作按钮（编辑/删除）
- 根据阶段类型动态设置标签颜色与圆点颜色

数据绑定
- tagId 映射到 tagName（由页面传入），未找到时使用"阶段"
- 条件渲染：content、eggCount、hatchCount

事件处理
- 内置编辑与删除按钮，具体业务逻辑由页面侧在后续步骤中绑定

样式映射
- 阶段类型颜色：t-stage-egg/incubate/hatch/bedding/peek/leave/independent
- 圆点颜色：colorMap 中定义

**版本55.1视觉改进**
- **按钮尺寸升级**：操作按钮从28px增大到36px，显著提升触摸目标的可访问性
- **图标缩放优化**：SVG图标从14px放大到16px，增强视觉清晰度和识别度
- **玻璃拟态设计**：采用var(--glass-bg)背景色和var(--glass-border)边框，营造现代感视觉效果
- **间距优化**：按钮间距从6px调整到10px，提供更好的操作区域划分
- **无障碍支持**：新增aria-label属性，支持屏幕阅读器辅助功能

```mermaid
flowchart TD
Start(["进入 stageItem"]) --> MapColor["根据 tagName 匹配 colorMap"]
MapColor --> BuildTL["构建时间线节点<br/>圆点 + 卡片头 + 内容 + 操作区"]
BuildTL --> RenderExtra{"是否存在 eggCount/hatchCount?"}
RenderExtra --> |是| AppendExtra["追加额外统计行"]
RenderExtra --> |否| SkipExtra["跳过"]
AppendExtra --> ReturnNode["返回 DOM 节点"]
SkipExtra --> ReturnNode
```

**图示来源**
- [card.js:90-127](file://client/js/components/card.js#L90-L127)
- [components.css:67-75](file://client/css/components.css#L67-L75)

**章节来源**
- [card.js:90-127](file://client/js/components/card.js#L90-L127)
- [components.css:67-75](file://client/css/components.css#L67-L75)

## 依赖关系分析
- 页面层依赖 Card 模块进行渲染
- Card 模块依赖全局 esc 工具进行文本转义
- 样式层依赖 variables.css 中的语义色与渐变变量
- 图片资源路径遵循统一接口规范

```mermaid
graph LR
Home["home.js"] --> Card["card.js"]
Knowledge["knowledge.js"] --> Card
Breeding["breeding.js"] --> Card
BirdDetail["bird-detail.js"] --> Card
BreedingDetail["breeding-detail.js"] --> Card
Card --> Esc["esc 工具"]
Card --> CSS["components.css"]
CSS --> Var["variables.css"]
```

**图示来源**
- [home.js:100-106](file://client/js/pages/home.js#L100-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- [bird-detail.js:241-266](file://client/js/pages/bird-detail.js#L241-L266)
- [breeding-detail.js:74-120](file://client/js/pages/breeding-detail.js#L74-L120)
- [card.js:129-131](file://client/js/components/card.js#L129-L131)
- [components.css:8-82](file://client/css/components.css#L8-L82)
- [variables.css:31-57](file://client/css/variables.css#L31-L57)

**章节来源**
- [card.js:129-131](file://client/js/components/card.js#L129-L131)
- [components.css:8-82](file://client/css/components.css#L8-L82)
- [variables.css:31-57](file://client/css/variables.css#L31-L57)

## 性能考虑
- 批量渲染：页面层对大量卡片使用 innerHTML 拼接与一次性插入，减少重排重绘
- 动画延迟：通过 animationDelay 错开入场动画，提升感知流畅度
- 图片加载：使用缩略图接口降低首屏带宽压力
- 防抖搜索：输入框使用 setTimeout 防抖，避免频繁请求
- 事件委托：对于复杂列表可考虑事件委托以减少监听器数量（当前实现为每个卡片单独绑定，适合中小规模数据）
- **版本55.1优化**：增大的触摸目标减少了误触概率，提升了移动端用户体验

## 故障排查指南
常见问题与定位要点
- 头像不显示：检查 avatarPhotoId 是否为空，确认缩略图接口路径是否正确
- 标签颜色异常：核对 sex/status/tagId 值是否在映射范围内，确认对应 class 已应用
- 点击无效：确认 onClick 回调是否传入，以及页面层是否正确注册路由跳转
- 文本乱码或脚本注入：确认所有用户输入均经过 esc 转义
- **时间线按钮问题**：检查tl-edit-btn和tl-del-btn的事件绑定是否正确，确认玻璃拟态样式变量是否正常加载

**章节来源**
- [card.js:9-16](file://client/js/components/card.js#L9-L16)
- [card.js:129-131](file://client/js/components/card.js#L129-L131)
- [home.js:100-106](file://client/js/pages/home.js#L100-L106)
- [knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- [breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)

## 结论
Card 组件以轻量工厂函数为核心，结合语义化 class 与 CSS 变量，实现了高内聚、低耦合的卡片渲染体系。通过统一的 esc 转义保障安全性，配合页面层的异步加载与交互逻辑，形成清晰的数据流与事件流。**版本55.1的视觉改进显著提升了时间线操作按钮的可访问性和用户体验**，包括增大的触摸目标、优化的图标尺寸、现代化的玻璃拟态设计以及完善的无障碍支持。建议在大数据量场景下引入虚拟滚动或分页，并对事件绑定采用事件委托进一步优化性能。

## 附录：使用与扩展示例

### 使用示例
- 首页鸟只列表
  - 调用 birdCard 渲染每条记录，点击跳转到鸟详情
  - 参考路径：[home.js:100-106](file://client/js/pages/home.js#L100-L106)
- 知识库列表
  - 调用 knowledgeCard 渲染每条记录，点击跳转到知识详情
  - 参考路径：[knowledge.js:96-100](file://client/js/pages/knowledge.js#L96-L100)
- 繁殖列表
  - 调用 pairCard 渲染每对配对，点击跳转到最近事件或新建繁殖
  - 参考路径：[breeding.js:31-39](file://client/js/pages/breeding.js#L31-L39)
- 鸟详情时间线
  - 调用 stageItem 渲染阶段条目，并根据 tagId 映射显示阶段名称与颜色
  - 参考路径：[bird-detail.js:241-266](file://client/js/pages/bird-detail.js#L241-L266)
- 繁殖详情时间线
  - 调用 stageItem 渲染阶段条目，并在页面上绑定编辑/删除逻辑
  - 参考路径：[breeding-detail.js:74-120](file://client/js/pages/breeding-detail.js#L74-L120)

### 自定义扩展方法
- 新增卡片类型
  - 在 card.js 中添加新的渲染函数，遵循现有签名与返回 DOM 节点的约定
  - 在 components.css 中定义新卡片的布局与标签样式
  - 在 variables.css 中补充新的语义色或渐变变量
- 扩展阶段类型
  - 在 stageItem 的 colorMap 中增加新的阶段名称与颜色映射
  - 在 components.css 中为新阶段类型添加对应的标签渐变样式
- 扩展标签映射
  - 在 Card 模块顶部维护 SEX_LABEL、STATUS_LABEL 等映射表，便于集中管理
- 安全加固
  - 对所有用户输入使用 esc 转义后再插入 DOM
  - 避免使用 innerHTML 直接拼接不可信字符串，必要时改用文本节点
- **版本55.1扩展指南**
  - 如需修改时间线操作按钮样式，建议使用var(--glass-bg)和var(--glass-border)变量保持一致的玻璃拟态风格
  - 按钮尺寸应保持在36px以上以确保良好的触摸体验
  - SVG图标尺寸建议维持在16px以保证清晰的视觉效果
  - 务必保留aria-label属性以维持无障碍访问支持

**章节来源**
- [card.js:5-134](file://client/js/components/card.js#L5-L134)
- [components.css:61-81](file://client/css/components.css#L61-L81)
- [variables.css:31-57](file://client/css/variables.css#L31-L57)