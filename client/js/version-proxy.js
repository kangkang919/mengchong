/* ============================================================
 * version-proxy.js — ESM 端的版本号中间层
 * ------------------------------------------------------------
 * 背景：
 *  - version.js 必须是「纯普通脚本」（无 export），因为 Service Worker
 *    通过 importScripts('version.js') 加载它，而 importScripts 不支持
 *    ESM 语法；一旦 version.js 含 export，SW 注册会在解析阶段直接失败。
 *  - 但 app.js 以 <script type="module"> 加载，需要用 ESM `import` 获取
 *    APP_VERSION。普通脚本无法直接被 ESM import（没有 export 会报语法错误）。
 *
 * 职责：
 *  - 本文件是 ESM 模块，仅做一件事：从全局变量 APP_VERSION（由 index.html
 *    以 <script src="version.js"> 加载后挂到 window）读取版本号并 re-export。
 *  - 真正的版本号「单一来源」仍然是 version.js，本文件不持有任何业务值，
 *    避免产生第二个真相、导致版本漂移。
 *
 * 使用：
 *  - app.js: `import { APP_VERSION } from './version-proxy.js';`
 *  - sw.js : 不变，仍用 `importScripts('version.js')` 后直接读 APP_VERSION。
 * ============================================================ */
const APP_VERSION = (typeof window !== 'undefined' && window.APP_VERSION) ? String(window.APP_VERSION) : '0';
export { APP_VERSION };
export default APP_VERSION;
