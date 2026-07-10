/* 标签管理页 —— s3 内页, 背景 bg-7
 * 按类型分组：品种 / 基因型 / 繁殖阶段 / 知识库分类；编辑 + 删除（有引用提示）。
 */
const TagsPage = (() => {
  const GROUPS = [
    { category: 'breed', label: '品种标签', maxChars: 6 },
    { category: 'genotype', label: '基因型标签', maxChars: 6 },
    { category: 'breeding_stage', label: '繁殖阶段标签', maxChars: 4 },
    { category: 'knowledge_category', label: '知识库分类', maxChars: 6 },
  ];

  async function render(root, params, query) {
    StateView.show(root, 'loading');
    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="#/settings">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <span class="pt-name">标签管理</span>
      </div>
      <div class="content" id="tagGroups" style="top:108px"></div>`;
    try {
      const all = await window.API.get('/tags');
      root.innerHTML = '';
      root.appendChild(page);
      const container = page.querySelector('#tagGroups');
      GROUPS.forEach((g) => {
        const tags = all.filter((t) => t.category === g.category);
        const block = document.createElement('div');
        block.className = 'tag-group';
        block.innerHTML = `<div class="tg-head">${g.label}（≤${g.maxChars}字）</div><div id="grp-${g.category}"></div>`;
        container.appendChild(block);
        const grp = block.querySelector(`#grp-${g.category}`);
        tags.forEach((t) => grp.appendChild(rowHtml(t, g)));
        // 新建
        const addRow = document.createElement('div');
        addRow.className = 'tag-row';
        addRow.innerHTML = `
          <input class="finput" placeholder="新建标签" maxlength="${g.maxChars}"/>
          <button class="tr-edit" style="color:var(--text-mid)">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
          </button>`;
        grp.appendChild(addRow);
        const input = addRow.querySelector('input');
        addRow.querySelector('button').addEventListener('click', async () => {
          const name = input.value.trim();
          if (!name) return;
          try {
            await window.API.post('/tags', { name, category: g.category, maxChars: g.maxChars });
            window.toast('已添加');
            render(root, params, query);
          } catch (e) { window.toast(e.message || '创建失败'); }
        });
        input.addEventListener('keydown', (e) => { if (e.key === 'Enter') addRow.querySelector('button').click(); });
      });
    } catch (err) {
      root.innerHTML = '';
      root.appendChild(StateView.render('error', { onRetry: () => render(root, params, query) }));
    }

    function rowHtml(t, g) {
      const row = document.createElement('div');
      row.className = 'tag-row';
      row.innerHTML = `
        <span class="tr-name">${window.Card.esc(t.name)}</span>
        <span class="tr-count">引用 ${t.refCount || 0}</span>
        <button class="tr-edit">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.12 2.12 0 0 1 3 3L12 15l-4 1 1-4Z"/></svg>
        </button>
        <button class="tr-del">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
        </button>`;
      row.querySelector('.tr-edit').addEventListener('click', () => startEdit(row, t, g));
      row.querySelector('.tr-del').addEventListener('click', () => doDelete(t));
      return row;
    }

    function startEdit(row, t, g) {
      row.innerHTML = `
        <input class="finput" value="${window.Card.esc(t.name)}" maxlength="${g.maxChars}"/>
        <button class="tr-edit" style="color:var(--status-keeping)">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M20 6 9 17l-5-5"/></svg>
        </button>
        <button class="tr-del" style="color:var(--text-light)">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
        </button>`;
      const input = row.querySelector('input');
      const commit = async () => {
        const name = input.value.trim();
        if (!name) return;
        try { await window.API.put(`/tags/${t.id}`, { name }); window.toast('已重命名'); render(root, params, query); }
        catch (e) { window.toast(e.message || '失败'); }
      };
      input.addEventListener('keydown', (e) => { if (e.key === 'Enter') commit(); });
      row.querySelector('.tr-edit').addEventListener('click', commit);
      row.querySelector('.tr-del').addEventListener('click', () => render(root, params, query));
    }

    async function doDelete(t) {
      const ref = t.refCount || 0;
      if (ref > 0) {
        const ok = await window.Modal.confirm({
          title: '删除标签',
          message: `该标签已被 ${ref} 处使用，删除后相关内容将标记为【未知】，确认删除？`,
          confirmText: '删除',
        });
        if (!ok) return;
        try {
          await window.API.del(`/tags/${t.id}`, { confirm: 'true' });
          window.toast('已删除，引用变【未知】');
          render(root, params, query);
        } catch (e) { window.toast(e.message || '删除失败'); }
      } else {
        const ok = await window.Modal.confirm({ title: '删除标签', message: `确认删除标签「${t.name}」？`, confirmText: '删除' });
        if (!ok) return;
        try { await window.API.del(`/tags/${t.id}`); window.toast('已删除'); render(root, params, query); }
        catch (e) { window.toast(e.message || '删除失败'); }
      }
    }
  }

  return { render };
})();

window.TagsPage = TagsPage;
