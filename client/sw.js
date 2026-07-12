/* 萌宠档案 Service Worker —— 仅缓存应用壳（HTML/JS/CSS/图标/PWA 资源）
 * 业务数据（API）一律不缓存，每次从后端获取。
 *
 * 缓存版本策略（v3 起）：
 *  - 版本号统一来自 version.js 的 APP_VERSION，避免过去 ?v= 散落在多文件
 *    导致漏改 / 不同步而命中旧字节（本次事故根因）。
 *  - CACHE_NAME 内含 APP_VERSION；版本号变化即生成全新缓存键，activate 阶段
 *    自动删除全部旧缓存，确保新字节生效。
 *  - 预缓存清单由 SHELL_ASSETS_BASE 与 APP_VERSION 在 install 时拼出，
 *    保证缓存键（含 ?v=）与运行时请求键完全一致。
 */
importScripts('version.js');

const VERSION = (typeof APP_VERSION !== 'undefined' && APP_VERSION) ? String(APP_VERSION) : '0';
// 缓存键随版本号变化；版本不同即视为全新部署，旧缓存全部清除。
const CACHE_NAME = 'mc-shell-v' + VERSION;
const VERSION_QUERY = '?v=' + VERSION;

// 预缓存资源基线（相对路径，不含版本查询串）
const SHELL_ASSETS_BASE = [
  './',
  './index.html',
  './version.js',
  './manifest.json',
  './css/variables.css',
  './css/fonts.css',
  './css/base.css',
  './css/components.css',
  './css/pages.css',
  './js/app.js',
  './js/router.js',
  './js/store.js',
  './js/api.js',
  './js/components/card.js',
  './js/components/tag-input.js',
  './js/components/photo-upload.js',
  './js/components/cropper.js',
  './js/components/modal.js',
  './js/components/state-view.js',
  './js/components/report.js',
  './js/pages/home.js',
  './js/pages/bird-detail.js',
  './js/pages/bird-form.js',
  './js/pages/breeding.js',
  './js/pages/breeding-detail.js',
  './js/pages/knowledge.js',
  './js/pages/knowledge-detail.js',
  './js/pages/settings.js',
  './js/pages/tags.js',
  './assets/icons/icon-192.png',
  './assets/icons/icon-512.png',
  './assets/icons/maskable-512.png',
  './assets/img/default-avatar.webp'
];

// 为每个静态资源追加当前版本查询串，确保缓存键与运行时请求一致
const SHELL_ASSETS = SHELL_ASSETS_BASE.map((url) => url + VERSION_QUERY);

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(SHELL_ASSETS.map((url) => new Request(url, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.action === 'skipWaiting') {
    self.skipWaiting();
  }
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  const url = new URL(req.url);
  // API 请求：始终走网络（不缓存业务数据）
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(fetch(req).catch(() => new Response(JSON.stringify({ code: -1, message: '网络错误' }), {
      status: 503,
      headers: { 'Content-Type': 'application/json' }
    })));
    return;
  }
  // 静态资源（JS/CSS/HTML/图标）：Stale-While-Revalidate + 网络兜底。
  // 关键修复：不再纯 Cache First。若缓存中是一份损坏/不完整的字节流（如本次
  // app.js SyntaxError），纯 Cache First 会永久返回坏字节，连硬刷新都无法自愈。
  // 改为：优先返回缓存以满足首屏速度，同时后台用 cache:'reload' 拉取服务器最新
  // 字节并刷新缓存；若缓存缺失则回退网络。网络成功即保证新部署可生效。
  //
  // 注意：缓存键以「含 ?v= 的完整 URL」为准。APP_VERSION 变化时，运行时请求
  // 的是 ?v=<新版本>，预缓存写入的也是 ?v=<新版本>，两者天然一致；旧的 ?v= 键
  // 留存的坏字节随所属 CACHE_NAME 被 activate 清除，从源头杜绝版本错乱。
  if (req.method !== 'GET') return;
  event.respondWith(
    caches.match(req).then((cached) => {
      const networkFetch = fetch(req, { cache: 'reload' })
        .then((resp) => {
          if (resp && resp.status === 200) {
            const cloned = resp.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(req, cloned));
          }
          return resp;
        })
        .catch(() => cached);
      // 有缓存：先返回缓存，后台更新；无缓存：等网络
      return cached || networkFetch;
    })
  );
});
