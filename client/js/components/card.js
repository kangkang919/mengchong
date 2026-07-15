/* ============================================================
 * card.js —— 卡片组件：鸟只卡 / 知识卡 / 配对卡 / 阶段卡
 * 所有文字均置于磨砂白底卡片内（可见性红线）。
 * ============================================================ */
const Card = (() => {
  const SEX_LABEL = { male: '公', female: '母', unknown: '未知' };
  const STATUS_LABEL = { keeping: '在养', transferred: '已转', deceased: '安息' };

  function _avatarHtml(avatarPhotoId, initial, cls, sex) {
    if (avatarPhotoId) {
      return `<img class="${cls}" src="/api/photos/${avatarPhotoId}/thumb" alt=""/>`;
    }
    // 无头像时使用性别默认形象（白底细蓝边）
    const defaultImg = sex === 'male' ? 'assets/img/default-avatar-male.webp' : 'assets/img/default-avatar-female.webp';
    return `<img class="${cls}" src="${defaultImg}" alt="" style="object-fit:contain;padding:4px;background:#fff;border:1.5px solid #3E8BD8;border-radius:50%"/>`;
  }

  /** 鸟只卡片 */
  function birdCard(bird, onClick) {
    const card = document.createElement('div');
    card.className = 'ccard bird-card';
    const initial = (bird.name || '?').charAt(0);
    const sexClass = bird.sex === 'male' ? 't-male' : bird.sex === 'female' ? 't-female' : 't-unknown';
    const sexSymbol = bird.sex === 'male' ? '公' : bird.sex === 'female' ? '母' : '';
    const statusClass = bird.status === 'keeping' ? 't-keeping' : bird.status === 'transferred' ? 't-transferred' : 't-deceased';
    const breed = bird.breedTag ? bird.breedTag.name : '';
    card.innerHTML = `
      <div class="bird-body">
        ${_avatarHtml(bird.avatarPhotoId, initial, 'bavatar', bird.sex)}
        <div class="bird-meta">
          <div class="bird-name-row">
            <span class="bird-name pname">${esc(bird.name)}</span>
            ${sexSymbol ? `<span class="tag ${sexClass}">${sexSymbol}</span>` : `<span class="tag ${sexClass}">未知</span>`}
          </div>
          <div class="bird-sub">
            ${breed ? `<span class="tag t-breed">${esc(breed)}</span>` : '<span class="bird-pdim">未设品种</span>'}
            <span class="tag t-status ${statusClass}">${STATUS_LABEL[bird.status] || '在养'}</span>
          </div>
        </div>
        <svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>
      </div>`;
    if (onClick) card.addEventListener('click', () => onClick(bird));
    return card;
  }

  /** 知识卡片 */
  function knowledgeCard(kb, onClick) {
    const card = document.createElement('div');
    card.className = 'ccard kb-card';
    const cat = kb.category ? kb.category.name : '';
    card.innerHTML = `
      <div class="kb-body">
        <div class="kb-title-row">
          <span class="kb-title pname">${esc(kb.title)}</span>
          <svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>
        </div>
        <div class="kb-sub">${cat ? `<span class="tag t-breed">${esc(cat)}</span>` : ''}<span class="kb-date">${esc((kb.createdAt || '').slice(0, 10))}</span></div>
      </div>`;
    if (onClick) card.addEventListener('click', () => onClick(kb));
    return card;
  }

  /** 配对卡片（繁殖列表） */
  function pairCard(pair, onClick) {
    const card = document.createElement('div');
    card.className = 'ccard pair-card';
    const f = pair.fatherBird, m = pair.motherBird;
    const fInit = (f && f.name || '?').charAt(0);
    const mInit = (m && m.name || '?').charAt(0);
    card.innerHTML = `
      <div class="pair-body" style="cursor:pointer">
        <div class="pair-avatars">
          ${_avatarHtml(f && f.avatarPhotoId, fInit, 'bavatar sm', f && f.sex)}
          <span class="pair-x">×</span>
          ${_avatarHtml(m && m.avatarPhotoId, mInit, 'bavatar sm', m && m.sex)}
        </div>
        <div class="pair-meta">
          <div class="pair-names pname">${(f && f.name) || '未知'} × ${(m && m.name) || '未知'}</div>
          <div class="pair-stats">
            <span class="tag t-stage">${pair.eventCount} 窝</span>
            <span class="tag t-breed">出壳 ${pair.totalHatch}</span>
          </div>
        </div>
        <svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>
      </div>`;
    if (onClick) card.querySelector('.pair-body').addEventListener('click', () => onClick(pair));
    return card;
  }

  /** 阶段时间线项（UED 风格：标签徽章 + 日期 + 内容，按阶段类型区分颜色） */
  function stageItem(stage, tagName) {
    const item = document.createElement('div');
    item.className = 'timeline-item';
    item.dataset.stageId = stage.id;
    const tag = tagName || '阶段';
    // 根据阶段名称映射颜色类名和圆点颜色
    const colorMap = {
      '下蛋':       { cls: 't-stage-egg',       dot: '#FF8C42' },
      '孵化':       { cls: 't-stage-incubate',  dot: '#3E8BD8' },
      '破壳':       { cls: 't-stage-hatch',     dot: '#4CAF50' },
      '更换垫料':   { cls: 't-stage-bedding',   dot: '#9E9E9E' },
      '探头':       { cls: 't-stage-peek',      dot: '#FFA726' },
      '出窝':       { cls: 't-stage-leave',     dot: '#4DB6AC' },
      '独立进食':   { cls: 't-stage-independent', dot: '#1E88E5' },
    };
    const color = colorMap[tag] || { cls: 't-stage', dot: '#3E8BD8' };
    item.innerHTML = `
      <div class="tl-dot" style="background:${color.dot}"></div>
      <div class="tl-card">
        <div class="tl-head">
          <span class="tag ${color.cls}">${esc(tag)}</span>
          <span class="tl-date">${esc((stage.date || '').slice(0, 10))}</span>
          <div class="tl-actions" style="margin-left:auto;display:flex;gap:10px">
            <button class="tl-edit-btn" aria-label="编辑" style="width:36px;height:36px;border-radius:50%;background:var(--glass-bg);border:1px solid var(--glass-border);display:flex;align-items:center;justify-content:center;cursor:pointer;color:var(--text-mid)">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
            </button>
            <button class="tl-del-btn" aria-label="删除" style="width:36px;height:36px;border-radius:50%;background:var(--glass-bg);border:1px solid var(--glass-border);display:flex;align-items:center;justify-content:center;cursor:pointer;color:#FF7043">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
            </button>
          </div>
        </div>
        ${stage.content ? `<div class="tl-content">${esc(stage.content)}</div>` : ''}
        ${(stage.eggCount != null) ? `<div class="tl-extra">蛋数：${stage.eggCount}</div>` : ''}
        ${(stage.hatchCount != null) ? `<div class="tl-extra">出壳：${stage.hatchCount}</div>` : ''}
      </div>`;
    return item;
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  }

  return { birdCard, knowledgeCard, pairCard, stageItem, esc, STATUS_LABEL, SEX_LABEL };
})();

window.Card = Card;
