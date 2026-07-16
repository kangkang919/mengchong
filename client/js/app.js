/* ============================================================
 * app.js —— 应用入口
 * 初始化路由、挂载底部导航高亮、全局 Toast、网络监听、SW 注册。
 * ============================================================ */
'use strict';

import { Router } from './router.js';
import { Store } from './store.js';
import { API } from './api.js';
// 单一版本来源：经 version-proxy.js 读取 version.js 的 APP_VERSION。
// version.js 必须是纯普通脚本（SW 的 importScripts 不支持 ESM），故 ESM
// 侧通过本中间层 re-export 获取，保证版本号单一来源且与 sw.js 完全一致。
import { APP_VERSION } from './version-proxy.js';

// 预加载组件模块（挂载全局变量）
import './components/state-view.js';
import './components/card.js';
import './components/tag-input.js';
import './components/photo-upload.js';
import './components/cropper.js';
import './components/modal.js';
import './components/report.js';

/* ---------- 认证状态管理 ---------- */
// 登录状态缓存（内存变量，刷新即清空）
window._authChecked = false;
window._currentUser = null;

// 检查登录状态（仅首次请求 API，后续用缓存）
async function checkAuth() {
  if (window._authChecked) return true;
  try {
    const data = await window.API.get('/auth/me');
    window._currentUser = data;
    window._authChecked = true;
    return true;
  } catch (e) {
    window._authChecked = false;
    window._currentUser = null;
    return false;
  }
}
window.checkAuth = checkAuth;

  /* ---------- 全局 Toast ---------- */
  function toast(message, duration = 2600) {
    const root = document.getElementById('toast-root');
    if (!root) return;
    const el = document.createElement('div');
    el.className = 'toast';
    el.textContent = message;
    root.appendChild(el);
    setTimeout(() => {
      el.classList.add('toast-out');
      setTimeout(() => el.remove(), 300);
    }, duration);
  }
  window.toast = toast;

  /* ---------- 网络状态条 ---------- */
  function updateNetBar() {
    const bar = document.getElementById('netbar');
    if (!bar) return;
    if (navigator.onLine) {
      bar.hidden = true;
    } else {
      bar.hidden = false;
    }
  }
  window.addEventListener('online', updateNetBar);
  window.addEventListener('offline', updateNetBar);

  /* ---------- 底部导航高亮 ---------- */
  function highlightNav(path) {
    const items = document.querySelectorAll('.bottom-nav .nitem');
    let active = 'home';
    if (path.startsWith('/breeding')) active = 'breeding';
    else if (path.startsWith('/knowledge')) active = 'knowledge';
    else if (path.startsWith('/settings')) active = 'settings';
    else active = 'home';
    items.forEach((it) => {
      it.classList.toggle('active', it.getAttribute('data-tab') === active);
    });
  }
  window.highlightNav = highlightNav;

  /* ---------- 背景图切换 ---------- */
  function setBackground(bgFile) {
    const el = document.getElementById('bgPhoto');
    if (el) {
      el.style.backgroundImage = `url('assets/img/${bgFile}.webp')`;
    }
  }
  window.setBackground = setBackground;

  /* ---------- 主题切换（亮色/暗色） ---------- */
  // localStorage key: mc-theme，值: 'light' | 'dark'
  function applyTheme(theme) {
    if (theme === 'dark') {
      document.documentElement.setAttribute('data-theme', 'dark');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
  }
  function getTheme() {
    try { return localStorage.getItem('mc-theme') || 'light'; } catch(e) { return 'light'; }
  }
  function setTheme(theme) {
    try { localStorage.setItem('mc-theme', theme); } catch(e) {}
    applyTheme(theme);
  }
  // 启动时立即应用（在路由之前）
  applyTheme(getTheme());
  window.setTheme = setTheme;
  window.getTheme = getTheme;

  /* ---------- 路由注册 ---------- */
  function registerRoutes() {
    // 懒加载页面模块
    const pages = {
      login: () => import('./pages/login.js'),
      home: () => import('./pages/home.js'),
      birdDetail: () => import('./pages/bird-detail.js'),
      birdForm: () => import('./pages/bird-form.js'),
      breeding: () => import('./pages/breeding.js'),
      breedingDetail: () => import('./pages/breeding-detail.js'),
      knowledge: () => import('./pages/knowledge.js'),
      knowledgeDetail: () => import('./pages/knowledge-detail.js'),
      settings: () => import('./pages/settings.js'),
      tags: () => import('./pages/tags.js'),
    };

    const TAB_BG = { home: 'bg-1', breeding: 'bg-5', knowledge: 'bg-6', settings: 'bg-7' };

    // 登录页（无需认证）
    Router.add('/login', (p, q) => loadPage('login', 'bg-1', pages.login, p, q));

    // 业务路由（需认证，由 setBeforeEach 守卫）
    Router.add('/', (p, q) => loadPage('home', TAB_BG.home, pages.home, p, q));
    Router.add('/bird/new', (p, q) => loadPage('birdForm', 'bg-3', pages.birdForm, p, q));
    Router.add('/bird/:id', (p, q) => loadPage('birdDetail', 'bg-2', pages.birdDetail, p, q));
    Router.add('/bird/:id/edit', (p, q) => loadPage('birdForm', 'bg-3', pages.birdForm, p, q));
    Router.add('/breeding', (p, q) => loadPage('breeding', TAB_BG.breeding, pages.breeding, p, q));
    Router.add('/breeding/new', (p, q) => loadPage('breedingDetail', TAB_BG.breeding, pages.breedingDetail, p, q, true));
    Router.add('/breeding/:id', (p, q) => loadPage('breedingDetail', TAB_BG.breeding, pages.breedingDetail, p, q));
    Router.add('/knowledge', (p, q) => loadPage('knowledge', TAB_BG.knowledge, pages.knowledge, p, q));
    Router.add('/knowledge/new', (p, q) => loadPage('knowledgeDetail', TAB_BG.knowledge, pages.knowledgeDetail, p, q, true));
    Router.add('/knowledge/:id', (p, q) => loadPage('knowledgeDetail', TAB_BG.knowledge, pages.knowledgeDetail, p, q));
    Router.add('/knowledge/:id/edit', (p, q) => loadPage('knowledgeDetail', TAB_BG.knowledge, pages.knowledgeDetail, p, q));
    Router.add('/settings', (p, q) => loadPage('settings', TAB_BG.settings, pages.settings, p, q));
    Router.add('/settings/tags', (p, q) => loadPage('tags', TAB_BG.settings, pages.tags, p, q));

    Router.setNotFound(() => loadPage('home', TAB_BG.home, pages.home, {}, {}));

    // 路由守卫：未登录时拦截所有非 /login 路由
    Router.setBeforeEach(async (path, query) => {
      // 登录页无需认证，隐藏底部导航
      const bottomNav = document.getElementById('bottomNav');
      if (path === '/login') {
        if (bottomNav) bottomNav.style.display = 'none';
        return true;
      }
      // 业务页面显示底部导航
      if (bottomNav) bottomNav.style.display = '';
      // 检查登录状态
      const ok = await checkAuth();
      if (!ok) {
        // 未登录，跳转登录页
        if (!window.location.hash.includes('/login')) {
          window.location.hash = '#/login';
        }
        return false;
      }
      return true;
    });
  }

  let loadingPromise = null;
  const PAGE_GLOBALS = {
    home: 'HomePage',
    birdDetail: 'BirdDetailPage',
    birdForm: 'BirdFormPage',
    breeding: 'BreedingPage',
    breedingDetail: 'BreedingDetailPage',
    knowledge: 'KnowledgePage',
    knowledgeDetail: 'KnowledgeDetailPage',
    settings: 'SettingsPage',
    tags: 'TagsPage',
  };

  async function loadPage(key, bg, loader, params, query, isNew) {
    highlightNav(window.location.hash.slice(1) || '/');
    setBackground(bg);
    const root = document.getElementById('page-root');
    root.innerHTML = '<div class="content" style="display:flex;align-items:center;justify-content:center;color:var(--text-light)">加载中…</div>';
    try {
      const mod = await loader();
      root.innerHTML = '';
      // 兼容两种模式：ES Module export 或 IIFE window 挂载
      const globalName = PAGE_GLOBALS[key];
      const render = mod.render || mod.default || (globalName && window[globalName]?.render);
      if (typeof render === 'function') {
        render(root, params, query, { isNew: !!isNew });
      } else {
        console.error('页面模块没有导出 render 函数:', key, mod, globalName, window[globalName]);
        root.innerHTML = '<div class="content" style="padding-top:120px;text-align:center;color:var(--text-light)">页面加载失败：未找到渲染函数</div>';
      }
    } catch (err) {
      console.error('页面加载失败', err);
      root.innerHTML = '<div class="content" style="padding-top:120px;text-align:center;color:var(--text-light)">页面加载失败，请重试</div>';
    }
  }

  /* ---------- 全局 fetch 错误包装：网络断开提示 ---------- */
  window.addEventListener('offline', () => toast('已离线，部分功能需联网'));

  /* ---------- SW 注册 ---------- */
  // 关键修复（缓存版本错乱）：SW 注册 URL 与 CACHE_NAME 都带 APP_VERSION，
  // version.js 改变即同时改变二者，保证新部署的 SW 一定能安装并接管页面，
  // 旧 SW / 旧缓存（归属旧 CACHE_NAME）会在 activate 阶段被清除。
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('sw.js?v=' + APP_VERSION).then((reg) => {
        // 如果有新的 SW 等待，强制立即激活
        reg.addEventListener('updatefound', () => {
          const newSW = reg.installing;
          if (newSW) {
            newSW.addEventListener('statechange', () => {
              if (newSW.state === 'installed' && navigator.serviceWorker.controller) {
                // 新 SW 已安装且旧 SW 还在控制页面，强制跳过等待
                newSW.postMessage({ action: 'skipWaiting' });
              }
            });
          }
        });
      }).catch(() => {/* 忽略，离线能力降级 */});
    });
  }

  /* ---------- 启动 ---------- */
  function dismissSplash() {
    const sp = document.getElementById('splash');
    if (!sp || sp.classList.contains('is-hidden')) return;
    // 纯 CSS 淡出（见 base.css .splash），动画结束后移出 DOM，不阻塞渲染
    sp.classList.add('is-hidden');
    sp.addEventListener('transitionend', () => sp.remove(), { once: true });
    // 兜底：若 transitionend 未触发也强制移除
    setTimeout(() => { if (sp.parentNode) sp.remove(); }, 2400);
  }
  window.dismissSplash = dismissSplash;

  /* ---------- 兜底安全网：splash 绝对不能卡死 ---------- */
  // 任何原因（脚本加载失败、模块抛错、transitionend 未触发）导致 dismissSplash
  // 未执行时，保证开机页最终被移除，避免遮挡底部导航与应用。
  function forceRemoveSplash() {
    const sp = document.getElementById('splash');
    if (sp && sp.parentNode) sp.remove();
  }
  // 全局错误兜底：模块顶层抛错会冒泡到 window.error，此时仍尝试清理 splash
  window.addEventListener('error', forceRemoveSplash);
  window.addEventListener('unhandledrejection', forceRemoveSplash);
  // 硬兜底：无论发生什么，2.4s 后强制移除 splash（与 dismissSplash 的兜底时间一致）
  setTimeout(forceRemoveSplash, 2400);

  // 注意：app.js 以 <script type="module"> 方式加载（deferred），
  // 模块代码执行时 DOMContentLoaded 早已触发，若再监听该事件将永远不会被调用，
  // 导致 splash 永久停留在 DOM 中遮挡应用。因此直接在模块顶层执行启动序列。
  try {
    updateNetBar();
    registerRoutes();
    Router.start();
  } catch (err) {
    // 启动序列异常不应影响 splash 淡出（已由上面的全局兜底处理）
    console.error('启动序列异常', err);
  }
  // 首屏 DOM 就绪后延迟淡出开机页（停留 2 秒，动画 0.8 秒）
  setTimeout(() => dismissSplash(), 2000);

