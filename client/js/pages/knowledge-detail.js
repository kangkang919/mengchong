/* 知识详情 / 编辑页 —— sKbDetail / sNewKb, 背景 bg-6
 * 详情：标题+分类+正文（图文）+来源；编辑：标题/分类/正文/照片。
 */
const KnowledgeDetailPage = (() => {
  let categoryTagId = null;
  let photoIds = [];

  async function render(root, params, query, ctx) {
    const isEdit = ctx?.isNew || (window.location.hash || '').endsWith('/edit');
    if (isEdit) return renderEdit(root, params);
    return renderDetail(root, params);
  }

  async function renderDetail(root, params) {
    const kbId = params.id;
    StateView.show(root, 'loading');
    let kb;
    try { kb = await window.API.get(`/knowledge/${kbId}`); }
    catch (err) {
      root.innerHTML = '';
      root.appendChild(StateView.render('error', { onRetry: () => renderDetail(root, params) }));
      return;
    }
    if (!kb) { root.innerHTML = ''; root.appendChild(StateView.render('error', { title: '未找到条目' })); return; }
    photoIds = (kb.photoIds || []).slice();

    const page = document.createElement('div');
    page.className = 'fade-in';
    root.innerHTML = '';
    root.appendChild(page);

    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="#/knowledge">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <span class="pt-name">知识详情</span>
        <div style="margin-left:auto;display:flex;gap:8px">
          <a class="detail-edit-btn" href="#/knowledge/${kbId}/edit" aria-label="编辑">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </a>
          <button class="detail-edit-btn" id="delKb" aria-label="删除">
            <svg viewBox="0 0 24 24" fill="none" stroke="#FF7043" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
      <div class="content" style="top:130px">
        <div class="form-group">
          <div style="font-family:'Noto Sans SC',serif;font-size:20px;font-weight:700;color:var(--text-dark)">${window.Card.esc(kb.title)}</div>
          ${kb.category ? `<div style="margin-top:8px"><span class="tag t-breed">${window.Card.esc(kb.category.name)}</span></div>` : ''}
        </div>
        <div class="form-group">
          <div class="kb-content-wrap" id="kbContent" style="font-size:14.5px;line-height:1.8;color:var(--text-dark);white-space:pre-wrap;max-height:200px;overflow:hidden;position:relative">
            ${window.Card.esc((kb.content || '').trimStart())}
          </div>
          ${(photoIds.length) ? `<div class="gallery-grid" style="margin-top:12px">${photoIds.map((id) => `<img src="/api/photos/${id}/thumb"/>`).join('')}</div>` : ''}
          ${kb.sourceUrl ? `<div style="margin-top:10px"><a href="${window.Card.esc(kb.sourceUrl)}" style="color:var(--water-deep);font-size:13px" target="_blank">来源链接 </a></div>` : ''}
        </div>
      </div>`;

    page.querySelector('#delKb').addEventListener('click', async () => {
      const ok = await window.Modal.confirm({ title: '删除知识', message: '确认删除该知识条目？', confirmText: '删除' });
      if (!ok) return;
      try { await window.API.del(`/knowledge/${kbId}`); window.toast('已删除'); window.Router.go('/knowledge'); }
      catch (e) { window.toast(e.message || '删除失败'); }
    });

    // 根据实际内容高度决定是否显示展开按钮
    const contentWrap = page.querySelector('#kbContent');
    if (contentWrap && contentWrap.scrollHeight > contentWrap.clientHeight) {
      const btn = document.createElement('div');
      btn.className = 'kb-expand-btn';
      btn.style.cssText = 'position:absolute;bottom:0;left:0;right:0;height:40px;background:linear-gradient(transparent,rgba(255,255,255,0.95));display:flex;align-items:flex-end;justify-content:center;cursor:pointer;font-size:13px;color:var(--water-deep);font-weight:600';
      btn.textContent = '展开全文 ▾';
      contentWrap.appendChild(btn);
      btn.addEventListener('click', () => {
        if (contentWrap.style.maxHeight === 'none') {
          contentWrap.style.maxHeight = '200px';
          btn.textContent = '展开全文 ▾';
        } else {
          contentWrap.style.maxHeight = 'none';
          btn.textContent = '收起 ▴';
        }
      });
    }
  }

  async function renderEdit(root, params) {
    StateView.show(root, 'loading');
    let kb = null;
    const kbId = params && params.id ? params.id : null;
    if (kbId) {
      try { kb = await window.API.get(`/knowledge/${kbId}`); photoIds = (kb.photoIds || []).slice(); categoryTagId = kb.categoryTagId || null; }
      catch (e) { root.innerHTML = '<div class="content" style="padding-top:120px;color:var(--text-light)">加载失败</div>'; return; }
    }
    const page = document.createElement('div');
    page.className = 'fade-in';
    root.innerHTML = '';
    root.appendChild(page);
    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="#/knowledge">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <span class="pt-name">${kbId ? '编辑知识' : '新建知识'}</span>
      </div>
      <div class="content form-scroll" style="top:108px">
        <div class="form-group">
          <span class="flabel">标题 <span class="req">*</span></span>
          <input class="finput" id="k-title" maxlength="30" value="${kb ? window.Card.esc(kb.title) : ''}"/>
          <div class="counter"><span id="c-title">${kb ? (kb.title || '').length : 0}</span>/30</div>
        </div>
        <div class="form-group">
          <span class="flabel">分类</span><div id="kCat"></div>
        </div>
        <div class="form-group">
          <span class="flabel">正文 <span class="req">*</span></span>
          <div class="kb-editor"><textarea id="k-content" placeholder="支持图文，粘贴内容…">${kb ? window.Card.esc(kb.content) : ''}</textarea></div>
        </div>
        <div class="form-group">
          <span class="flabel">图片</span><div id="kUpload"></div>
        </div>
        <div class="form-group">
          <span class="flabel">来源链接</span>
          <input class="finput" id="k-url" placeholder="选填" value="${kb && kb.sourceUrl ? window.Card.esc(kb.sourceUrl) : ''}"/>
        </div>
        <div style="padding:10px 0 20px"><button class="btn-primary" id="saveKb" style="width:100%;height:48px;font-size:16px">保存</button></div>
      </div>`;

    const titleInput = page.querySelector('#k-title');
    const ct = page.querySelector('#c-title');
    titleInput.addEventListener('input', () => ct.textContent = titleInput.value.length);

    const catSel = await window.TagInput.create({ category: 'knowledge_category', maxChars: 6, multiple: false, value: categoryTagId, onChange: (v) => { categoryTagId = v[0] || null; } });
    page.querySelector('#kCat').appendChild(catSel.el);

    const up = window.PhotoUpload.create({ existing: photoIds, onUploaded: (ids) => { photoIds = ids; } });
    page.querySelector('#kUpload').appendChild(up.el);

    page.querySelector('#saveKb').addEventListener('click', async () => {
      const title = titleInput.value.trim();
      const content = page.querySelector('#k-content').value.trim();
      if (!title || !content) { window.toast('标题与正文必填'); return; }
      const payload = { title, categoryTagId, content, sourceUrl: page.querySelector('#k-url').value.trim() || null, photoIds };
      try {
        if (kbId) { await window.API.put(`/knowledge/${kbId}`, payload); window.toast('已保存'); window.Router.go(`/knowledge/${kbId}`); }
        else { const created = await window.API.post('/knowledge', payload); window.toast('已添加'); window.Router.go(`/knowledge/${created.id}`); }
      } catch (e) { window.toast(e.message || '保存失败'); }
    });

    function params_id() { return params && params.id ? params.id : null; }
  }

  return { render };
})();

window.KnowledgeDetailPage = KnowledgeDetailPage;
