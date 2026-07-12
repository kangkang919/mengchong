/* ============================================================
 * state-view.js —— 五态组件：加载中 / 有数据 / 空状态 / 错误 / 无网络
 * 每页/组件必须覆盖这五种状态（PRD §10.6 / 交互规范 §十）。
 * ============================================================ */
const StateView = (() => {
  /**
   * 渲染一个状态区
   * @param {string} type 'loading' | 'empty' | 'error' | 'offline'
   * @param {object} opts { title, desc, onRetry, icon }
   */
  function render(type, opts = {}) {
    const wrap = document.createElement('div');
    wrap.className = 'state-view fade-in';
    if (type === 'loading') {
      wrap.innerHTML = `
        <div class="spinner"></div>
        <div class="state-text">${opts.title || '加载中…'}</div>`;
    } else if (type === 'skeleton') {
      // 骨架屏：用于列表加载
      wrap.innerHTML = `
        <div class="skeleton-card"></div>
        <div class="skeleton-card"></div>
        <div class="skeleton-card"></div>`;
    } else if (type === 'empty') {
      wrap.innerHTML = `
        <div class="empty-illu">
          <svg viewBox="0 0 64 64" width="84" height="84" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20 40a8 8 0 1 1 0-16 8 8 0 0 1 0 16Z" opacity=".5"/>
            <path d="M44 46a6 6 0 1 1 0-12 6 6 0 0 1 0 12Z" opacity=".5"/>
            <path d="M20 44l8-6M44 50l-8-6"/>
          </svg>
        </div>
        <div class="state-title">${opts.title || '暂无内容'}</div>
        <div class="state-text">${opts.desc || '点击下方按钮开始记录吧'}</div>
        ${opts.actionBtn ? `<button class="btn-primary state-action" style="margin-top:16px">${opts.actionBtn.text}</button>` : ''}`;
      if (opts.actionBtn && opts.actionBtn.onClick) {
        wrap.querySelector('.state-action').addEventListener('click', opts.actionBtn.onClick);
      }
    } else if (type === 'error') {
      wrap.innerHTML = `
        <div class="empty-illu" style="color:var(--status-deceased)">
          <svg viewBox="0 0 64 64" width="84" height="84" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="32" cy="32" r="22"/>
            <path d="M22 22l20 20M42 22L22 42"/>
          </svg>
        </div>
        <div class="state-title">${opts.title || '加载失败'}</div>
        <div class="state-text">${opts.desc || '请检查网络后重试'}</div>
        ${opts.onRetry ? '<button class="btn-primary state-retry">重试</button>' : ''}`;
      if (opts.onRetry) {
        wrap.querySelector('.state-retry').addEventListener('click', opts.onRetry);
      }
    } else if (type === 'offline') {
      wrap.innerHTML = `
        <div class="empty-illu">
          <svg viewBox="0 0 64 64" width="80" height="80" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M8 24a28 28 0 0 1 48 0"/><path d="M16 34a18 18 0 0 1 32 0"/><path d="M24 44a8 8 0 0 1 16 0"/><path d="M32 52v.5"/>
            <path d="M10 10l44 44"/>
          </svg>
        </div>
        <div class="state-title">无网络连接</div>
        <div class="state-text">请连接网络后重试</div>`;
    }
    return wrap;
  }

  /** 便捷：把 page-root 的内层 content 替换为某状态 */
  function show(container, type, opts) {
    const el = render(type, opts);
    el.style.cssText = 'position:absolute;top:70px;left:0;right:0;bottom:100px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 24px;text-align:center;';
    container.innerHTML = '';
    container.appendChild(el);
  }

  return { render, show };
})();

window.StateView = StateView;
