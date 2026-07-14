# 标签输入组件 (TagInput)

<cite>
**本文引用的文件**   
- [client/js/components/tag-input.js](file://client/js/components/tag-input.js)
- [client/css/components.css](file://client/css/components.css)
- [client/js/pages/bird-form.js](file://client/js/pages/bird-form.js)
- [client/js/pages/tags.js](file://client/js/pages/tags.js)
- [server/routes/tags.py](file://server/routes/tags.py)
- [server/services/tag_service.py](file://server/services/tag_service.py)
</cite>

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
10. [附录：使用示例与配置](#附录使用示例与配置)

## 简介
本文件面向萌宠档案项目的“标签输入组件（TagInput）”，系统性说明其在前端的选择、新建、编辑、删除、搜索与自动完成能力，以及与表单系统的集成方式。文档同时覆盖数据结构、键盘导航、验证规则、重复检测、样式定制、无障碍访问、性能优化等主题，并提供完整的使用示例与代码片段路径，帮助开发者快速上手并安全扩展。

## 项目结构
TagInput 作为通用前端组件，被多个页面复用；后端提供统一的标签增删改查接口，服务层负责数据校验、引用计数与级联替换逻辑。

```mermaid
graph TB
subgraph "前端"
A["bird-form.js<br/>鸟类表单"] --> C["tag-input.js<br/>标签输入组件"]
B["tags.js<br/>标签管理页"] --> D["API 调用 /tags"]
C --> D
end
subgraph "后端"
E["routes/tags.py<br/>REST 路由"] --> F["services/tag_service.py<br/>业务逻辑"]
end
D --> E
E --> F
```

图表来源
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/pages/tags.js:26-58](file://client/js/pages/tags.js#L26-L58)
- [client/js/components/tag-input.js:26-87](file://client/js/components/tag-input.js#L26-L87)
- [server/routes/tags.py:12-44](file://server/routes/tags.py#L12-L44)
- [server/services/tag_service.py:14-123](file://server/services/tag_service.py#L14-L123)

章节来源
- [client/js/components/tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-L129)
- [server/routes/tags.py:1-44](file://server/routes/tags.py#L1-L44)
- [server/services/tag_service.py:1-123](file://server/services/tag_service.py#L1-L123)

## 核心组件
- 组件职责
  - 展示指定分类下的已有标签列表，支持多选/单选切换与高亮显示。
  - 支持在组件内直接新建标签，创建成功后自动加入列表并可立即选中。
  - 暴露 API：获取已选值、刷新渲染、设置初始值。
- 关键特性
  - 分类过滤：按 category 拉取对应标签集合。
  - 长度限制：maxChars 控制新建标签名长度。
  - 多选上限：maxSelect 控制最大可选数量。
  - 事件回调：onChange 返回当前已选 tagId 列表或单个 ID。
- 对外方法
  - el：组件根节点，可插入到任意容器。
  - getSelected()：返回已选 tagId 数组。
  - getSelectedId()：单选时返回单个 ID，多选时返回数组。
  - refresh()：重新渲染标签列表。
  - setValue(v)：以编程方式设置已选项。

章节来源
- [client/js/components/tag-input.js:17-96](file://client/js/components/tag-input.js#L17-L96)

## 架构总览
TagInput 通过统一 API 与后端交互，后端路由将请求分发至服务层，服务层执行数据校验、去重、引用计数与级联更新。

```mermaid
sequenceDiagram
participant UI as "TagInput 组件"
participant API as "前端 API 封装"
participant RT as "后端路由 tags.py"
participant SV as "服务层 tag_service.py"
UI->>API : GET /tags?category=...
API-->>UI : 返回标签列表 [{id,name,refCount,...}]
UI->>API : POST /tags {name, category, maxChars}
API->>RT : POST /tags
RT->>SV : create_tag(name, category, maxChars)
SV-->>RT : 返回新标签对象
RT-->>API : 成功响应
API-->>UI : 新标签对象
UI->>API : PUT /tags/ : id {name}
API->>RT : PUT /tags/ : id
RT->>SV : rename_tag(id, name)
SV-->>RT : 返回更新后的标签
RT-->>API : 成功响应
API-->>UI : 成功
UI->>API : DELETE /tags/ : id?confirm=true
API->>RT : DELETE /tags/ : id
RT->>SV : delete_tag(id, confirm)
SV-->>RT : 返回删除结果(含是否替换为未知)
RT-->>API : 成功响应
API-->>UI : 成功
```

图表来源
- [client/js/components/tag-input.js:26-87](file://client/js/components/tag-input.js#L26-L87)
- [server/routes/tags.py:12-44](file://server/routes/tags.py#L12-L44)
- [server/services/tag_service.py:30-100](file://server/services/tag_service.py#L30-L100)

## 详细组件分析

### 组件类图与接口
```mermaid
classDiagram
class TagInput {
+create(opts) Promise~object~
+el : HTMLElement
+getSelected() string[]
+getSelectedId() string|string[]|null
+refresh() void
+setValue(v) void
}
class BirdFormPage {
+render(root, params, query)
}
class TagsPage {
+render(root, params, query)
}
BirdFormPage --> TagInput : "实例化并使用"
TagsPage --> TagInput : "间接使用(管理页)"
```

图表来源
- [client/js/components/tag-input.js:17-96](file://client/js/components/tag-input.js#L17-L96)
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-L129)

章节来源
- [client/js/components/tag-input.js:1-103](file://client/js/components/tag-input.js#L1-L103)
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/pages/tags.js:1-129](file://client/js/pages/tags.js#L1-L129)

### 添加标签流程
- 用户在新建输入框中输入名称，点击“添加”或按回车触发提交。
- 前端校验非空与长度后，调用后端创建接口。
- 后端进行同类型同名去重与长度校验，若存在则返回已有记录，否则创建新标签。
- 前端收到响应后，将新标签加入本地列表并自动选中，随后触发 onChange。

```mermaid
flowchart TD
Start(["开始"]) --> Input["输入标签名"]
Input --> Validate["前端校验：非空且不超过 maxChars"]
Validate --> |不通过| Toast["提示错误"]
Validate --> |通过| Post["POST /tags"]
Post --> ServerCheck{"后端校验"}
ServerCheck --> |重复| ReturnExisting["返回已有标签"]
ServerCheck --> |合法| CreateNew["创建新标签"]
CreateNew --> UpdateLocal["本地追加新标签并选中"]
ReturnExisting --> UpdateLocal
UpdateLocal --> Render["重新渲染"]
Render --> Change["触发 onChange(selected)"]
Change --> End(["结束"])
Toast --> End
```

图表来源
- [client/js/components/tag-input.js:65-87](file://client/js/components/tag-input.js#L65-L87)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-L47)

章节来源
- [client/js/components/tag-input.js:54-87](file://client/js/components/tag-input.js#L54-L87)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-L47)

### 删除标签流程（含引用处理）
- 当删除标签时，后端计算引用计数。
- 若有引用且未确认，返回需要确认的提示；确认后执行级联替换为系统保留的【未知】标签。
- 无引用则直接删除。

```mermaid
flowchart TD
S(["开始"]) --> CheckRef["查询引用计数"]
CheckRef --> HasRef{"是否有引用?"}
HasRef --> |否| Delete["直接删除"]
HasRef --> |是| Confirm["提示确认并检查 confirm 参数"]
Confirm --> |取消| Abort["中止"]
Confirm --> |确认| Replace["级联替换为【未知】"]
Replace --> Delete
Delete --> Done(["完成"])
Abort --> Done
```

图表来源
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-L100)
- [server/routes/tags.py:37-44](file://server/routes/tags.py#L37-L44)

章节来源
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-L100)
- [server/routes/tags.py:37-44](file://server/routes/tags.py#L37-L44)

### 编辑标签流程
- 在标签管理页中，点击编辑按钮进入行内编辑模式。
- 修改名称后提交，后端校验非空、长度与同类型唯一性。
- 成功后刷新列表。

```mermaid
sequenceDiagram
participant U as "用户"
participant T as "TagsPage"
participant A as "API"
participant R as "routes/tags.py"
participant S as "tag_service.py"
U->>T : 点击编辑
T->>U : 显示行内输入框
U->>T : 输入新名称并提交
T->>A : PUT /tags/ : id {name}
A->>R : 转发请求
R->>S : rename_tag(id, name)
S-->>R : 返回更新后的标签
R-->>A : 成功响应
A-->>T : 成功
T->>T : 刷新列表
```

图表来源
- [client/js/pages/tags.js:81-99](file://client/js/pages/tags.js#L81-L99)
- [server/routes/tags.py:28-35](file://server/routes/tags.py#L28-35)
- [server/services/tag_service.py:50-66](file://server/services/tag_service.py#L50-L66)

章节来源
- [client/js/pages/tags.js:81-99](file://client/js/pages/tags.js#L81-L99)
- [server/routes/tags.py:28-35](file://server/routes/tags.py#L28-35)
- [server/services/tag_service.py:50-66](file://server/services/tag_service.py#L50-L66)

### 选择与多选逻辑
- 单选：点击标签切换选中状态，再次点击取消。
- 多选：点击标签增加或移除选中项，超过 maxSelect 时提示上限。
- 组件内部维护 selected 数组，并在每次变更后触发 onChange。

```mermaid
flowchart TD
Click["点击标签"] --> Mode{"多选模式?"}
Mode --> |是| InSel{"已在选中集?"}
InSel --> |是| Remove["从选中集中移除"]
InSel --> |否| Limit{"是否达到 maxSelect?"}
Limit --> |是| Toast["提示最多选择 N 个"]
Limit --> |否| Add["加入选中集"]
Mode --> |否| Toggle["切换选中/取消"]
Remove --> Render["重新渲染"]
Add --> Render
Toggle --> Render
Render --> Change["触发 onChange(selected)"]
Toast --> Render
```

图表来源
- [client/js/components/tag-input.js:38-48](file://client/js/components/tag-input.js#L38-L48)

章节来源
- [client/js/components/tag-input.js:38-48](file://client/js/components/tag-input.js#L38-L48)

### 搜索与自动完成
- 当前实现未内置搜索与自动完成功能。
- 建议方案：在 ti-list 上方增加输入框，监听 input 事件对 allTags 进行前端过滤，动态渲染匹配结果；如需服务端模糊搜索，可增加 GET /tags?category=&q= 接口。

[本节为概念性建议，不涉及具体源码]

### 键盘导航与快捷键
- 新建输入框支持 Enter 键提交。
- 标签按钮为原生 button 元素，具备默认焦点行为；可在后续增强 Tab 导航与方向键操作以提升可访问性。

章节来源
- [client/js/components/tag-input.js:83](file://client/js/components/tag-input.js#L83)

### 验证规则与重复检测
- 前端校验：非空、长度不超过 maxChars。
- 后端校验：
  - 非空与长度限制。
  - 同类型同名去重：若存在则返回已有标签对象。
  - 重命名时排除自身进行唯一性校验。
  - 预设标签不可删除。
  - 删除有引用标签时需确认，并将引用字段替换为系统保留的【未知】标签。

章节来源
- [client/js/components/tag-input.js:65-81](file://client/js/components/tag-input.js#L65-L81)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-L47)
- [server/services/tag_service.py:50-66](file://server/services/tag_service.py#L50-L66)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-L100)

### 数据结构与存储格式
- 标签对象字段（由服务层返回）：
  - id：全局唯一标识，形如 tag_{category}_{hash}_{timestamp}。
  - name：标签名称。
  - category：分类，如 breed/genotype/breeding_stage/knowledge_category。
  - is_preset：是否为预设标签。
  - max_chars：该分类允许的最大字符数。
  - created_at/updated_at：时间戳。
  - refCount：引用计数（由 list_tags 动态计算）。
- 表单绑定：
  - 品种字段：单值 tagId。
  - 基因型字段：多值 tagId 数组，保存为 JSON 字符串。

章节来源
- [server/services/tag_service.py:14-22](file://server/services/tag_service.py#L14-L22)
- [server/services/tag_service.py:30-47](file://server/services/tag_service.py#L30-L47)
- [client/js/pages/bird-form.js:238-240](file://client/js/pages/bird-form.js#L238-L240)

### 样式定制与主题适配
- 组件使用 CSS 变量与通用样式类，便于主题化。
- 主要样式类：
  - .tag-input：组件根容器。
  - .ti-list：标签列表容器。
  - .tag-chip：标签按钮，包含 active 状态样式。
  - .ti-new：新建输入区域。
- 可通过覆盖 CSS 变量或自定义类名实现主题适配。

章节来源
- [client/css/components.css:83-94](file://client/css/components.css#L83-L94)

### 与表单系统集成与数据绑定
- 在鸟类表单中：
  - 品种字段使用单选模式，value 传入当前 bird.breedTagId。
  - 基因型字段使用多选模式，value 传入解析后的数组，onChange 中截断至上限。
- 保存时将单值直接写入，多值序列化为 JSON 字符串。

章节来源
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/pages/bird-form.js:238-240](file://client/js/pages/bird-form.js#L238-L240)

### 无障碍访问与屏幕阅读器兼容
- 当前实现未显式设置 aria-* 属性或 role。
- 建议：
  - 为标签按钮添加 aria-pressed 表示选中状态。
  - 为新建输入框添加 aria-label 与 aria-describedby。
  - 为列表容器添加 role="listbox"，并为每个标签设置 role="option"。
  - 确保键盘可聚焦与顺序合理。

[本节为改进建议，不涉及具体源码]

### 性能优化与大数据量处理策略
- 当前实现一次性加载所有标签并全量渲染，适合中小规模数据。
- 大数据量优化建议：
  - 分页或虚拟滚动渲染。
  - 前端缓存标签列表并按 category 索引。
  - 搜索采用节流与防抖，必要时引入服务端模糊搜索。
  - 避免频繁 DOM 重建，使用增量更新。

[本节为通用指导，不涉及具体源码]

## 依赖关系分析
- 前端依赖
  - TagInput 依赖 window.API 进行网络请求。
  - bird-form.js 与 knowledge-detail.js 等页面通过 window.TagInput.create 初始化组件。
- 后端依赖
  - routes/tags.py 定义 REST 路由，调用 services/tag_service.py 执行业务逻辑。
  - tag_service.py 依赖数据库连接与配置常量（如 RESERVED_UNKNOWN_TAG_ID）。

```mermaid
graph LR
BI["bird-form.js"] --> TI["tag-input.js"]
KD["knowledge-detail.js"] --> TI
TI --> API["window.API"]
API --> RT["routes/tags.py"]
RT --> SV["services/tag_service.py"]
```

图表来源
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/components/tag-input.js:26-87](file://client/js/components/tag-input.js#L26-L87)
- [server/routes/tags.py:12-44](file://server/routes/tags.py#L12-L44)
- [server/services/tag_service.py:14-123](file://server/services/tag_service.py#L14-L123)

章节来源
- [client/js/pages/bird-form.js:153-157](file://client/js/pages/bird-form.js#L153-L157)
- [client/js/components/tag-input.js:26-87](file://client/js/components/tag-input.js#L26-L87)
- [server/routes/tags.py:12-44](file://server/routes/tags.py#L12-L44)
- [server/services/tag_service.py:14-123](file://server/services/tag_service.py#L14-L123)

## 性能考虑
- 减少不必要的 DOM 重建：在大量标签场景下，优先采用局部更新。
- 缓存策略：按 category 缓存标签列表，避免重复请求。
- 搜索优化：前端过滤时使用节流/防抖；后端模糊搜索需分页返回。
- 渲染优化：虚拟列表或按需加载，避免首屏卡顿。

[本节为通用指导，不涉及具体源码]

## 故障排查指南
- 新建失败
  - 检查前端非空与长度校验提示。
  - 查看后端返回的错误信息（如长度超限、重复名称）。
- 删除异常
  - 若提示需要确认，请携带 confirm=true 参数。
  - 若为预设标签，将无法删除，仅可改名。
- 引用丢失
  - 删除带引用的标签会将其引用替换为【未知】，检查相关实体字段是否已更新。

章节来源
- [client/js/components/tag-input.js:65-81](file://client/js/components/tag-input.js#L65-L81)
- [server/services/tag_service.py:69-100](file://server/services/tag_service.py#L69-L100)
- [server/routes/tags.py:37-44](file://server/routes/tags.py#L37-L44)

## 结论
TagInput 提供了简洁易用的标签选择与新建能力，配合后端完善的校验与引用管理机制，能够稳定支撑萌宠档案中的多场景标签需求。建议在现有基础上补充搜索与自动完成、完善无障碍属性，并根据数据规模实施性能优化策略。

## 附录：使用示例与配置

### 基础用法（单选）
- 在鸟类表单中，品种字段使用单选模式，传入 value 为当前 tagId。
- 参考路径：[client/js/pages/bird-form.js:153-155](file://client/js/pages/bird-form.js#L153-L155)

### 多选用法（基因型）
- 在鸟类表单中，基因型字段使用多选模式，传入 value 为数组，onChange 中截断至上限。
- 参考路径：[client/js/pages/bird-form.js:155-157](file://client/js/pages/bird-form.js#L155-L157)

### 知识库分类（单选）
- 在知识详情页面，分类字段使用单选模式，传入 value 为当前 tagId。
- 参考路径：[client/js/pages/knowledge-detail.js:132](file://client/js/pages/knowledge-detail.js#L132)

### 高级配置
- allowCreate：是否允许在组件内新建标签（默认 true）。
- multiple：是否多选（默认 true）。
- maxSelect：多选上限（默认较大值，可按需调整）。
- maxChars：新建标签名长度限制（由分类决定）。
- onChange：选择变更回调，返回已选 tagId 列表或单个 ID。

章节来源
- [client/js/components/tag-input.js:17-22](file://client/js/components/tag-input.js#L17-L22)
- [client/js/components/tag-input.js:90-96](file://client/js/components/tag-input.js#L90-L96)