/* 设置页 —— s3, 背景 bg-7
 * Logo + 名称 + 账号信息 + 修改密码 + 标签管理入口 + 数据导出 + 退出登录 + 关于。
 */
const SettingsPage = (() => {
  async function render(root, params, query) {
    const page = document.createElement('div');
    page.className = 'fade-in';

    // 获取当前用户信息
    const user = window._currentUser || {};
    const email = user.email || '未登录';

    // 检查用户是否已设置密码
    let hasPassword = true;
    try {
      const data = await window.API.get('/auth/has-password');
      hasPassword = data.hasPassword;
    } catch (e) { /* 忽略 */ }

    page.innerHTML = `
      <div class="page-title"><span class="pt-name">设置</span></div>
      <div class="content" style="top:108px">
        <div class="form-group">
          <div class="stitle" style="margin-top:0">账号</div>
          <div class="info-row">
            <span class="info-k">邮箱</span>
            <span class="info-v">${email}</span>
          </div>
          <div class="tag-row" id="changePwdRow" style="cursor:pointer">
            <span class="tr-name">${hasPassword ? '修改密码' : '设置密码'}</span>
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l6-6-6-6"/></svg>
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
    page.querySelector('#changePwdRow').addEventListener('click', () => showChangePwdModal(hasPassword));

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

  function showChangePwdModal(hasOldPassword) {
    // 创建弹窗：修改密码（有旧密码）或设置密码（Magic Link 用户）
    const isChange = hasOldPassword;
    const overlay = document.createElement('div');
    overlay.className = 'modal-mask';
    overlay.innerHTML = `
      <div class="modal-sheet center" style="max-width:320px;padding:24px">
        <div class="modal-title">${isChange ? '修改密码' : '设置密码'}</div>
        <div style="margin-top:16px">
          ${isChange ? `
          <div class="login-field">
            <label class="login-label">旧密码</label>
            <input type="password" class="finput login-input" id="oldPwd" placeholder="请输入旧密码" />
          </div>` : ''}
          <div class="login-field">
            <label class="login-label">${isChange ? '新密码' : '密码'}</label>
            <input type="password" class="finput login-input" id="newPwd" placeholder="请输入密码（至少6位）" />
          </div>
          <div class="login-field">
            <label class="login-label">确认密码</label>
            <input type="password" class="finput login-input" id="confirmPwd" placeholder="请再次输入密码" />
          </div>
          <div class="login-error" id="pwdError"></div>
        </div>
        <div class="modal-actions" style="margin-top:16px">
          <button class="btn-secondary" id="pwdCancel">取消</button>
          <button class="btn-primary" id="pwdConfirm">${isChange ? '确认修改' : '设置密码'}</button>
        </div>
      </div>`;
    document.body.appendChild(overlay);
    requestAnimationFrame(() => overlay.classList.add('show'));

    const oldPwd = overlay.querySelector('#oldPwd');
    const newPwd = overlay.querySelector('#newPwd');
    const confirmPwd = overlay.querySelector('#confirmPwd');
    const errorEl = overlay.querySelector('#pwdError');
    const confirmBtn = overlay.querySelector('#pwdConfirm');

    overlay.querySelector('#pwdCancel').addEventListener('click', () => { overlay.classList.remove('show'); setTimeout(() => overlay.remove(), 300); });
    overlay.addEventListener('click', (e) => { if (e.target === overlay) { overlay.classList.remove('show'); setTimeout(() => overlay.remove(), 300); } });

    confirmBtn.addEventListener('click', async () => {
      const oldVal = oldPwd ? oldPwd.value.trim() : '';
      const newVal = newPwd.value;
      const confirmVal = confirmPwd.value;
      errorEl.textContent = '';
      errorEl.classList.remove('show');

      if (isChange && !oldVal) { showError('请输入旧密码'); return; }
      if (newVal.length < 6) { showError('密码至少 6 位'); return; }
      if (newVal !== confirmVal) { showError('两次输入的密码不一致'); return; }

      confirmBtn.disabled = true;
      confirmBtn.textContent = '处理中…';

      try {
        if (isChange) {
          await window.API.post('/auth/change-password', { oldPassword: oldVal, newPassword: newVal });
        } else {
          await window.API.post('/auth/set-password', { password: newVal });
        }
        overlay.classList.remove('show');
        setTimeout(() => overlay.remove(), 300);
        window.toast(isChange ? '密码修改成功' : '密码设置成功');
      } catch (e) {
        showError(e.message || '操作失败');
        confirmBtn.disabled = false;
        confirmBtn.textContent = isChange ? '确认修改' : '设置密码';
      }
    });

    function showError(msg) {
      errorEl.textContent = msg;
      errorEl.classList.add('show');
    }
  }

  return { render };
})();

window.SettingsPage = SettingsPage;
