/* ============================================================
 * cropper.js —— Cropper.js 封装（正方形头像裁切）
 * 通过 CDN 异步加载 Cropper；返回裁剪后的 Blob 与 crop box 信息。
 * ============================================================ */
const CropperWrap = (() => {
  let loadingPromise = null;

  function _ensureCropper() {
    if (window.Cropper) return Promise.resolve(window.Cropper);
    if (loadingPromise) return loadingPromise;
    loadingPromise = new Promise((resolve, reject) => {
      const link = document.createElement('link');
      link.rel = 'stylesheet';
      link.href = 'https://cdn.jsdelivr.net/npm/cropperjs@1.6.2/dist/cropper.min.css';
      document.head.appendChild(link);
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/npm/cropperjs@1.6.2/dist/cropper.min.js';
      script.onload = () => resolve(window.Cropper);
      script.onerror = () => reject(new Error('Cropper.js 加载失败'));
      document.head.appendChild(script);
    });
    return loadingPromise;
  }

  /**
   * 打开头像裁切弹层
   * @param {File} file 原图文件
   * @returns {Promise<{blob:Blob, dataUrl:string, box:object}|null>}
   */
  async function open(file) {
    await _ensureCropper();
    const Modal = window.Modal;
    const node = document.createElement('div');
    node.className = 'cropper-wrap';
    node.innerHTML = `
      <div class="cropper-stage"><img class="cropper-img" alt="crop"/></div>
      <div class="cropper-bar">
        <button class="btn-secondary cropper-cancel">取消</button>
        <button class="btn-primary cropper-ok">确认裁剪</button>
      </div>`;
    const modal = Modal.custom(node, { center: true });
    const img = node.querySelector('.cropper-img');
    const reader = new FileReader();
    await new Promise((res) => {
      reader.onload = () => { img.src = reader.result; res(); };
      reader.readAsDataURL(file);
    });
    const cropper = new window.Cropper(img, {
      aspectRatio: 1,
      viewMode: 1,
      autoCropArea: 0.9,
      background: false,
      dragMode: 'move',
    });
    return new Promise((resolve) => {
      node.querySelector('.cropper-cancel').addEventListener('click', () => { cropper.destroy(); modal.close(); resolve(null); });
      node.querySelector('.cropper-ok').addEventListener('click', () => {
        const canvas = cropper.getCroppedCanvas({ width: 400, height: 400 });
        canvas.toBlob((blob) => {
          const dataUrl = canvas.toDataURL('image/png');
          const data = cropper.getData(true); // 原图坐标系裁剪框
          cropper.destroy();
          modal.close();
          resolve({ blob, dataUrl, box: { x: data.x, y: data.y, width: data.width, height: data.height } });
        }, 'image/png');
      });
    });
  }

  return { open };
})();

window.CropperWrap = CropperWrap;
