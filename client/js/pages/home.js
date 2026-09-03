/* 首页 —— 鸟只列表：Header + 三态筛选(含计数) + 搜索 + 卡片列表 + FAB
 * 页面 ID: s0, 背景 bg-1
 * 加载时自动触发"在养"筛选（交互规范 §6.4）。
 */
const HomePage = (() => {
  let currentStatus = 'keeping';
  let breedTagId = '';
  let search = '';
  let statusCounts = { keeping: 0, transferred: 0, deceased: 0 };

  async function render(root, params, query) {
    const page = document.createElement('div');
    page.className = 'fade-in';

    page.innerHTML = `
      <!-- Header 栏（UED §6.1） -->
      <div class="page-header home-header">
        <div class="header-left">
          <div class="header-logo">
            <img src="assets/img/mascot.webp" alt="" style="width:28px;height:28px;object-fit:contain"/>
          </div>
          <span class="header-title pname">萌宠档案</span>
        </div>
        <button class="header-search-btn" id="searchToggle" aria-label="搜索">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
        </button>
      </div>
      <!-- 搜索框（可收起，覆盖在 Tab 上方） -->
      <div class="search-wrap" id="searchWrap" style="position:absolute;top:100px;left:16px;right:16px;z-index:81;max-height:0;overflow:hidden;transition:max-height .35s ease">
        <input class="finput" id="searchInput" placeholder="搜索昵称或脚环号" style="margin-top:8px"/>
      </div>
      <!-- 三态筛选 Tab（含计数） -->
      <div class="in-app-nav" id="statusNav" style="position:absolute;top:100px;left:0;right:0;z-index:80;padding:8px 16px">
        <div class="ian-row" id="statusTabs">
          <button class="tab" data-status="keeping">在养 <span class="tab-count" id="countKeeping">0</span></button>
          <button class="tab" data-status="transferred">已转 <span class="tab-count" id="countTransferred">0</span></button>
          <button class="tab" data-status="deceased">安息 <span class="tab-count" id="countDeceased">0</span></button>
        </div>
      </div>
      <div class="content" id="homeContent" style="top:155px">
        <div class="list-section">
          <div id="birdList" class="bird-list"></div>
        </div>
        <a class="fab" href="#/bird/new" aria-label="新增">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
        </a>
        <div class="mascot" aria-hidden="true">
          <img src="assets/img/mascot.webp" alt="萌宠吉祥物" />
        </div>
      </div>`;
    root.appendChild(page);

    const tabs = page.querySelectorAll('#statusTabs .tab[data-status]');
    const searchToggle = page.querySelector('#searchToggle');
    const searchWrap = page.querySelector('#searchWrap');
    const searchInput = page.querySelector('#searchInput');

    function setActive(status) {
      tabs.forEach((t) => t.classList.toggle('active', t.getAttribute('data-status') === status));
    }

    function updateCounts() {
      const el = (id) => page.querySelector('#' + id);
      if (el('countKeeping')) el('countKeeping').textContent = statusCounts.keeping;
      if (el('countTransferred')) el('countTransferred').textContent = statusCounts.transferred;
      if (el('countDeceased')) el('countDeceased').textContent = statusCounts.deceased;
    }

    async function loadCounts() {
      try {
        const all = await window.API.get('/birds', { status: 'all' });
        statusCounts = { keeping: 0, transferred: 0, deceased: 0 };
        (all || []).forEach((b) => {
          if (b.status === 'keeping') statusCounts.keeping++;
          else if (b.status === 'transferred') statusCounts.transferred++;
          else if (b.status === 'deceased') statusCounts.deceased++;
        });
        updateCounts();
      } catch (_) { /* 计数失败不影响列表 */ }
    }

    async function load() {
      console.log('[home] load() 开始，status:', currentStatus);
      const content = page.querySelector('#homeContent');
      content.innerHTML = '<div class="list-section"><div id="birdList" class="bird-list" style="padding:20px 0;text-align:center;color:var(--text-light)">加载中…</div></div>';
      try {
        console.log('[home] 调用 API...');
        const data = await window.API.get('/birds', { status: currentStatus, breedTagId, search });
        console.log('[home] API 返回:', data);
        const newList = page.querySelector('#birdList');
        if (!newList) {
          console.error('[home] #birdList 未找到');
          return;
        }
        if (!data || data.length === 0) {
          const emptyMsg = search ? '未找到相关内容' : '这里还没有鸟';
          const emptyDesc = search ? '试试其他关键词' : '点击右下角 + 添加第一只鹦鹉';
          newList.innerHTML = `<div class="empty-state"><div class="empty-state-title">${emptyMsg}</div><div class="empty-state-desc">${emptyDesc}</div></div>`;
        } else {
          newList.innerHTML = '';
          data.forEach((b, i) => {
            const card = window.Card.birdCard(b, (bird) => { window.Router.go(`/bird/${bird.id}`); });
            card.style.animation = `fadeIn .3s ease both`;
            card.style.animationDelay = (i * 40) + 'ms';
            newList.appendChild(card);
          });
        }
      } catch (err) {
        console.error('[home] 捕获错误:', err);
        console.error('[home] 错误消息:', err.message);
        console.error('[home] 错误代码:', err.code);
        console.error('[home] 是否离线:', err.offline);
        const newList = page.querySelector('#birdList');
        if (newList) {
          if (err.offline) {
            newList.innerHTML = '<div style="text-align:center;padding:60px 0;color:var(--text-light)">无网络连接<br/><span style="font-size:13px">请连接网络后重试</span></div>';
          } else {
            newList.innerHTML = '<div style="text-align:center;padding:60px 0;color:var(--text-light)">加载失败 (代码:' + (err.code || '未知') + ')<br/><button class="btn-primary" id="retryBtn" style="margin-top:12px">重试</button></div>';
            const retryBtn = newList.querySelector('#retryBtn');
            if (retryBtn) retryBtn.addEventListener('click', load);
          }
        }
      }
    }

    tabs.forEach((t) => t.addEventListener('click', () => {
      currentStatus = t.getAttribute('data-status');
      setActive(currentStatus);
      load();
    }));
    searchToggle.addEventListener('click', () => {
      const isOpen = searchWrap.classList.toggle('open');
      searchWrap.style.maxHeight = isOpen ? '60px' : '0';
      // 搜索展开时，Tab 下移
      const nav = page.querySelector('#statusNav');
      const content = page.querySelector('#homeContent');
      if (isOpen) {
        nav.style.top = '155px';
        content.style.top = '210px';
        searchInput.focus();
      } else {
        nav.style.top = '100px';
        content.style.top = '155px';
      }
    });
    let debounce;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounce);
      debounce = setTimeout(() => { search = searchInput.value.trim(); load(); }, 350);
    });

    // 初始：加载计数 + 自动筛选"在养"
    loadCounts();
    setActive(currentStatus);
    load();
  }

  return { render };
})();

window.HomePage = HomePage;
