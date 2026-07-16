/* 登录页 —— 全屏居中玻璃拟态卡片
 * 邮箱 + 密码 + 登录按钮，支持暗色模式。
 */
const LoginPage = (() => {
  async function render(root) {
    const page = document.createElement('div');
    page.className = 'fade-in';
    page.innerHTML = `
      <div class="login-wrap">
        <div class="login-card">
          <img class="login-logo" src="assets/icons/logo-boot.png" alt="萌宠档案" onerror="this.style.display='none'" />
          <div class="login-title">萌宠档案</div>
          <div class="login-sub">登录后即可管理你的鹦鹉档案</div>

          <div class="login-form">
            <div class="login-field">
              <label class="login-label">邮箱</label>
              <input type="email" class="finput login-input" id="loginEmail" placeholder="请输入邮箱地址" autocomplete="email" />
            </div>
            <div class="login-field">
              <label class="login-label">密码</label>
              <input type="password" class="finput login-input" id="loginPassword" placeholder="请输入密码" autocomplete="current-password" />
            </div>
            <div class="login-error" id="loginError"></div>
            <button class="btn-primary login-btn" id="loginBtn">登 录</button>
          </div>
        </div>
      </div>`;
    root.appendChild(page);

    const emailInput = page.querySelector('#loginEmail');
    const pwdInput = page.querySelector('#loginPassword');
    const errorEl = page.querySelector('#loginError');
    const btn = page.querySelector('#loginBtn');

    // 回车提交
    pwdInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') doLogin();
    });
    emailInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') pwdInput.focus();
    });

    btn.addEventListener('click', doLogin);

    async function doLogin() {
      const email = emailInput.value.trim();
      const password = pwdInput.value;
      errorEl.textContent = '';
      errorEl.classList.remove('show');

      if (!email) { showError('请输入邮箱'); emailInput.focus(); return; }
      if (!password) { showError('请输入密码'); pwdInput.focus(); return; }

      btn.disabled = true;
      btn.textContent = '登录中…';

      try {
        const data = await window.API.post('/auth/login', { email, password });
        // 登录成功，重置认证缓存标记，通知路由守卫
        window._authChecked = true;
        window._currentUser = data.user;
        window.toast('登录成功');
        window.Router.go('/');
      } catch (e) {
        showError(e.message || '登录失败，请检查邮箱和密码');
        btn.disabled = false;
        btn.textContent = '登 录';
      }
    }

    function showError(msg) {
      errorEl.textContent = msg;
      errorEl.classList.add('show');
      btn.disabled = false;
      btn.textContent = '登 录';
    }
  }

  return { render };
})();

window.LoginPage = LoginPage;
export { LoginPage };
