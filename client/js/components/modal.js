/* ============================================================
 * modal.js —— 底部弹出 / 居中弹窗
 * 用于删除确认、提示等。磨砂白底 + 遮罩。
 * ============================================================ */
const Modal = (() => {
  function ensureRoot() {
    let root = document.getElementById('modal-root');
    if (!root) {
      root = document.createElement('div');
      root.id = 'modal-root';
      document.body.appendChild(root);
    }
    return root;
  }

  /**
   * 弹出确认框
   * @param {object} opts { title, message, confirmText, cancelText, danger, onConfirm, onCancel }
   */
  function confirm(opts = {}) {
    const root = ensureRoot();
    const mask = document.createElement('div');
    mask.className = 'modal-mask';
    const danger = opts.danger !== false;
    mask.innerHTML = `
      <div class="modal-sheet ${opts.center ? 'center' : ''}">
        <div class="modal-icon ${danger ? 'is-danger' : ''}">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>
          </svg>
        </div>
        <div class="modal-title">${opts.title || '确认操作'}</div>
        <div class="modal-msg">${opts.message || ''}</div>
        <div class="modal-actions">
          <button class="btn-secondary modal-cancel">${opts.cancelText || '取消'}</button>
          <button class="btn-danger modal-confirm">${opts.confirmText || '确认'}</button>
        </div>
      </div>`;
    root.appendChild(mask);
    requestAnimationFrame(() => mask.classList.add('show'));
    return new Promise((resolve) => {
      const close = (val) => {
        mask.classList.remove('show');
        setTimeout(() => mask.remove(), 280);
        resolve(val);
      };
      mask.querySelector('.modal-cancel').addEventListener('click', () => { close(false); opts.onCancel && opts.onCancel(); });
      mask.querySelector('.modal-confirm').addEventListener('click', () => { close(true); opts.onConfirm && opts.onConfirm(); });
      mask.addEventListener('click', (e) => { if (e.target === mask) close(false); });
    });
  }

  /** 自定义内容弹层（如全屏图片查看器场景复用） */
  function custom(node, { center = false } = {}) {
    const root = ensureRoot();
    const mask = document.createElement('div');
    mask.className = 'modal-mask';
    const sheet = document.createElement('div');
    sheet.className = 'modal-sheet ' + (center ? 'center' : '');
    sheet.appendChild(node);
    mask.appendChild(sheet);
    root.appendChild(mask);
    requestAnimationFrame(() => mask.classList.add('show'));
    return {
      close() {
        mask.classList.remove('show');
        setTimeout(() => mask.remove(), 280);
      },
      el: mask,
    };
  }

  return { confirm, custom };
})();

window.Modal = Modal;
