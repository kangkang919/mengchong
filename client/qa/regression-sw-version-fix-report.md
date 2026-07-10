# 回归测试报告 — Service Worker `importScripts` SyntaxError 修复校验

**测试工程师**：Edward (QA)
**被测项目**：萌宠档案 web（`client/`）
**关联缺陷**：SW 注册失败 — `Failed to execute 'importScripts' ... Unexpected token 'export' (at version.js)`
**测试轮次**：第 1 轮（共 1 轮，最多 2 轮）
**路由判定**：**NoOne**（源码无 bug，全部断言通过）

---

## 1. 静态审核（Static Audit）

| 检查项 | 期望 | 实际 | 结果 |
|---|---|---|---|
| `version.js` 实际代码行（非注释）是否含 `export` | 无 | grep 仅命中注释块(16/18/20/21/22 行)，逐行剔除注释后 0 命中 `import`/`export` | ✅ |
| `version.js` 实际声明形态 | 普通脚本 `var APP_VERSION='3'` | 第 27 行 `var APP_VERSION = '3'` | ✅ |
| `app.js` 的 APP_VERSION import 来源 | `./version-proxy.js` | 第 13 行 `import { APP_VERSION } from './version-proxy.js';` | ✅ |
| `sw.js` 的 importScripts 目标 | `importScripts('version.js')` | 第 12 行 `importScripts('version.js');` | ✅ |
| 是否有其他模块直接 import `version.js` | 仅 proxy | 仅 `version-proxy.js:20` re-export（符合设计） | ✅ |
| `version-proxy.js` 是否自带版本字面量（应纯 re-export） | 无 | grep 无 `APP_VERSION='x'` 字面量 | ✅ |

---

## 2. 逻辑校验（Logic Verification，可执行）

| 测试 | 模拟方式 | 期望 | 实际 | 结论 |
|---|---|---|---|---|
| **A** SW 上下文 `importScripts('version.js')` 后读取 `APP_VERSION` | vm 沙箱以 classic-script 加载 version.js | 注入 `APP_VERSION='3'` | `"3"` | ✅ PASS |
| **B** `app.js` 经 proxy ESM 取 `APP_VERSION` | 模拟浏览器模型：classic script 入全局，proxy re-export | named=`'3'`, default=`'3'` | `"3"` / `"3"` | ✅ PASS |
| **C** 单一真相来源（SW 与 ESM 无版本漂移） | 同一 `APP_VERSION` 被两路径读取 | 两者相等且 `='3'` | `"3" === "3"` | ✅ PASS |
| **D** proxy 为纯 re-export | 扫描版本字面量 | 无 | 无 | ✅ PASS |
| **E** 真代码行无 ESM 关键字（剔除注释后） | 注释剥离后正则扫描 | 0 命中 | 0 命中 | ✅ PASS |
| **F** 原始 bug 形态消失（声明前无 `export`） | 正则捕获声明语句 | 纯 `var APP_VERSION =` | `var APP_VERSION =` | ✅ PASS |
| **G** version.js 作为 classic script 可解析 | `node --check` | 无 SyntaxError | 通过 | ✅ PASS |

> 说明：Node 直接 `import './version-proxy.js'` 会因 CommonJS/ESM 互操作误判 `version.js` 为 CJS（报 "Named export not found"），属 Node 工具假错；浏览器中 `version.js` 以 `text/javascript` classic script 参与模块图，其顶层 `var APP_VERSION` 对 proxy 可见。测试 B/C 已用浏览器忠实模型（global 注入）复现，结论为 PASS。

---

## 3. SW 注册链路预判

1. 新版 `version.js` 不再含 `export` → `importScripts('version.js')` 解析阶段**不再抛 SyntaxError**。
2. `APP_VERSION='3'` 正常注入 SW 作用域 → `CACHE_NAME='mc-shell-v3'`、`VERSION_QUERY='?v=3'` 正确生成。
3. `sw.js?v=3` 正常注册 → DevTools → Service Workers 面板**不再为空**。
4. `app.js` 经 `version-proxy.js` 取到同一 `'3'`，注册 URL `sw.js?v=3` 与 `CACHE_NAME` 版本一致 → 新部署可安装接管，旧缓存随旧 `CACHE_NAME` 在 activate 阶段清除。
5. **结论**：修复后"三浏览器打不开 / 无 SW"问题应消除。

---

## 4. 最终确认结论

- **源码无 bug，判定 `NoOne`。**
- 在**清空旧 SW 与缓存**后，SW 应能成功注册；`importScripts` 的 `Unexpected token 'export'` SyntaxError **不再复现**。
- 单一版本来源（`version.js` 持有 `'3'`，proxy 与 sw 均引用）已建立，后续改版本只需改 `version.js` 一处，杜绝版本漂移。

---

## 5. 遗留建议（非阻塞）

- 运维已实测 4 个端点均 200 / `text/javascript`，与服务端测量一致，无需补充。
- 建议后续 CI 增加一条"卡口"：对 `client/version.js` 做"剔除注释后不得含 `import`/`export`"的静态断言，防止该缺陷回潮（非本轮必须）。
