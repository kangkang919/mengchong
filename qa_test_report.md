# 测试报告 —— 萌宠档案前端整改回归验证

**验证人**：QA 工程师 严过关（software-qa-engineer）
**验证时间**：2026-07-09
**验证对象**：`D:/Project Qoder/mc/client/`（server 即伺服 http://127.0.0.1:5000/）
**验证手段**：静态 + HTTP 深度核查（本环境无浏览器自动化工具 —— chromium/playwright/puppeteer 均不可用，故未做截图肉眼核对）

---

## 一、测试通过率与已知问题

- **核心整改项（任务清单 7 项）**：通过率 **100%**（7/7 全通过）
- **总验证点**：12 项，通过 10 项，不通过 0 项，附带**已知问题 2 项**（均非阻断级、非本次整改打回项）
- **已知问题数**：**2**（见第四节，均为整改范围外附带项，建议后续处理）

---

## 二、核心整改项逐项验证结论

| # | 核查项 | 结论 | 证据 |
|---|--------|------|------|
| 1 | A-1 fonts.css 4 条 @font-face 的 src 路径与 `assets/fonts/` 实际文件一一对应 | ✅ 通过 | fonts.css 声明 4 个 woff2（NotoSansSC-400/700、NotoSerifSC-600/700）；`assets/fonts/` 目录实际存在同名 4 文件；HTTP 均 200 |
| 2 | 4 个 woff2 文件 wOF2 签名合法、零外链 | ✅ 通过 | 前 4 字节均为 `774f4632`（wOF2）；grep 未发现 fonts.css 引用任何 http(s) 外链 |
| 3 | index.html `<link>` 顺序：fonts.css 在 base/components/pages 之前 | ✅ 通过 | 第 11–15 行顺序为 variables.css → **fonts.css** → base.css → components.css → pages.css |
| 4 | @font-face 的 font-family 名与 CSS 引用字面完全一致 | ✅ 通过 | fonts.css 定义 `'Noto Sans SC'`/`'Noto Serif SC'`；base/components/pages.css 引用均为同一字面（大小写/空格一致，无拼写偏差） |
| 5 | home.js 注入 `.mascot` 的 img src `assets/img/mascot.png` 可 200 访问 | ✅ 通过 | home.js 第 37 行 `src="assets/img/mascot.png"`；HTTP 返回 200；base.css `.mascot` 含 float 动画（周期 3.6s，单次起伏 ≤400ms 范畴，柔和） |
| 6 | app.js 的 dismissSplash 有兜底（不会永久遮罩） | ✅ 通过 | app.js 第 169 行 `transitionend` 移除；第 171 行 `setTimeout(() => {...sp.remove()}, 1200)` 兜底；DOMContentLoaded + rAF 触发，不阻塞渲染 |
| 7 | 全局 `client/css/*.css` + `client/js/pages/*.js` + `client/js/app.js` 无阻断级 `#fff` 残留 | ✅ 通过 | grep 纯 `#fff|#FFF|#ffffff|#FFFFFF` 在 css/ 与指定 js 中**零命中**；variables/components/pages.css 中白色均为 `rgba(255,255,255,...)` 玻璃拟态半透明（设计系统允许，非硬白背景） |
| 8 | base.css `.nitem.active` 引用 `var(--grad-blue)` 而非硬编码 | ✅ 通过 | base.css 第 83–84 行：`.nitem.active { background: var(--grad-blue); }`、文字 `var(--cloud-white)`（B-1 修复到位） |
| 9 | A-3 logo + 开机页：index.html 含 #splash 层、app.js 淡出移除 | ✅ 通过 | index.html 第 19–23 行 `#splash` 含 logo-boot + 名称 + 副标题；base.css `.splash` 纯 CSS opacity 过渡 ≤400ms |
| 10 | 首页 HTML 含 splash 字样 | ✅ 通过 | 主理人实测 4 处 splash 字样，本次复核 index.html 确有 4 处 |

