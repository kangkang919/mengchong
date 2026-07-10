/* ============================================================
 * photo-upload.js —— 批量上传网格（≤6 张，压缩进度）
 * 调用 API.upload，上传后回调 onUploaded(photoId/list)。
 * ============================================================ */
const PhotoUpload = (() => {
  const MAX = 6;

  /**
   * @param {object} opts {
   *   existing: string[] (已有 photoId 列表),
   *   onUploaded: (allIds) => void,
   *   single: boolean (是否单张，如头像用 Cropper 单独处理，此组件做画廊)
   * }
   * @returns {{el:HTMLElement, getIds:()=>string[]}}
   */
  function create(opts = {}) {
    const ids = (opts.existing || []).slice();
    const el = document.createElement('div');
    el.className = 'photo-upload';
    render();
    return { el, getIds: () => ids.slice(), clear: () => { ids.length = 0; render(); } };

    function render() {
      el.innerHTML = '';
      // 已上传缩略图
      ids.forEach((id, idx) => {
        const cell = document.createElement('div');
        cell.className = 'pu-cell';
        cell.innerHTML = `<img src="/api/photos/${id}/thumb" alt=""/><button class="pu-del" aria-label="删除">×</button>`;
        cell.querySelector('.pu-del').addEventListener('click', () => {
          ids.splice(idx, 1);
          render();
          opts.onUploaded && opts.onUploaded(ids.slice());
        });
        el.appendChild(cell);
      });
      // 添加按钮
      if (ids.length < MAX) {
        const add = document.createElement('label');
        add.className = 'pu-add';
        add.innerHTML = `
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M5 12h14"/></svg>
          <span class="pu-progress" hidden></span>`;
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = 'image/*';
        input.multiple = true;
        input.style.display = 'none';
        add.appendChild(input);
        el.appendChild(add);
        input.addEventListener('change', async (e) => {
          const files = Array.from(e.target.files || []);
          if (!files.length) return;
          const remain = MAX - ids.length;
          const picked = files.slice(0, remain);
          const progress = add.querySelector('.pu-progress');
          progress.hidden = false;
          progress.textContent = '上传中…';
          try {
            const fd = new FormData();
            picked.forEach((f) => fd.append('files', f));
            const resp = await window.API.post('/photos/upload', fd, { isForm: true, timeout: 15000 });
            const list = resp || [];
            list.forEach((p) => ids.push(p.id));
            progress.hidden = true;
            render();
            opts.onUploaded && opts.onUploaded(ids.slice());
            window.toast('上传成功');
          } catch (err) {
            progress.hidden = true;
            window.toast(err.offline ? '无网络连接' : (err.message || '上传失败'));
          }
        });
      }
    }
  }

  return { create, MAX };
})();

window.PhotoUpload = PhotoUpload;
