/* 档案详情页 —— sDetail, 背景 bg-2
 * 头像+昵称+品种+性别+状态+年龄；信息区；鸟爸鸟妈；照片画廊；繁殖时间线；后代；操作栏。
 */
const BirdDetailPage = (() => {
  function ageText(b) {
    if (b.birthDateMode === 'year_only' && b.birthYear) return `${b.birthYear} 年起`;
    if (b.birthDateMode === 'year_month' && b.birthYear) return `${b.birthYear} 年 ${b.birthMonth || ''} 月`;
    if (b.birthDateMode === 'full' && b.birthYear) return `${b.birthYear} 年 ${b.birthMonth || ''} 月 ${b.birthDay || ''} 日`;
    return '年龄未知';
  }

  function statusInfo(b) {
    if (b.status === 'transferred') return `已转 · ${b.transferType === 'bird_friend' ? '鸟友' : b.transferType === 'friend' ? '朋友' : b.transferType === 'colleague' ? '同事' : ''}${b.transferNote ? ' · ' + b.transferNote : ''}`;
    if (b.status === 'deceased') {
      const causeMap = { illness: '生病', accident: '意外', natural: '自然老去' };
      const cause = b.deathCause ? ' · ' + (causeMap[b.deathCause] || '') : '';
      return `安息 · ${b.deathDate || ''}${cause}`;
    }
    return '在养';
  }

  async function render(root, params) {
    const birdId = params.id;
    // 先显示 loading 状态
    StateView.show(root, 'loading');

    let bird;
    try {
      bird = await window.API.get(`/birds/${birdId}`);
    } catch (err) {
      root.innerHTML = '';
      if (err.offline) root.appendChild(buildOffline());
      else root.appendChild(buildError(() => render(root, params)));
      return;
    }
    if (!bird) { root.innerHTML = ''; root.appendChild(StateView.render('error', { title: '未找到该鸟', onRetry: () => render(root, params) })); return; }

    // 获取基因型标签名称映射
    let genoNameMap = {};
    if (bird.genotypeTagId) {
      try {
        const genoIds = _parseGenotypeIds(bird.genotypeTagId);
        const genoTags = await window.API.get('/tags', { category: 'genotype' });
        (genoTags || []).forEach((t) => { if (genoIds.includes(t.id)) genoNameMap[t.id] = t.name; });
      } catch (_) { /* 标签获取失败不影响页面 */ }
    }
    const genoDisplay = Object.values(genoNameMap).join('、') || '—';

    // 获取繁殖阶段标签映射 + 繁殖事件信息（用于分组折叠）
    let stageTagMap = {};
    let eventMap = {};
    try {
      const stageTags = await window.API.get('/tags', { category: 'breeding_stage' });
      (stageTags || []).forEach((t) => { stageTagMap[t.id] = t.name; });
    } catch (_) { /* 不影响页面 */ }
    if (bird.stages && bird.stages.length) {
      try {
        const events = await window.API.get('/breeding-events', { birdId: birdId });
        (events || []).forEach((ev) => { eventMap[ev.id] = ev; });
      } catch (_) { /* 不影响页面 */ }
    }

    // API 成功后再创建页面 DOM
    const page = document.createElement('div');
    page.className = 'fade-in';
    root.innerHTML = '';
    root.appendChild(page);

    const initial = (bird.name || '?').charAt(0);
    const avatarHtml = bird.avatarPhotoId
      ? `<img class="hero-avatar" src="/api/photos/${bird.avatarPhotoId}/thumb" alt=""/>`
      : `<img class="hero-avatar" src="${bird.sex === 'male' ? 'assets/img/default-avatar-male.webp' : 'assets/img/default-avatar-female.webp'}" alt="" style="object-fit:contain;padding:8px;background:#fff;border:2px solid #3E8BD8;border-radius:50%"/>`;

    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="#/">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <div style="margin-left:auto;display:flex;gap:8px">
          <button class="detail-edit-btn" id="btnEdit" aria-label="编辑">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </button>
          <button class="detail-edit-btn" id="btnDel" aria-label="删除">
            <svg viewBox="0 0 24 24" fill="none" stroke="#FF7043" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
      <div class="content" style="top:108px">
        <div class="detail-hero">
          ${avatarHtml}
          <div class="detail-name">${window.Card.esc(bird.name)}</div>
          <div class="detail-tags">
            ${bird.breedTag ? `<span class="tag t-breed">${window.Card.esc(bird.breedTag.name)}</span>` : ''}
            ${bird.sex === 'male' ? '<span class="tag t-male">公</span>' : bird.sex === 'female' ? '<span class="tag t-female">母</span>' : '<span class="tag t-unknown">未知</span>'}
            ${bird.status === 'keeping' ? '<span class="tag t-keeping">在养</span>' : bird.status === 'transferred' ? '<span class="tag t-transferred">已转</span>' : '<span class="tag t-deceased">安息</span>'}
          </div>
          <div class="detail-age">🕐 ${ageText(bird)}</div>
        </div>

        <div class="stitle">基本信息</div>
        <div class="info-grid">
          ${iitem('昵称', bird.name)}
          ${iitem('性别', ({ male: '公', female: '母', unknown: '未知' })[bird.sex] || '未知')}
          ${iitem('品种', bird.breedTag ? bird.breedTag.name : '—')}
          ${iitem('基因型', genoDisplay)}
          ${iitem('脚环号', bird.ringId || '—')}
          ${iitem('出生', birthText(bird))}
          <div class="iitem"><div class="ilabel">来源</div><div class="ivalue" style="white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${bird.source ? window.Card.esc(bird.source) : '—'}</div></div>
          <div class="iitem"><div class="ilabel">备注</div><div class="ivalue" style="white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${bird.notes ? window.Card.esc(bird.notes) : '—'}</div></div>
        </div>

        <div class="stitle">亲鸟信息</div>
        <div class="parent-row">
          ${parentCard('father', bird.fatherType, bird.fatherBird, bird.fatherText)}
          ${parentCard('mother', bird.motherType, bird.motherBird, bird.motherText)}
        </div>

        <div class="stitle">照片画廊</div>
        ${galleryHtml(bird.galleryPhotoIds)}

        <div class="stitle">繁殖阶段</div>
        ${breedingTimelineHtml(bird.stages, stageTagMap, eventMap)}

        <div class="stitle">后代</div>
        ${offspringHtml(bird.offspring)}
      </div>`;

    // 事件
    page.querySelector('#btnEdit').addEventListener('click', () => window.Router.go(`/bird/${bird.id}/edit`));
    page.querySelector('#btnDel').addEventListener('click', async () => {
      const ok = await window.Modal.confirm({ title: '删除档案', message: `确认删除「${bird.name}」的档案？删除后不可恢复。`, confirmText: '删除' });
      if (!ok) return;
      try { await window.API.del(`/birds/${bird.id}`); window.toast('已删除'); window.Router.go('/'); }
      catch (e) { window.toast(e.message || '删除失败'); }
    });

    // 时间线编辑/删除
    page.querySelectorAll('.timeline-item').forEach((item) => {
      const stageId = item.dataset.stageId;
      if (!stageId) return;
      const editBtn = item.querySelector('.tl-edit-btn');
      const delBtn = item.querySelector('.tl-del-btn');
      if (editBtn) {
        editBtn.addEventListener('click', async (e) => {
          e.stopPropagation();
          // 获取当前阶段的 tagId 和 breedingEventId
          const s = bird.stages.find((st) => st.id === stageId);
          if (!s) return;
          const tags = await window.API.get('/tags', { category: 'breeding_stage' });
          const tagMap = {};
          (tags || []).forEach((t) => { tagMap[t.id] = t.name; });
          openStageEditModal(s, tagMap, bird.id);
        });
      }
      if (delBtn) {
        delBtn.addEventListener('click', async (e) => {
          e.stopPropagation();
          const ok = await window.Modal.confirm({ title: '删除阶段', message: '确认删除该繁殖阶段记录？', confirmText: '删除' });
          if (!ok) return;
          try {
            await window.API.del(`/stages/${stageId}`);
            window.toast('已删除');
            const contentEl = document.querySelector('.content');
            if (contentEl) sessionStorage.setItem('birdDetailScroll', contentEl.scrollTop);
            window.location.reload();
          } catch (e) {
            window.toast(e.message || '删除失败');
          }
        });
      }
    });

    // 繁殖事件折叠/展开
    page.querySelectorAll('.breed-event-header').forEach((header) => {
      header.addEventListener('click', () => {
        const body = header.nextElementSibling;
        const arrow = header.querySelector('.breed-event-arrow');
        const mh = body.style.maxHeight;
        if (!mh || mh === '0px' || mh === '0') {
          body.style.maxHeight = '2000px';
          arrow.style.transform = 'rotate(180deg)';
        } else {
          body.style.maxHeight = '0';
          arrow.style.transform = 'rotate(0deg)';
        }
      });
    });

    setupGalleryViewer(page, bird.galleryPhotoIds);

    // 恢复滚动位置（编辑阶段保存后 reload 回来）
    const savedScroll = sessionStorage.getItem('birdDetailScroll');
    if (savedScroll) {
      const contentEl = document.querySelector('.content');
      if (contentEl) {
        contentEl.scrollTop = parseInt(savedScroll, 10);
        sessionStorage.removeItem('birdDetailScroll');
      }
    }
  }

  function iitem(k, v) {
    return `<div class="iitem"><div class="ilabel">${k}</div><div class="ivalue">${window.Card.esc(v)}</div></div>`;
  }
  function birthText(b) {
    if (b.birthDateMode === 'unknown' || !b.birthDateMode) return '未知';
    if (b.birthDateMode === 'year_only' && b.birthYear) return `${b.birthYear} 年`;
    if (b.birthDateMode === 'year_month' && b.birthYear) return `${b.birthYear} 年 ${b.birthMonth || ''} 月`;
    if (b.birthDateMode === 'full' && b.birthYear) return `${b.birthYear} 年 ${b.birthMonth || ''} 月 ${b.birthDay || ''} 日`;
    return '未知';
  }
  function parentCard(role, type, birdRef, text) {
    const isFather = role === 'father';
    const label = isFather ? '鸟爸' : '鸟妈';
    const avatarBg = isFather ? 'male-bg' : 'female-bg';
    const symbol = isFather ? '公' : '母';
    if (type === 'bird' && birdRef) {
      return `<div class="parent-card" data-jump="${birdRef.id}">
        <div class="pavatar ${avatarBg}">${symbol}</div>
        <div class="pname2">${window.Card.esc(birdRef.name)}</div>
        <div class="prole">${isFather ? '活波亲人' : '未填写'}</div>
      </div>`;
    }
    if (type === 'text') {
      return `<div class="parent-card">
        <div class="pavatar ${avatarBg}">${symbol}</div>
        <div class="pname2">${window.Card.esc(text || label)}</div>
        <div class="pnote">${window.Card.esc(text || '')}</div>
      </div>`;
    }
    return `<div class="parent-card">
      <div class="pavatar ${avatarBg}">${symbol}</div>
      <div class="pname2">${label}</div>
      <div class="pnote empty">未填写</div>
    </div>`;
  }
  function galleryHtml(ids) {
    if (!ids || !ids.length) return '<div class="empty-glass">暂无照片信息</div>';
    return `<div class="gallery-grid">${ids.map((id, i) => `<img src="/api/photos/${id}/thumb" data-idx="${i}" alt=""/>`).join('')}</div>`;
  }
  function breedingTimelineHtml(stages, tagMap, eventMap) {
    if (!stages || !stages.length) return '<div class="empty-glass">暂无繁殖阶段记录</div>';
    // 按繁殖事件分组
    const groups = {};
    stages.forEach((s) => {
      const eid = s.breedingEventId;
      if (!groups[eid]) groups[eid] = [];
      groups[eid].push(s);
    });
    const groupEntries = Object.entries(groups);
    // 始终使用可折叠结构
    return groupEntries.map(([eid, groupStages], idx) => {
      const ev = eventMap[eid] || {};
      const fatherName = (ev.fatherBird && ev.fatherBird.name) || '?';
      const motherName = (ev.motherBird && ev.motherBird.name) || '?';
      const startDate = (ev.startDate || '').slice(0, 10);
      const isDefaultOpen = idx === 0;
      return `
        <div class="breed-event-group" style="margin-bottom:10px">
          <div class="breed-event-header" style="display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:rgba(255,255,255,0.62);backdrop-filter:blur(12px);border-radius:14px;border:1px solid rgba(255,255,255,0.7);cursor:pointer;user-select:none" data-event-id="${eid}">
            <div style="font-size:13.5px;font-weight:600;color:var(--text-dark);text-shadow:var(--text-halo)">${window.Card.esc(fatherName)} × ${window.Card.esc(motherName)}<span style="font-size:11.5px;color:var(--text-light);margin-left:8px">${startDate}</span></div>
            <svg class="breed-event-arrow" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--text-mid)" stroke-width="2" stroke-linecap="round" style="transition:transform .25s ease;transform:rotate(${isDefaultOpen ? '180' : '0'}deg)"><path d="M6 9l6 6 6-6"/></svg>
          </div>
          <div class="breed-event-body" style="overflow:hidden;transition:max-height .35s ease;max-height:${isDefaultOpen ? '2000px' : '0'}">
            <div class="timeline" style="margin-top:8px">${groupStages.map((s) => window.Card.stageItem(s, tagMap[s.tagId] || '阶段').outerHTML).join('')}</div>
          </div>
        </div>`;
    }).join('');
  }
  function offspringHtml(list) {
    if (!list || !list.length) return '<div class="empty-glass">暂无后代信息</div>';
    return `<div style="display:flex;flex-direction:column;gap:2px;padding-bottom:14px">${list.map((o) => window.Card.birdCard(o, (b) => window.Router.go(`/bird/${b.id}`)).outerHTML).join('')}</div>`;
  }

  function setupGalleryViewer(page, ids) {
    if (!ids || !ids.length) return;
    page.querySelectorAll('.gallery-grid img').forEach((img) => {
      img.addEventListener('click', () => openViewer(ids, parseInt(img.dataset.idx, 10)));
    });
    page.querySelectorAll('[data-jump]').forEach((el) => {
      el.style.cursor = 'pointer';
      el.addEventListener('click', () => window.Router.go(`/bird/${el.dataset.jump}`));
    });
  }

  function openViewer(ids, index) {
    let i = index;
    const Modal = window.Modal;
    const node = document.createElement('div');
    node.className = 'viewer-inner';
    const mask = document.createElement('div');
    mask.className = 'viewer-mask';
    mask.innerHTML = `
      <button class="viewer-close"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
      <button class="viewer-nav prev"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 18l-6-6 6-6"/></svg></button>
      <img class="viewer-img" src=""/>
      <button class="viewer-nav next"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 18l6-6-6-6"/></svg></button>
      <div class="viewer-counter"></div>`;
    mask.insertBefore(node, mask.querySelector('.viewer-counter'));
    const imgEl = mask.querySelector('.viewer-img');
    const counter = mask.querySelector('.viewer-counter');
    function update() {
      imgEl.src = `/api/photos/${ids[i]}/full`;
      counter.textContent = `${i + 1} / ${ids.length}`;
    }
    update();
    mask.querySelector('.viewer-close').addEventListener('click', () => mask.remove());
    mask.querySelector('.prev').addEventListener('click', (e) => { e.stopPropagation(); i = (i - 1 + ids.length) % ids.length; update(); });
    mask.querySelector('.next').addEventListener('click', (e) => { e.stopPropagation(); i = (i + 1) % ids.length; update(); });
    mask.addEventListener('click', (e) => { if (e.target === mask) mask.remove(); });
    document.body.appendChild(mask);
  }

  function buildOffline() {
    const e = StateView.render('offline');
    return e;
  }
  function buildError(onRetry) {
    return StateView.render('error', { onRetry });
  }

  // 解析基因型ID数组（后端存JSON字符串或单个ID）
  function _parseGenotypeIds(val) {
    if (!val) return [];
    if (Array.isArray(val)) return val;
    if (typeof val === 'string' && val.startsWith('[')) {
      try { return JSON.parse(val); } catch (_) { return []; }
    }
    return [val];
  }

  async function openStageEditModal(stage, tagMap, birdId) {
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
      const numOrNull = (v) => (v === undefined || v === null || v === '') ? null : Number(v);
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
        // 保存当前滚动位置，reload 后恢复
        const contentEl = document.querySelector('.content');
        if (contentEl) sessionStorage.setItem('birdDetailScroll', contentEl.scrollTop);
        window.location.reload();
      } catch (e) { window.toast(e.message || '保存失败'); }
    });
  }

  return { render };
})();

window.BirdDetailPage = BirdDetailPage;