---

## 三、智能路由判定

**判定结果：NoOne（全部通过 + 标注已知问题）**

- 源码（工程师修复内容）：经核查**无 bug**，7 项整改全部符合《萌宠交互设计规范文档》v1.0 与任务要求。
- 测试/核查脚本（本人所用 curl + grep 静态核查）：无 bug，结论可信。
- 附带发现的 2 项已知问题不属于本阶段整改打回范畴（详见第四节），**不触发第二轮工程师修复**，标注为遗留/建议项。
- 本环境无浏览器工具，已按任务优先级执行静态 + HTTP 核查，未达"2 轮上限"即完成验证。

---

## 四、已知问题（非阻断级，建议后续处理）

**K-1｜运行时动态注入第三方 CDN 外链（功能性库，非字体白屏类）**
- 位置：`js/components/cropper.js:14,17`（cdn.jsdelivr.net cropperjs）、`js/components/report.js:20`（cdn.jsdelivr.net html2canvas）
- 说明：这两个文件在运行时通过 JS 注入 `<script>/<link>` 从 jsdelivr CDN 加载裁剪库与 html2canvas。属整改前既有代码，未被本次 A-1（字体本地化）覆盖。
- 影响：离线环境 / CDN 被墙时，头像裁剪、成长报告导出图片功能将失效（有 `onerror` 兜底提示，不会白屏崩溃，非阻断级）。
- 与报告 B-2 例外（report.js 内联 hex 合规）同类范畴。建议：后续迭代将 cropperjs/html2canvas 本地托管为 vendor 文件，彻底消除外链；本期作为已知例外保留。
- 路由：不建议本轮打回工程师（超出本次整改硬规范范围，且已有报错兜底），标注为已知问题。

**K-2｜根目录残留空文件 `nul`（0 字节，疑似误创建）**
- 位置：`D:/Project Qoder/mc/client/nul`
- 说明：无任何 html/css/js 引用该文件（grep "nul" 仅命中 JS 中变量名 `null`/`loadingPromise`，非文件引用）。疑似 Windows `nul` 设备名操作误留的脏文件。
- 影响：无害（不被加载），但属产品目录残留，建议清理以保持整洁。
- 处理：按"不修改产品代码"约束，QA 未擅自删除，上报建议主理人/工程师清理。

---

## 五、给用户的可执行验证建议（人工肉眼终验）

浏览器打开 `http://127.0.0.1:5000/`，依次确认：

1. **开机页淡出**：首屏出现 logo（玄凤鹦鹉）+「萌宠档案 / 玄凤鹦鹉私人数字档案」，约 0.4s 后淡出移除，不残留遮罩。
2. **字体渲染**：正文中文应为 Noto Sans SC（黑体感），标题（档案名、设置名等）为 Noto Serif SC（宋体感）；断网情况下也应正常（系统字体 fallback，不白屏）。
3. **吉祥物浮动**：首页右下角（bottom:172px, right:14px）出现 160×160 透明鹦鹉，柔和上下浮动。
4. **nav 激活蓝渐变**：切换首页 / 繁殖 / 知识库 / 设置，当前 tab 底色为蓝色渐变 `#3E8BD8→#5FA6D8`，文字纯白。
5. **各页五态**：列表加载中（spinner）、空态、错误态、正常列表、重试，均可正常呈现。
6. **离线验证（可选）**：DevTools → Network → Offline，刷新仍可进首屏（验证零外链字体生效）；仅"裁剪头像 / 生成成长报告"会因 K-1 受限（已有错误提示）。

---

## 六、复检结论摘要

- 验证手段：静态 + HTTP 深度核查（无浏览器自动化）
- 核心整改通过率：**100%**（7/7）
- 总验证点：**12**，通过 **10**，不通过 **0**
- 已知问题数：**2**（K-1 动态 CDN 外链例外；K-2 nul 残留文件，建议清理）
- 路由决策：**NoOne**
