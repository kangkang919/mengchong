/* 新增/编辑档案页 —— sForm, 背景 bg-3
 * 分组：头像 / 基础 / 品种 / 出生 / 鸟爸鸟妈 / 状态 / 来源备注。Cropper 集成。
 */
const BirdFormPage = (() => {
  let avatarPhotoId = null;
  let avatarBlob = null;     // 待上传的头像 blob
  let avatarCropBox = null;  // 裁剪框（原图坐标）
  let avatarDataUrl = null;  // 预览
  let galleryPhotoIds = [];
  let parentPhotos = { father: [], mother: [] };
  let breedTagId = null;
  let genotypeTagIds = [];  // 基因型多选（最多6个）

  async function render(root, params, query, ctx) {
    const isEdit = !!params.id && !ctx?.isNew;
    const birdId = params.id;
    let bird = null;
    if (isEdit) {
      try { bird = await window.API.get(`/birds/${birdId}`); }
      catch (e) { root.innerHTML = '<div class="content" style="padding-top:120px;color:var(--text-light)">加载失败</div>'; return; }
      avatarPhotoId = bird.avatarPhotoId || null;
      galleryPhotoIds = (bird.galleryPhotoIds || []).slice();
      parentPhotos = bird.parentPhotos || { father: [], mother: [] };
      breedTagId = bird.breedTagId || null;
      genotypeTagIds = _parseGenotype(bird.genotypeTagId);
    }

    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <div class="page-title">
        <a class="back-btn" href="${isEdit ? '#/bird/' + birdId : '#/'}">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          返回
        </a>
        <span class="pt-name">${isEdit ? '编辑档案' : '新增鹦鹉'}</span>
      </div>
      <div class="content form-scroll" style="top:108px">
        <!-- 头像上传区（UED .upzone 风格） -->
        <div class="stitle">头像照片</div>
        <div class="avatar-upzone" id="avatarPick">
          <div class="upreview" id="avatarPreview">${avatarPhotoId ? `<img src="/api/photos/${avatarPhotoId}/thumb" style="width:100%;height:100%;object-fit:cover;border-radius:50%"/>` : `<svg class="icz" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>`}</div>
          <p>点击上传头像</p>
          <p class="up-hint">支持正方形剪裁（圆形显示）</p>
          <input type="file" id="avatarInput" accept="image/*" style="display:none"/>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">基础信息</div>
          <div class="field">
            <span class="flabel">昵称 <span class="req">*</span></span>
            <input class="finput" id="f-name" maxlength="10" value="${bird ? window.Card.esc(bird.name) : ''}"/>
            <div class="counter"><span id="c-name">0</span>/10</div>
          </div>
          <div class="field">
            <span class="flabel">性别 <span class="req">*</span></span>
            <div class="seg" id="sexSeg">
              <button data-v="male" class="${bird && bird.sex === 'male' ? 'active' : ''}">公</button>
              <button data-v="female" class="${bird && bird.sex === 'female' ? 'active' : ''}">母</button>
              <button data-v="unknown" class="${!bird || bird.sex === 'unknown' ? 'active' : ''}">未知</button>
            </div>
          </div>
          <div class="field">
            <span class="flabel">脚环号</span>
            <input class="finput" id="f-ring" maxlength="15" value="${bird ? window.Card.esc(bird.ringId || '') : ''}"/>
          </div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">品种与基因型</div>
          <div class="field"><span class="flabel">品种 <span class="req">*</span></span><div id="breedTag"></div></div>
          <div class="field"><span class="flabel">基因型</span><div id="genoTag"></div></div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">出生日期 <span class="req">*</span></div>
          <div class="seg" id="birthSeg">
            <button data-v="unknown" class="${!bird || bird.birthDateMode === 'unknown' ? 'active' : ''}">未知</button>
            <button data-v="year_only" class="${bird && bird.birthDateMode === 'year_only' ? 'active' : ''}">仅年</button>
            <button data-v="year_month" class="${bird && bird.birthDateMode === 'year_month' ? 'active' : ''}">年月</button>
            <button data-v="full" class="${bird && bird.birthDateMode === 'full' ? 'active' : ''}">年月日</button>
          </div>
          <div id="birthFields" style="display:flex;gap:8px;margin-top:10px"></div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">鸟爸鸟妈</div>
          ${parentSection('father', bird)}
          ${parentSection('mother', bird)}
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">状态 <span class="req">*</span></div>
          <div class="seg" id="statusSeg">
            <button data-v="keeping" class="${!bird || bird.status === 'keeping' ? 'active' : ''}">在养</button>
            <button data-v="transferred" class="${bird && bird.status === 'transferred' ? 'active' : ''}">已转</button>
            <button data-v="deceased" class="${bird && bird.status === 'deceased' ? 'active' : ''}">安息</button>
          </div>
          <div id="statusFields" style="margin-top:10px"></div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">来源与备注</div>
          <div class="field"><span class="flabel">来源</span><input class="finput" id="f-source" maxlength="20" value="${bird ? window.Card.esc(bird.source || '') : ''}"/></div>
          <div class="field"><span class="flabel">备注</span><input class="finput" id="f-notes" maxlength="50" value="${bird ? window.Card.esc(bird.notes || '') : ''}"/><div class="counter"><span id="c-notes">0</span>/50</div></div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">照片</div>
          <div id="galleryUpload"></div>
        </div>

        <div style="padding:10px 0 20px"><button class="btn-primary" id="saveBtn" style="width:100%;height:48px;font-size:16px">保存</button></div>
      </div>`;
    root.appendChild(page);

    // 计数器
    bindCounter(page, '#f-name', '#c-name', 10);
    bindCounter(page, '#f-notes', '#c-notes', 50);

    // 实时验证：失焦时立即显示错误
    const nameInput = page.querySelector('#f-name');
    nameInput.addEventListener('blur', () => {
      if (!nameInput.value.trim()) {
        nameInput.style.borderColor = '#FF7043';
        nameInput.style.boxShadow = '0 0 0 2px rgba(255,112,67,0.2)';
        nameInput.title = '昵称不能为空';
      } else {
        nameInput.style.borderColor = '';
        nameInput.style.boxShadow = '';
        nameInput.title = '';
      }
    });
    nameInput.addEventListener('input', () => {
      if (nameInput.value.trim()) {
        nameInput.style.borderColor = '';
        nameInput.style.boxShadow = '';
      }
    });

    // 头像
    page.querySelector('#avatarPick').addEventListener('click', () => page.querySelector('#avatarInput').click());
    page.querySelector('#avatarInput').addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const res = await window.CropperWrap.open(file);
      if (res) {
        avatarBlob = res.blob; avatarCropBox = res.box; avatarDataUrl = res.dataUrl;
        page.querySelector('#avatarPreview').innerHTML = `<img src="${res.dataUrl}" style="width:100%;height:100%;object-fit:cover;border-radius:50%"/>`;
      }
    });

    // 标签选择器
    const breedSel = await window.TagInput.create({ category: 'breed', maxChars: 6, multiple: false, value: breedTagId, onChange: (v) => { breedTagId = v[0] || null; } });
    page.querySelector('#breedTag').appendChild(breedSel.el);
    const genoSel = await window.TagInput.create({ category: 'genotype', maxChars: 6, multiple: true, maxSelect: 6, value: genotypeTagIds, onChange: (v) => { genotypeTagIds = v.slice(0, 6); } });
    page.querySelector('#genoTag').appendChild(genoSel.el);

    // 出生日期
    const birthSeg = page.querySelector('#birthSeg');
    const birthFields = page.querySelector('#birthFields');
    let birthMode = bird ? bird.birthDateMode : 'unknown';
    renderBirth(birthFields, birthMode, bird);
    birthSeg.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      birthSeg.querySelectorAll('button').forEach((x) => x.classList.remove('active'));
      b.classList.add('active'); birthMode = b.dataset.v; renderBirth(birthFields, birthMode, bird);
    }));

    // 状态
    const statusSeg = page.querySelector('#statusSeg');
    const statusFields = page.querySelector('#statusFields');
    let status = bird ? bird.status : 'keeping';
    renderStatus(statusFields, status, bird);
    statusSeg.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      statusSeg.querySelectorAll('button').forEach((x) => x.classList.remove('active'));
      b.classList.add('active'); status = b.dataset.v; renderStatus(statusFields, status, bird);
    }));

    // 鸟爸妈
    setupParent(root, page, 'father', bird);
    setupParent(root, page, 'mother', bird);

    // 画廊上传
    const gallery = window.PhotoUpload.create({ existing: galleryPhotoIds, onUploaded: (ids) => { galleryPhotoIds = ids; } });
    page.querySelector('#galleryUpload').appendChild(gallery.el);

    // 性别
    const sexSeg = page.querySelector('#sexSeg');
    let sex = bird ? bird.sex : 'unknown';
    sexSeg.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      sexSeg.querySelectorAll('button').forEach((x) => x.classList.remove('active'));
      b.classList.add('active'); sex = b.dataset.v;
    }));

    // 保存
    page.querySelector('#saveBtn').addEventListener('click', async () => {
      const name = page.querySelector('#f-name').value.trim();
      if (!name) { window.toast('请填写昵称'); return; }

      // 出生日期校验
      const by = numOrNull(page.querySelector('#b-year')?.value);
      const bm = numOrNull(page.querySelector('#b-month')?.value);
      const bd = numOrNull(page.querySelector('#b-day')?.value);
      const nowYear = new Date().getFullYear();
      if (birthMode === 'year_only' || birthMode === 'year_month' || birthMode === 'full') {
        if (by !== null) {
          if (by > nowYear) { window.toast('出生年份不能是未来'); return; }
          if (by < 1900) { window.toast('出生年份不合理'); return; }
        }
      }
      if (birthMode === 'year_month' || birthMode === 'full') {
        if (bm !== null && (bm < 1 || bm > 12)) { window.toast('月份应为 1-12'); return; }
      }
      if (birthMode === 'full') {
        if (bd !== null && (bd < 1 || bd > 31)) { window.toast('日期应为 1-31'); return; }
      }

      // 安息日期校验
      if (status === 'deceased') {
        const dd = page.querySelector('#dd-date')?.value;
        if (dd) {
          const d = new Date(dd);
          if (d.getFullYear() > nowYear) { window.toast('离世日期不能是未来'); return; }
        }
      }

      // 上传头像（如有新图）
      if (avatarBlob) {
        const fd = new FormData();
        fd.append('files', avatarBlob, 'avatar.png');
        try {
          const resp = await window.API.post('/photos/upload', fd, { isForm: true, timeout: 15000 });
          // 为头像单独记录裁剪框：此处用普通上传，裁剪信息前端已用于生成 blob
          const photo = resp[0];
          avatarPhotoId = photo.id;
        } catch (e) { window.toast('头像上传失败'); return; }
      }
      const payload = {
        name, sex, breedTagId,
        genotypeTagId: genotypeTagIds.length ? JSON.stringify(genotypeTagIds) : null,
        ringId: page.querySelector('#f-ring').value.trim(),
        birthDateMode: birthMode,
        birthYear: numOrNull(page.querySelector('#b-year')?.value),
        birthMonth: numOrNull(page.querySelector('#b-month')?.value),
        birthDay: numOrNull(page.querySelector('#b-day')?.value),
        avatarPhotoId,
        source: page.querySelector('#f-source').value.trim(),
        notes: page.querySelector('#f-notes').value.trim(),
        status,
        galleryPhotoIds,
        parentPhotos,
        ...collectParent(root, page, 'father'),
        ...collectParent(root, page, 'mother'),
        ...collectStatus(statusFields, status),
      };
      try {
        if (isEdit) {
          await window.API.put(`/birds/${birdId}`, payload);
          window.toast('已保存');
          window.Router.go(`/bird/${birdId}`);
        } else {
          const created = await window.API.post('/birds', payload);
          window.toast('已添加');
          window.Router.go(`/bird/${created.id}`);
        }
      } catch (e) {
        window.toast(e.message || '保存失败');
      }
    });
  }

  function bindCounter(page, inputSel, counterSel, max) {
    const input = page.querySelector(inputSel);
    const counter = page.querySelector(counterSel);
    const upd = () => { counter.textContent = String(input.value.length); };
    input.addEventListener('input', upd); upd();
  }

  function renderBirth(container, mode, bird) {
    container.innerHTML = '';
    const ys = bird && bird.birthYear ? bird.birthYear : '';
    const ms = bird && bird.birthMonth ? bird.birthMonth : '';
    const ds = bird && bird.birthDay ? bird.birthDay : '';
    if (mode === 'year_only' || mode === 'year_month' || mode === 'full') {
      container.appendChild(field('年', 'b-year', ys, 'YYYY'));
    }
    if (mode === 'year_month' || mode === 'full') {
      container.appendChild(field('月', 'b-month', ms, 'MM'));
    }
    if (mode === 'full') {
      container.appendChild(field('日', 'b-day', ds, 'DD'));
    }
  }
  function field(label, id, val, ph) {
    const d = document.createElement('div'); d.style.flex = '1';
    d.innerHTML = `<span style="font-size:12px;color:var(--text-light)">${label}</span><input class="finput" id="${id}" placeholder="${ph}" value="${val}" inputmode="numeric" style="margin-top:4px"/>`;
    return d;
  }
  function renderStatus(container, status, bird) {
    container.innerHTML = '';
    if (status === 'transferred') {
      const t = bird && bird.transferType;
      container.innerHTML = `
        <div class="field" style="margin-top:4px"><span class="flabel">对象类型 <span class="req">*</span></span>
          <div class="seg" id="ttSeg">
            <button data-v="bird_friend" class="${t === 'bird_friend' ? 'active' : ''}">鸟友</button>
            <button data-v="friend" class="${t === 'friend' ? 'active' : ''}">朋友</button>
            <button data-v="colleague" class="${t === 'colleague' ? 'active' : ''}">同事</button>
          </div></div>
        <div class="field"><input class="finput" id="tt-note" maxlength="20" placeholder="备注（≤20字）" value="${bird && bird.transferNote ? window.Card.esc(bird.transferNote) : ''}"/></div>`;
      // 绑定对象类型选择事件
      container.querySelector('#ttSeg').querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
        container.querySelector('#ttSeg').querySelectorAll('button').forEach((x) => x.classList.remove('active'));
        b.classList.add('active');
      }));
    } else if (status === 'deceased') {
      const c = bird && bird.deathCause;
      container.innerHTML = `
        <div class="field" style="margin-top:4px"><span class="flabel">离世日期 <span class="req">*</span></span><input class="finput" id="dd-date" type="date" value="${bird && bird.deathDate ? bird.deathDate.slice(0, 10) : ''}" max="${new Date().toISOString().slice(0, 10)}"/></div>
        <div class="field"><span class="flabel">原因 <span class="req">*</span></span>
          <div class="seg" id="dcSeg">
            <button data-v="illness" class="${c === 'illness' ? 'active' : ''}">生病</button>
            <button data-v="accident" class="${c === 'accident' ? 'active' : ''}">意外</button>
            <button data-v="natural" class="${c === 'natural' ? 'active' : ''}">自然老去</button>
          </div></div>
        <div class="field"><input class="finput" id="dd-note" maxlength="50" placeholder="备注（≤50字）" value="${bird && bird.deathNote ? window.Card.esc(bird.deathNote) : ''}"/></div>`;
      // 绑定原因选择事件
      container.querySelector('#dcSeg').querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
        container.querySelector('#dcSeg').querySelectorAll('button').forEach((x) => x.classList.remove('active'));
        b.classList.add('active');
      }));
    }
  }
  function collectStatus(container, status) {
    if (status === 'transferred') {
      const seg = container.querySelector('#ttSeg');
      const t = seg ? seg.querySelector('button.active')?.dataset.v : null;
      return { transferType: t, transferNote: container.querySelector('#tt-note')?.value.trim() || null };
    }
    if (status === 'deceased') {
      const seg = container.querySelector('#dcSeg');
      const c = seg ? seg.querySelector('button.active')?.dataset.v : null;
      return { deathDate: container.querySelector('#dd-date')?.value || null, deathCause: c, deathNote: container.querySelector('#dd-note')?.value.trim() || null };
    }
    return {};
  }

  function parentSection(role, bird) {
    const p = bird ? (role === 'father' ? { type: bird.fatherType, ref: bird.fatherBird, text: bird.fatherText } : { type: bird.motherType, ref: bird.motherBird, text: bird.motherText }) : { type: null, ref: null, text: null };
    return `
      <div class="field">
        <span class="flabel">${role === 'father' ? '鸟爸' : '鸟妈'}</span>
        <div class="seg parent-type" data-role="${role}" id="pt-${role}">
          <button data-v="" class="${!p.type ? 'active' : ''}">不填</button>
          <button data-v="bird" class="${p.type === 'bird' ? 'active' : ''}">选鸟</button>
          <button data-v="text" class="${p.type === 'text' ? 'active' : ''}">文字</button>
        </div>
        <div id="pf-${role}" style="margin-top:8px"></div>
      </div>`;
  }

  function setupParent(rootPage, page, role, bird) {
    const seg = page.querySelector(`#pt-${role}`);
    const holder = page.querySelector(`#pf-${role}`);
    let type = bird ? (role === 'father' ? bird.fatherType : bird.motherType) : null;
    if (bird && role === 'father' && bird.fatherType === 'bird') holder.dataset.birdId = bird.fatherBirdId || '';
    if (bird && role === 'mother' && bird.motherType === 'bird') holder.dataset.birdId = bird.motherBirdId || '';
    if (bird) holder.dataset.text = role === 'father' ? (bird.fatherText || '') : (bird.motherText || '');
    renderParent(holder, role, type, bird);
    seg.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      seg.querySelectorAll('button').forEach((x) => x.classList.remove('active'));
      b.classList.add('active');
      type = b.dataset.v || null;
      renderParent(holder, role, type, bird);
    }));
  }

  async function renderParent(holder, role, type, bird) {
    holder.innerHTML = '';
    if (type === 'bird') {
      // 选择系统内鸟（性别过滤在父/母选择器体现）
      const list = await window.API.get('/birds', { status: 'all' });
      const needSex = role === 'father' ? 'male' : 'female';
      const candidates = list.filter((b) => b.sex === needSex);
      const currentId = holder.dataset.birdId || '';
      const sel = document.createElement('select');
      sel.className = 'finput';
      sel.innerHTML = `<option value="">— 选择${role === 'father' ? '公鸟' : '母鸟'} —</option>` +
        candidates.map((b) => `<option value="${b.id}" ${b.id === currentId ? 'selected' : ''}>${window.Card.esc(b.name)}</option>`).join('');
      sel.addEventListener('change', () => { holder.dataset.birdId = sel.value; });
      holder.appendChild(sel);
      if (!candidates.length) {
        const tip = document.createElement('div');
        tip.style.cssText = 'font-size:12px;color:var(--text-light);margin-top:6px';
        tip.textContent = `尚未有${role === 'father' ? '公鸟' : '母鸟'}档案，请先添加`;
        holder.appendChild(tip);
      }
    } else if (type === 'text') {
      const input = document.createElement('input');
      input.className = 'finput'; input.maxLength = 20; input.placeholder = '文字描述（≤20字）';
      input.value = holder.dataset.text || '';
      input.addEventListener('input', () => { holder.dataset.text = input.value.trim(); });
      holder.appendChild(input);
      // 父/母照片上传（与上方文字输入框保持间距）
      const up = window.PhotoUpload.create({ existing: parentPhotos[role], onUploaded: (ids) => { parentPhotos[role] = ids; } });
      up.el.style.marginTop = '10px';
      holder.appendChild(up.el);
    }
  }

  function collectParent(rootPage, page, role) {
    const holder = page.querySelector(`#pf-${role}`);
    const seg = page.querySelector(`#pt-${role}`);
    if (!holder || !seg) return {};
    const active = seg.querySelector('button.active');
    const type = active ? (active.dataset.v || null) : null;
    if (role === 'father') {
      if (type === 'bird') return { fatherType: 'bird', fatherBirdId: holder.dataset.birdId || null, fatherText: null };
      if (type === 'text') return { fatherType: 'text', fatherBirdId: null, fatherText: holder.dataset.text || null };
      return { fatherType: null, fatherBirdId: null, fatherText: null };
    } else {
      if (type === 'bird') return { motherType: 'bird', motherBirdId: holder.dataset.birdId || null, motherText: null };
      if (type === 'text') return { motherType: 'text', motherBirdId: null, motherText: holder.dataset.text || null };
      return { motherType: null, motherBirdId: null, motherText: null };
    }
  }

  function numOrNull(v) { return v === undefined || v === null || v === '' ? null : Number(v); }

  // 解析基因型：后端可能存 JSON 数组字符串或单个 ID
  function _parseGenotype(val) {
    if (!val) return [];
    if (Array.isArray(val)) return val;
    if (typeof val === 'string' && val.startsWith('[')) {
      try { return JSON.parse(val); } catch (_) { return []; }
    }
    return [val];
  }

  return { render };
})();

window.BirdFormPage = BirdFormPage;
