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
        ${bird.stages && bird.stages.length ? `<div class="timeline">${timelineHtml(bird.stages)}</div>` : timelineHtml(bird.stages)}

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
        editBtn.addEventListener('click', async () => {
          // TODO: 打开编辑弹窗
          window.toast('编辑功能开发中');
        });
      }
      if (delBtn) {
        delBtn.addEventListener('click', async () => {
          const ok = await window.Modal.confirm({ title: '删除阶段', message: '确认删除该繁殖阶段记录？', confirmText: '删除' });
          if (!ok) return;
          try {
            await window.API.del(`/stages/${stageId}`);
            window.toast('已删除');
            // 刷新页面
            window.location.reload();
          } catch (e) {
            window.toast(e.message || '删除失败');
          }
        });
      }
    });

    setupGalleryViewer(page, bird.galleryPhotoIds);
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
  function timelineHtml(stages) {
    if (!stages || !stages.length) return '<div class="empty-glass">暂无繁殖阶段记录</div>';
    return stages.map((s) => window.Card.stageItem(s, s.tagName || stageName(s)).outerHTML).join('');
  }
  function stageName(s) { return ''; }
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

  return { render };
})();

window.BirdDetailPage = BirdDetailPage;
