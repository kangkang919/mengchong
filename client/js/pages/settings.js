/* 设置页 —— s3, 背景 bg-7
 * Logo + 名称 + 标签管理入口 + 数据导出 + 关于。
 */
const SettingsPage = (() => {
  async function render(root, params, query) {
    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <div class="page-title"><span class="pt-name">设置</span></div>
      <div class="content" style="top:108px">
        <div class="form-group">
          <div class="stitle" style="margin-top:0">数据与内容</div>
          <a class="tag-row" href="#/settings/tags" style="text-decoration:none;color:inherit">
            <span class="tr-name">标签管理</span>
            <span class="tr-count"></span>
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>
          </a>
          <div class="tag-row" id="exportRow" style="cursor:pointer">
            <span class="tr-name">导出全部数据（JSON）</span>
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>
          </div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">关于</div>
          <div class="info-row"><span class="info-k">定位</span><span class="info-v">记录鹦鹉一生，分享它的故事</span></div>
          <div class="info-row"><span class="info-k">形态</span><span class="info-v">H5 单页应用（PWA）</span></div>
          <div class="info-row"><span class="info-k">存储</span><span class="info-v">本地 SQLite · 图片云存储</span></div>
          <div class="info-row"><span class="info-k">开发</span><span class="info-v">1243177461@qq.com</span></div>
        </div>

        <div class="settings-logo" style="margin-top:20px">
          <img src="assets/icons/logo-settings.png" alt="萌宠档案" onerror="this.style.display='none'"/>
          <div class="sl-name">萌宠档案</div>
          <div class="sl-ver">v1.0 · 每只鹦鹉的成长故事本</div>
        </div>
      </div>`;
    root.appendChild(page);

    page.querySelector('#exportRow').addEventListener('click', () => doExport());
  }

  async function doExport() {
    try {
      window.toast('正在导出…');
      const a = document.createElement('a');
      a.href = '/api/export';
      a.download = 'mengchong-export.json';
      document.body.appendChild(a); a.click(); a.remove();
    } catch (e) {
      window.toast('导出失败');
    }
  }

  return { render };
})();

window.SettingsPage = SettingsPage;
