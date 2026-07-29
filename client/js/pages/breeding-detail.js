/* 繁殖事件详情 / 新建繁殖 —— sBreedDetail / sNewBreed, 背景 bg-5
 * 头部配对信息 + 阶段时间线 + 添加阶段 + 破壳幼鸟建档 + 新建繁殖表单。
 */
const BreedingDetailPage = (() => {
  async function render(root, params, query, ctx) {
    const isNew = ctx?.isNew || !params.id;
    if (isNew) return renderNew(root, query);
    return renderDetail(root, params);
  }

  async function renderDetail(root, params) {
    const eventId = params.id;
    StateView.show(root, 'loading');
    let ev;
    try { ev = await window.API.get(`/breeding-events/${eventId}`); }
    catch (err) {
      root.innerHTML = '';
      root.appendChild(StateView.render('error', { onRetry: () => renderDetail(root, params) }));
      return;
    }
    if (!ev) { root.innerHTML = ''; root.appendChild(StateView.render('error', { title: '未找到繁殖事件' })); return; }

    // 获取标签名称映射
    let tagMap = {};
    try {
      const tags = await window.API.get('/tags', { category: 'breeding_stage' });
      (tags || []).forEach((t) => { tagMap[t.id] = t.name; });
    } catch (_) { /* 标签获取失败不影响页面 */ }

    const page = document.createElement('div');
    page.className = 'fade-in';
    root.innerHTML = '';
    root.appendChild(page);

    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="#/breeding">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <span class="pt-name">繁殖详情</span>
        <div style="margin-left:auto;display:flex;gap:8px">
          <button class="detail-edit-btn" id="btnDel" aria-label="删除">
            <svg viewBox="0 0 24 24" fill="none" stroke="#FF7043" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
      <div class="content" style="top:108px">
        <div class="breed-header">
          <div class="bh-card">
            <div class="bh-names">${(ev.fatherBird && ev.fatherBird.name) || '?'} × ${(ev.motherBird && ev.motherBird.name) || '?'}</div>
            <div class="bh-meta">开始：${(ev.startDate || '').slice(0, 10)} · 状态：${statusLabel(ev.status)}</div>
          </div>
        </div>
        <div class="stitle">阶段时间线</div>
        <div class="timeline" id="tl"></div>
        <button class="btn-primary" id="addStage" style="margin-top:10px">+ 添加阶段</button>
      </div>`;

    const tl = page.querySelector('#tl');
    renderStages(tl, ev.stages, tagMap, eventId, ev);

    page.querySelector('#addStage').addEventListener('click', () => openStageForm(ev, tl, eventId));

    // 删除繁殖事件
    page.querySelector('#btnDel').addEventListener('click', async () => {
      const ok = await window.Modal.confirm({ title: '删除繁殖档案', message: `确认删除该繁殖档案？删除后不可恢复。`, confirmText: '删除' });
      if (!ok) return;
      try { await window.API.del(`/breeding-events/${eventId}`); window.toast('已删除'); window.Router.go('/breeding'); }
      catch (e) { window.toast(e.message || '删除失败'); }
    });
  }

  function renderStages(tl, stages, tagMap, eventId, ev) {
    tl.innerHTML = '';
    if (!stages || !stages.length) {
      tl.innerHTML = '<div style="font-size:13px;color:var(--text-light);padding:6px 0;text-shadow:var(--text-halo)">暂无阶段，点击添加</div>';
      return;
    }
    stages.forEach((s) => {
      const tagName = tagMap[s.tagId] || s.tagName || '阶段';
      const item = window.Card.stageItem(s, tagName);
      // 编辑按钮
      const editBtn = item.querySelector('.tl-edit-btn');
      if (editBtn) {
        editBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          openStageFormEdit(ev, s, tagMap, tl);
        });
      }
      // 删除按钮
      const delBtn = item.querySelector('.tl-del-btn');
      if (delBtn) {
        delBtn.addEventListener('click', async (e) => {
          e.stopPropagation();
          const ok = await window.Modal.confirm({ title: '删除阶段', message: '确认删除该繁殖阶段记录？', confirmText: '删除' });
          if (!ok) return;
          try {
            await window.API.del(`/stages/${s.id}`);
            window.toast('已删除');
            const fresh = await window.API.get(`/breeding-events/${eventId}`);
            const stageTags = await window.API.get('/tags', { category: 'breeding_stage' });
            const freshTagMap = {};
            (stageTags || []).forEach((t) => { freshTagMap[t.id] = t.name; });
            renderStages(tl, fresh.stages, freshTagMap, eventId, ev);
          } catch (e) { window.toast(e.message || '删除失败'); }
        });
      }
      // 下蛋/破壳阶段增加幼鸟建档按钮
      if (tagName === '下蛋' || tagName === '破壳') {
        const btn = document.createElement('button');
        btn.className = 'btn-secondary';
        btn.style.cssText = 'margin-top:10px;width:100%;height:42px';
        btn.textContent = '+ 幼鸟建档';
        btn.addEventListener('click', () => openChickForm(s, item));
        item.querySelector('.tl-card').appendChild(btn);
      }
      tl.appendChild(item);
    });
  }

  async function openStageForm(ev, tl, eventId) {
    // 阶段标签选择（品种/繁殖阶段标签）
    const tags = await window.API.get('/tags', { category: 'breeding_stage' });
    const node = document.createElement('div');
    node.style.cssText = 'display:flex;flex-direction:column;gap:12px;text-align:left';
    node.innerHTML = `
      <div class="flabel" style="margin:0">阶段 <span class="req">*</span></div>
      <select class="finput" id="st-tag"><option value="">— 选择阶段 —</option>${tags.map((t) => `<option value="${t.id}">${window.Card.esc(t.name)}</option>`).join('')}</select>
      <div class="flabel" style="margin:0">日期 <span class="req">*</span></div>
      <input class="finput" id="st-date" type="date" max="${new Date().toISOString().slice(0, 10)}"/>
      <div class="flabel" style="margin:0">描述</div>
      <textarea class="finput" id="st-content" maxlength="100" placeholder="≤100字"></textarea>
      <div id="st-extra"></div>`;
    const sel = node.querySelector('#st-tag');
    sel.addEventListener('change', () => {
      const t = tags.find((x) => x.id === sel.value);
      const extra = node.querySelector('#st-extra');
      extra.innerHTML = '';
      if (t && t.name === '下蛋') extra.innerHTML = '<div class="flabel" style="margin:0">蛋数</div><input class="finput" id="st-egg" type="number" min="0" style="margin-top:4px"/>';
      if (t && t.name === '破壳') extra.innerHTML = '<div class="flabel" style="margin:0">出壳数</div><input class="finput" id="st-hatch" type="number" min="0" style="margin-top:4px"/>';
    });
    const modal = window.Modal.custom(node, { center: true });

    // 用一个确认按钮覆盖：直接在 modal-actions 注入
    const sheet = modal.el.querySelector('.modal-sheet');
    const bar = document.createElement('div');
    bar.style.cssText = 'display:flex;gap:10px;margin-top:12px';
    bar.innerHTML = `<button class="btn-secondary" style="flex:1">取消</button><button class="btn-primary" style="flex:1">保存</button>`;
    sheet.appendChild(bar);
    bar.querySelector('.btn-secondary').addEventListener('click', () => modal.close());
    bar.querySelector('.btn-primary').addEventListener('click', async () => {
      const tagId = sel.value;
      const date = node.querySelector('#st-date').value;
      if (!tagId || !date) { window.toast('请填写阶段与日期'); return; }
      const t = tags.find((x) => x.id === tagId);
      const payload = {
        tagId, date,
        content: node.querySelector('#st-content').value.trim() || null,
        eggCount: t && t.name === '下蛋' ? numOrNull(node.querySelector('#st-egg')?.value) : null,
        hatchCount: t && t.name === '破壳' ? numOrNull(node.querySelector('#st-hatch')?.value) : null,
      };
      try {
        await window.API.post(`/breeding-events/${ev.id}/stages`, payload);
        window.toast('已添加阶段');
        modal.close();
        const fresh = await window.API.get(`/breeding-events/${ev.id}`);
        const stageTags = await window.API.get('/tags', { category: 'breeding_stage' });
        const freshTagMap = {};
        (stageTags || []).forEach((t) => { freshTagMap[t.id] = t.name; });
        renderStages(tl, fresh.stages, freshTagMap, eventId, ev);
      } catch (e) { window.toast(e.message || '保存失败'); }
    });
  }

  async function openStageFormEdit(ev, stage, tagMap, tl) {
    const tags = await window.API.get('/tags', { category: 'breeding_stage' });
    const node = document.createElement('div');
    node.style.cssText = 'display:flex;flex-direction:column;gap:12px;text-align:left';
    node.innerHTML = `
      <div class="modal-title" style="text-align:left">编辑阶段</div>
      <div class="flabel" style="margin:0">阶段 <span class="req">*</span></div>
      <select class="finput" id="st-tag"><option value="">— 选择阶段 —</option>${tags.map((t) => `<option value="${t.id}"${t.id === stage.tagId ? ' selected' : ''}>${window.Card.esc(t.name)}</option>`).join('')}</select>
      <div class="flabel" style="margin:0">日期 <span class="req">*</span></div>
      <input class="finput" id="st-date" type="date" max="${new Date().toISOString().slice(0, 10)}" value="${(stage.date || '').slice(0, 10)}"/>
      <div class="flabel" style="margin:0">描述</div>
      <textarea class="finput" id="st-content" maxlength="100" placeholder="≤100字">${stage.content || ''}</textarea>
      <div id="st-extra"></div>`;
    const sel = node.querySelector('#st-tag');
    const curTag = tags.find((x) => x.id === stage.tagId);
    const extra = node.querySelector('#st-extra');
    if (curTag && curTag.name === '下蛋') extra.innerHTML = `<div class="flabel" style="margin:0">蛋数</div><input class="finput" id="st-egg" type="number" min="0" style="margin-top:4px" value="${stage.eggCount ?? ''}"/>`;
    if (curTag && curTag.name === '破壳') extra.innerHTML = `<div class="flabel" style="margin:0">出壳数</div><input class="finput" id="st-hatch" type="number" min="0" style="margin-top:4px" value="${stage.hatchCount ?? ''}"/>`;
    sel.addEventListener('change', () => {
      const t = tags.find((x) => x.id === sel.value);
      const ex = node.querySelector('#st-extra');
      ex.innerHTML = '';
      if (t && t.name === '下蛋') ex.innerHTML = '<div class="flabel" style="margin:0">蛋数</div><input class="finput" id="st-egg" type="number" min="0" style="margin-top:4px"/>';
      if (t && t.name === '破壳') ex.innerHTML = '<div class="flabel" style="margin:0">出壳数</div><input class="finput" id="st-hatch" type="number" min="0" style="margin-top:4px"/>';
    });
    const modal = window.Modal.custom(node, { center: true });
    const sheet = modal.el.querySelector('.modal-sheet');
    const bar = document.createElement('div');
    bar.style.cssText = 'display:flex;gap:10px;margin-top:12px';
    bar.innerHTML = `<button class="btn-secondary" style="flex:1">取消</button><button class="btn-primary" style="flex:1">保存</button>`;
    sheet.appendChild(bar);
    bar.querySelector('.btn-secondary').addEventListener('click', () => modal.close());
    bar.querySelector('.btn-primary').addEventListener('click', async () => {
      const tagId = sel.value;
      const date = node.querySelector('#st-date').value;
      if (!tagId || !date) { window.toast('请填写阶段与日期'); return; }
      const t = tags.find((x) => x.id === tagId);
      const payload = {
        tagId, date,
        content: node.querySelector('#st-content').value.trim() || null,
        eggCount: t && t.name === '下蛋' ? numOrNull(node.querySelector('#st-egg')?.value) : null,
        hatchCount: t && t.name === '破壳' ? numOrNull(node.querySelector('#st-hatch')?.value) : null,
      };
      try {
        await window.API.put(`/stages/${stage.id}`, payload);
        window.toast('已更新');
        modal.close();
        const fresh = await window.API.get(`/breeding-events/${ev.id}`);
        const stageTags = await window.API.get('/tags', { category: 'breeding_stage' });
        const freshTagMap = {};
        (stageTags || []).forEach((tt) => { freshTagMap[tt.id] = tt.name; });
        renderStages(tl, fresh.stages, freshTagMap, ev.id, ev);
      } catch (e) { window.toast(e.message || '保存失败'); }
    });
  }

  async function openChickForm(stage, stageEl) {
    const node = document.createElement('div');
    node.style.cssText = 'display:flex;flex-direction:column;gap:10px;text-align:left';
    node.innerHTML = `
      <div class="modal-title" style="text-align:left">破壳幼鸟建档</div>
      <div id="chickList"></div>
      <button class="btn-secondary" id="addChick" style="height:40px">+ 添加一只</button>`;
    const list = node.querySelector('#chickList');
    function addRow() {
      const row = document.createElement('div');
      row.style.cssText = 'display:flex;gap:6px;align-items:center;margin-bottom:6px';
      row.innerHTML = `
        <input class="finput" placeholder="昵称" style="flex:1.4" maxlength="10"/>
        <select class="finput" style="flex:1"><option value="male">公</option><option value="female">母</option><option value="unknown">未知</option></select>`;
      list.appendChild(row);
    }
    addRow();
    node.querySelector('#addChick').addEventListener('click', addRow);
    const modal = window.Modal.custom(node, { center: true });
    const sheet = modal.el.querySelector('.modal-sheet');
    const bar = document.createElement('div');
    bar.style.cssText = 'display:flex;gap:10px;margin-top:12px';
    bar.innerHTML = `<button class="btn-secondary" style="flex:1">取消</button><button class="btn-primary" style="flex:1">建档</button>`;
    sheet.appendChild(bar);
    bar.querySelector('.btn-secondary').addEventListener('click', () => modal.close());
    bar.querySelector('.btn-primary').addEventListener('click', async () => {
      const rows = Array.from(list.querySelectorAll('div'));
      const chicks = [];
      rows.forEach((r) => {
        const name = r.querySelector('input').value.trim();
        const sex = r.querySelector('select').value;
        if (name) chicks.push({ name, sex });
      });
      if (!chicks.length) { window.toast('请至少填写一只幼鸟'); return; }
      try {
        const created = await window.API.post(`/breeding-events/${stage.breedingEventId}/chicks`, { chicks });
        modal.close();
        // 在阶段卡片下方显示已建档幼鸟信息
        const info = document.createElement('div');
        info.className = 'empty-glass';
        info.style.cssText = 'margin-top:10px;text-align:left';
        info.innerHTML = `<div style="font-size:13px;font-weight:600;color:var(--text-dark);margin-bottom:4px">已建档 ${created.length} 只幼鸟：</div>` +
          created.map((c) => `<div style="font-size:12.5px;color:var(--text-mid);padding:2px 0">${c.name} · ${c.sex === 'male' ? '公' : c.sex === 'female' ? '母' : '未知'}</div>`).join('');
        stageEl.querySelector('.tl-card').appendChild(info);
        window.toast(`已建档 ${created.length} 只幼鸟`);
      } catch (e) { window.toast(e.message || '建档失败'); }
    });
  }

  // ---- 新建繁殖表单 ----
  async function renderNew(root, query) {
    StateView.show(root, 'loading');
    try {
      const birds = await window.API.get('/birds', { status: 'all' });
      // 仅在养状态的鸟可参与新建配对，已转/安息不可选
      const males = birds.filter((b) => b.sex === 'male' && b.status === 'keeping');
      const females = birds.filter((b) => b.sex === 'female' && b.status === 'keeping');
      const page = document.createElement('div');
      page.className = 'fade-in';
      root.innerHTML = '';
      root.appendChild(page);
      page.innerHTML = `
        <div class="page-title">
          <a class="back-btn" href="#/breeding">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
            返回
          </a>
          <span class="pt-name">新建繁殖</span>
        </div>
        <div class="content form-scroll" style="top:108px">
          <div class="form-group">
            <span class="flabel">公鸟 <span class="req">*</span></span>
            <select class="finput" id="f-father"><option value="">— 选择公鸟 —</option>${males.map((b) => `<option value="${b.id}">${window.Card.esc(b.name)}</option>`).join('')}</select>
          </div>
          <div class="form-group">
            <span class="flabel">母鸟 <span class="req">*</span></span>
            <select class="finput" id="m-mother"><option value="">— 选择母鸟 —</option>${females.map((b) => `<option value="${b.id}">${window.Card.esc(b.name)}</option>`).join('')}</select>
          </div>
          <div class="form-group">
            <span class="flabel">开始日期 <span class="req">*</span></span>
            <input class="finput" id="b-start" type="date" max="${new Date().toISOString().slice(0, 10)}"/>
          </div>
          <div class="form-group">
            <span class="flabel">备注</span>
            <textarea class="finput" id="b-notes" placeholder="选填" style="min-height:70px"></textarea>
          </div>
          <div style="padding:10px 0 20px"><button class="btn-primary" id="saveEvent" style="width:100%;height:48px;font-size:16px">创建繁殖事件</button></div>
        </div>`;
      page.querySelector('#saveEvent').addEventListener('click', async () => {
        const fatherBirdId = page.querySelector('#f-father').value;
        const motherBirdId = page.querySelector('#m-mother').value;
        const startDate = page.querySelector('#b-start').value;
        if (!fatherBirdId || !motherBirdId || !startDate) { window.toast('请填写公鸟、母鸟与开始日期'); return; }
        try {
          const ev = await window.API.post('/breeding-events', { fatherBirdId, motherBirdId, startDate, notes: page.querySelector('#b-notes').value.trim() });
          window.toast('已创建');
          window.Router.go(`/breeding/${ev.id}`);
        } catch (e) { window.toast(e.message || '创建失败'); }
      });
    } catch (err) {
      root.innerHTML = '';
      root.appendChild(StateView.render('error', { onRetry: () => renderNew(root, query) }));
    }
  }

  function statusLabel(s) { return { active: '进行中', completed: '已完成', failed: '失败' }[s] || s; }
  function numOrNull(v) { return (v === undefined || v === null || v === '') ? null : Number(v); }

  return { render };
})();

window.BreedingDetailPage = BreedingDetailPage;
