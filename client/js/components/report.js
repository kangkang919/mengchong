/* ============================================================
 * report.js —— 成长报告
 * 流程：GET /api/reports/bird/:id 聚合 → 渲染 750px 宽 DOM
 *      → html2canvas 生成 PNG → 预览 → 保存相册 / 系统分享。
 *
 * 注意（B-2 合理例外）：下方 buildHtml 离屏 DOM 字符串中的颜色
 * 一律用内联 hex（如 #fff / #3E8BD8 / #103a5e），而非 CSS 变量。
 * 原因：该 DOM 由 html2canvas 在屏幕外离屏渲染导出为图片，
 * 内联 hex 可保证导出图片颜色精确、与运行时 variables.css 变量体系
 * 解耦，避免 html2canvas 对内联 style 之外变量的解析差异。
 * 故此处硬编码属合规例外，不予变量化。
 * ============================================================ */
const Report = (() => {
  let h2cPromise = null;
  function _ensureH2C() {
    if (window.html2canvas) return Promise.resolve(window.html2canvas);
    if (h2cPromise) return h2cPromise;
    h2cPromise = new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js';
      s.onload = () => resolve(window.html2canvas);
      s.onerror = () => reject(new Error('html2canvas 加载失败'));
      document.head.appendChild(s);
    });
    return h2cPromise;
  }

  async function open(birdId) {
    window.toast('正在生成报告…');
    let data;
    try {
      data = await window.API.get(`/reports/bird/${birdId}`);
    } catch (e) {
      window.toast(e.offline ? '无网络连接' : '报告生成失败');
      return;
    }
    if (!data) { window.toast('未找到数据'); return; }

    // 渲染 750px DOM
    const host = document.createElement('div');
    host.style.cssText = 'position:fixed;left:-9999px;top:0;width:750px;background:#B8E0F0;font-family:"Noto Sans SC",sans-serif;';
    host.innerHTML = buildHtml(data);
    document.body.appendChild(host);

    try {
      await _ensureH2C();
      const canvas = await window.html2canvas(host, { width: 750, backgroundColor: '#B8E0F0', scale: 2, useCORS: true });
      const dataUrl = canvas.toDataURL('image/png');
      host.remove();
      showPreview(dataUrl, birdId);
    } catch (e) {
      host.remove();
      window.toast('生成图片失败');
      console.error(e);
    }
  }

  function buildHtml(d) {
    const cover = d.cover || {};
    const parents = d.parents || {};
    const timeline = d.timeline || [];
    const ending = d.ending || {};
    const avatar = cover.avatarUrl ? `<img src="${cover.avatarUrl}" style="width:160px;height:160px;border-radius:50%;object-fit:cover;border:4px solid #fff"/>` : `<div style="width:160px;height:160px;border-radius:50%;background:#3E8BD8;color:#fff;font-size:64px;display:flex;align-items:center;justify-content:center;font-family:'Noto Sans SC',serif">${(cover.name || '?').charAt(0)}</div>`;
    const sexTxt = { male: '公', female: '母', unknown: '未知' }[cover.sex] || '';
    const birthTxt = birthText(cover);

    const parentHtml = `
      <div style="display:flex;justify-content:space-around;margin-top:18px">
        ${parentCard(parents.father, '鸟爸')}
        ${parentCard(parents.mother, '鸟妈')}
      </div>`;

    const tlHtml = timeline.length
      ? timeline.map((t) => `
        <div style="background:rgba(255,255,255,0.82);border-radius:16px;padding:14px 16px;margin-bottom:12px;box-shadow:0 4px 16px rgba(20,60,100,0.12)">
          <div style="display:flex;align-items:center;gap:8px">
            <span style="background:#70BB9B;color:#fff;font-size:13px;padding:3px 10px;border-radius:9px">${esc(t.stageName)}</span>
            <span style="color:#5f87ab;font-size:13px">${esc((t.date || '').slice(0, 10))}</span>
          </div>
          ${t.content ? `<div style="margin-top:8px;color:#103a5e;font-size:15px;line-height:1.7">${esc(t.content)}</div>` : ''}
          ${t.photoUrls && t.photoUrls.length ? `<div style="display:flex;gap:6px;margin-top:8px;flex-wrap:wrap">${t.photoUrls.slice(0, 3).map((u) => `<img src="${u}" style="width:90px;height:90px;object-fit:cover;border-radius:10px"/>`).join('')}</div>` : ''}
        </div>`).join('')
      : '<div style="color:#5f87ab;font-size:14px;text-align:center;padding:20px">暂无繁殖阶段记录</div>';

    return `
      <div style="padding:32px 28px;color:#103a5e">
        <!-- 封面 -->
        <div style="background:rgba(255,255,255,0.85);border-radius:24px;padding:30px 24px;text-align:center;box-shadow:0 6px 24px rgba(20,60,100,0.14)">
          ${avatar}
          <div style="font-family:'Noto Sans SC',serif;font-size:34px;font-weight:700;margin-top:14px">${esc(cover.name || '未命名')}</div>
          <div style="margin-top:8px;color:#3d6a8c;font-size:16px">${[sexTxt, cover.breed].filter(Boolean).join(' · ')}</div>
          <div style="margin-top:4px;color:#5f87ab;font-size:14px">${birthTxt}</div>
        </div>
        <!-- 亲鸟 -->
        <div style="font-family:'Noto Sans SC',serif;font-size:22px;font-weight:700;margin:26px 4px 8px;color:#103a5e">亲鸟</div>
        ${parentHtml}
        <!-- 时间线 -->
        <div style="font-family:'Noto Sans SC',serif;font-size:22px;font-weight:700;margin:26px 4px 12px;color:#103a5e">成长时间线</div>
        ${tlHtml}
        <!-- 结尾 -->
        <div style="background:rgba(255,255,255,0.85);border-radius:24px;padding:22px 24px;margin-top:18px;text-align:center">
          <div style="font-family:'Noto Sans SC',serif;font-size:20px;font-weight:700">${statusLabel(ending.status)}</div>
          <div style="color:#5f87ab;font-size:14px;margin-top:6px">${esc(ending.ageText || '')}</div>
        </div>
        <div style="text-align:center;color:#5f87ab;font-size:12px;margin-top:18px">萌宠档案 · 每只鹦鹉的成长故事本</div>
      </div>`;
  }

  function parentCard(p, label) {
    if (!p) return `<div style="text-align:center"><div style="color:#5f87ab;font-size:13px">${label}</div><div style="color:#103a5e;font-size:15px;margin-top:4px">未设置</div></div>`;
    const avatar = p.avatarUrl ? `<img src="${p.avatarUrl}" style="width:64px;height:64px;border-radius:50%;object-fit:cover;border:2px solid #fff"/>` : `<div style="width:64px;height:64px;border-radius:50%;background:#3E8BD8;color:#fff;font-size:24px;display:flex;align-items:center;justify-content:center">${(p.name || '?').charAt(0)}</div>`;
    return `<div style="text-align:center"><div style="color:#5f87ab;font-size:13px">${label}</div>${avatar}<div style="color:#103a5e;font-size:15px;margin-top:6px">${esc(p.name || '')}</div></div>`;
  }

  function birthText(cover) {
    if (!cover || cover.birthDateMode === 'unknown') return '出生日期未知';
    if (cover.birthDateMode === 'year_only') return `${cover.birthYear} 年起`;
    if (cover.birthDateMode === 'year_month') return `${cover.birthYear} 年 ${cover.birthMonth} 月`;
    return `${cover.birthYear} 年 ${cover.birthMonth} 月 ${cover.birthDay} 日`;
  }
  function statusLabel(s) { return { keeping: '正在陪伴中', transferred: '已去往新家', deceased: '永远被怀念' }[s] || '在养'; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

  function showPreview(dataUrl, birdId) {
    const node = document.createElement('div');
    node.className = 'report-preview';
    node.innerHTML = `
      <div style="font-family:'Noto Sans SC',serif;font-size:18px;font-weight:700;color:var(--text-dark)">成长报告</div>
      <img src="${dataUrl}" alt="成长报告"/>
      <div class="report-actions">
        <button class="btn-secondary" id="rpSave">保存到相册</button>
        <button class="btn-primary" id="rpShare">分享</button>
      </div>`;
    const modal = window.Modal.custom(node, { center: true });
    node.querySelector('#rpSave').addEventListener('click', async () => {
      const a = document.createElement('a');
      a.href = dataUrl; a.download = `成长报告_${birdId}.png`;
      document.body.appendChild(a); a.click(); a.remove();
      window.toast('已保存，可到相册查看');
    });
    node.querySelector('#rpShare').addEventListener('click', async () => {
      try {
        const blob = await (await fetch(dataUrl)).blob();
        const file = new File([blob], `成长报告_${birdId}.png`, { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], title: '萌宠成长报告' });
        } else {
          const a = document.createElement('a');
          a.href = dataUrl; a.download = `成长报告_${birdId}.png`;
          document.body.appendChild(a); a.click(); a.remove();
          window.toast('当前环境不支持系统分享，已保存图片');
        }
      } catch (e) {
        window.toast('分享已取消');
      }
    });
  }

  return { open };
})();

window.Report = Report;
