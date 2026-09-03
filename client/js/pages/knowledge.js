/* 知识库列表页 —— s2, 背景 bg-6
 * 分类 Tab + 搜索 + 知识卡列表 + FAB。
 */
const KnowledgePage = (() => {
  let categoryTagId = '';
  let search = '';

  async function render(root, params, query) {
    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <!-- Header 栏 -->
      <div class="page-header home-header">
        <div class="header-left">
          <span class="header-title pname">知识库</span>
        </div>
        <button class="header-search-btn" id="searchToggle" aria-label="搜索">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
        </button>
      </div>
      <!-- 搜索框（可收起） -->
      <div class="search-wrap" id="searchWrap" style="position:absolute;top:100px;left:16px;right:16px;z-index:81;max-height:0;overflow:hidden;transition:max-height .35s ease">
        <input class="finput" id="searchInput" placeholder="搜索标题或正文" style="margin-top:8px"/>
      </div>
      <!-- 分类筛选 Tab -->
      <div class="in-app-nav" id="catNav" style="position:absolute;top:100px;left:0;right:0;z-index:80;padding:8px 16px">
        <div class="ian-row" id="catTabs" style="display:flex;gap:8px;flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;scroll-behavior:smooth;scrollbar-width:none;-ms-overflow-style:none;padding:2px 0"></div>
      </div>
      <div class="content" id="kbContent" style="top:155px">
        <div id="kbList" class="kb-list"></div>
        <a class="fab" href="#/knowledge/new" aria-label="新建知识">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
        </a>
      </div>`;
    root.appendChild(page);

    // 分类 Tab
    const tabsWrap = page.querySelector('#catTabs');
    tabsWrap.appendChild(makeTab('全部', '', true));
    const cats = await window.API.get('/tags', { category: 'knowledge_category' });
    cats.forEach((c) => tabsWrap.appendChild(makeTab(c.name, c.id, false)));

    function makeTab(label, id, active) {
      const b = document.createElement('button');
      b.className = 'tab' + (active ? ' active' : '');
      b.textContent = label;
      b.addEventListener('click', () => {
        tabsWrap.querySelectorAll('.tab').forEach((x) => x.classList.remove('active'));
        b.classList.add('active');
        categoryTagId = id;
        load();
      });
      return b;
    }

    const searchInput = page.querySelector('#searchInput');
    const searchWrap = page.querySelector('#searchWrap');
    const searchToggle = page.querySelector('#searchToggle');
    const kbContent = page.querySelector('#kbContent');

    // 搜索框展开/收起
    searchToggle.addEventListener('click', () => {
      const isOpen = searchWrap.classList.toggle('open');
      searchWrap.style.maxHeight = isOpen ? '60px' : '0';
      // 搜索展开时，Tab 下移
      const nav = page.querySelector('#catNav');
      if (isOpen) {
        nav.style.top = '155px';
        kbContent.style.top = '210px';
        searchInput.focus();
      } else {
        nav.style.top = '100px';
        kbContent.style.top = '155px';
      }
    });

    let debounce;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounce);
      debounce = setTimeout(() => { search = searchInput.value.trim(); load(); }, 350);
    });

    async function load() {
      StateView.show(root, 'loading');
      try {
        const data = await window.API.get('/knowledge', { categoryTagId, search });
        root.innerHTML = '';
        root.appendChild(page);
        const list = page.querySelector('#kbList');
        if (!data || !data.length) {
          const emptyMsg = search ? '未找到相关内容' : '还没有收藏';
          const emptyDesc = search ? '试试其他关键词' : '点击右下角 + 添加知识';
          list.innerHTML = `<div class="empty-state"><div class="empty-state-title">${emptyMsg}</div><div class="empty-state-desc">${emptyDesc}</div></div>`;
        } else {
          list.innerHTML = '';
          data.forEach((k, i) => {
            const card = window.Card.knowledgeCard(k, (kb) => window.Router.go(`/knowledge/${kb.id}`));
            card.style.animation = 'fadeIn .3s ease both'; card.style.animationDelay = (i * 40) + 'ms';
            list.appendChild(card);
          });
        }
      } catch (err) {
        root.innerHTML = '';
        root.appendChild(page);
        const e = err.offline ? StateView.render('offline') : StateView.render('error', { onRetry: load });
        e.style.position = 'absolute'; Object.assign(e.style, { top: '200px', left: 0, right: 0, bottom: '100px' });
        page.querySelector('#kbList').appendChild(e);
      }
    }
    load();
  }

  return { render };
})();

window.KnowledgePage = KnowledgePage;
