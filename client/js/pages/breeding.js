/* 繁殖列表页 —— s1 / sBreedDetail 共用背景 bg-5
 * 按配对分组：公鸟×母鸟、繁殖次数、出壳总数。
 */
const BreedingPage = (() => {
  async function render(root, params, query) {
    StateView.show(root, 'loading');
    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <div class="page-title">
        <span class="pt-name">繁殖档案</span>
      </div>
      <div class="content" style="top:108px">
        <div id="pairList" class="breeding-list"></div>
        <a class="fab" href="#/breeding/new" aria-label="新建繁殖">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
        </a>
      </div>`;
    try {
      const pairs = await window.API.get('/pairs');
      root.innerHTML = '';
      root.appendChild(page);
      const list = page.querySelector('#pairList');
      if (!pairs || !pairs.length) {
        const e = document.createElement('div');
        e.className = 'empty-state';
        e.innerHTML = '<div class="empty-state-title">还没有配对记录</div><div class="empty-state-desc">点击右下角 + 创建第一对繁殖</div>';
        e.style.position = 'absolute'; Object.assign(e.style, { top: '50%', left: '50%', transform: 'translate(-50%, -50%)' });
        list.appendChild(e);
      } else {
        pairs.forEach((p, i) => {
          const card = window.Card.pairCard(p, (pair) => {
            const id = (p.events && p.events[0] && p.events[0].id) || p.pairKey;
            if (p.events && p.events[0]) window.Router.go(`/breeding/${p.events[0].id}`);
            else window.Router.go(`/breeding/new?pair=${encodeURIComponent(p.pairKey)}`);
          });
          card.style.animation = 'fadeIn .3s ease both'; card.style.animationDelay = (i * 40) + 'ms';
          list.appendChild(card);
        });
      }
    } catch (err) {
      console.error('[breeding] 捕获错误:', err);
      console.error('[breeding] 错误消息:', err.message);
      root.innerHTML = '';
      root.appendChild(page);
      const pairList = page.querySelector('#pairList');
      if (pairList) {
        pairList.style.position = 'relative';
        pairList.style.minHeight = '400px';
        const e = err.offline
          ? StateView.render('offline')
          : StateView.render('error', { onRetry: () => render(root, params, query) });
        e.style.position = 'absolute';
        e.style.top = '50%';
        e.style.left = '50%';
        e.style.transform = 'translate(-50%, -50%)';
        e.style.width = '100%';
        e.style.textAlign = 'center';
        pairList.appendChild(e);
      }
    }
  }
  return { render };
})();

window.BreedingPage = BreedingPage;
