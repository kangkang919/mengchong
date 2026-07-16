/* 设置页 —— s3, 背景 bg-7
 * Logo + 名称 + 账号信息 + 标签管理入口 + 数据导出 + 退出登录 + 关于。
 */
const SettingsPage = (() => {
  async function render(root, params, query) {
    const page = document.createElement('div');
    page.className = 'fade-in';

    // 获取当前用户信息
    const user = window._currentUser || {};
    const email = user.email || '未登录';

    page.innerHTML = `
      <div class="page-title"><span class="pt-name">设置</span></div>
      <div class="content" style="top:108px">
        <div class="form-group">
          <div class="stitle" style="margin-top:0">账号</div>
          <div class="info-row">
            <span class="info-k">邮箱</span>
            <span class="info-v">${email}</span>
          </div>
          <div class="tag-row" id="logoutRow" style="cursor:pointer;margin-top:8px">
            <span class="tr-name" style="color:#E53935">退出登录</span>
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#E53935" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/></svg>
          </div>
        </div>

        <div class="form-group">
          <div class="stitle" style="margin-top:0">外观</div>
          <div class="theme-row">
            <span class="theme-label">背景风格</span>
            <div class="theme-toggle" id="themeToggle">
              <div class="theme-opt" data-val="light">
                <div class="theme-preview theme-light"></div>
                <span>亮色</span>
              </div>
              <div class="theme-opt" data-val="dark">
                <div class="theme-preview theme-dark"></div>
                <span>暗色</span>
              </div>
            </div>
          </div>
        </div>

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
    page.querySelector('#logoutRow').addEventListener('click', () => doLogout());

    // 主题切换
    const currentTheme = window.getTheme();
    const toggle = page.querySelector('#themeToggle');
    toggle.querySelectorAll('.theme-opt').forEach((opt) => {
      if (opt.dataset.val === currentTheme) opt.classList.add('active');
      opt.addEventListener('click', () => {
        toggle.querySelectorAll('.theme-opt').forEach(o => o.classList.remove('active'));
        opt.classList.add('active');
        window.setTheme(opt.dataset.val);
      });
    });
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

  async function doLogout() {
    if (!confirm('确定要退出登录吗？')) return;
    try {
      await window.API.post('/auth/logout');
    } catch (e) {
      // 即使 API 失败也清除本地状态
    }
    // 清除登录状态
    window._authChecked = false;
    window._currentUser = null;
    // 跳转登录页
    window.Router.go('/login');
    window.toast('已退出登录');
  }

  return { render };
})();

window.SettingsPage = SettingsPage;
