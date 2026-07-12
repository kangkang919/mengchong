/* ============================================================
 * version.js — 全站唯一的发布版本号（单一事实来源）
 * ------------------------------------------------------------
 * 作用：彻底解决 SW 缓存版本错乱问题。
 *  - 之前 ?v= 查询串是硬编码在 index.html / app.js / sw.js 里的
 *    魔法数字（?v=2 / ?v=3），改资源经常漏改、漏同步，导致旧
 *    缓存字节被持续命中（本次事故根因）。
 *  - 现在所有地方都从本文件读取 APP_VERSION，保证：
 *      1) 预缓存键（含 ?v=）与运行时请求键 100% 一致；
 *      2) SW 注册 URL、缓存清单、CACHE_NAME 三者永远同版本。
 *
 * 如何发布新版本：
 *  - 自动：部署脚本用 build 时间戳覆盖 APP_VERSION（见 vX_build.py）。
 *  - 手动：直接改下面的字符串即可；全局自动同步，无需逐个文件改。
 *
 * 重要：本文件必须保持「纯普通脚本」形态，不能包含任何 `export`。
 *  - Service Worker 通过 importScripts('version.js') 以普通脚本方式加载，
 *    importScripts 不支持 ESM 语法，一旦发现 `export` 关键字会在解析阶段
 *    直接抛出 SyntaxError（Failed to execute 'importScripts' ... Unexpected
 *    token 'export'），导致 SW 注册彻底失败。
 *  - 需要 ESM import 的代码（app.js）请改用 client/js/version-proxy.js，
 *    由该中间层对 APP_VERSION 做 re-export，从而保证「单一来源 + 双模式兼容」。
 * ============================================================ */
'use strict';

/** 应用发布版本号（仅静态资源缓存使用）。部署时由构建脚本注入最新值。 */
var APP_VERSION = '46';
