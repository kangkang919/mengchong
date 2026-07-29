/* 登录页 —— 全屏居中玻璃拟态卡片
 * 支持两种登录方式：邮箱+密码 / Magic Link 邮箱链接。
 */

async function render(root) {
  const page = document.createElement('div');
  page.className = 'fade-in';

  // 检查 URL 参数是否有错误信息
  const urlParams = new URLSearchParams(window.location.hash.split('?')[1] || '');
  const urlError = urlParams.get('error') || '';

  page.innerHTML = `
    <div class="login-wrap">
      <div class="login-card">
        <img class="login-logo" src="assets/icons/logo-boot.png" alt="萌宠档案" onerror="this.style.display='none'" />
        <div class="login-title">萌宠档案</div>
        <div class="login-sub">登录后即可管理你的鹦鹉档案</div>

        <div class="login-form" id="loginForm">
          <!-- 密码登录模式 -->
          <div id="pwdMode">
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
            <div class="login-switch">
              <span class="login-switch-btn" id="toMagicBtn">邮箱链接登录</span>
            </div>
          </div>

          <!-- Magic Link 模式 -->
          <div id="magicMode" style="display:none">
            <div class="login-field">
              <label class="login-label">邮箱</label>
              <input type="email" class="finput login-input" id="magicEmail" placeholder="请输入邮箱地址" autocomplete="email" />
            </div>
            <div class="login-error" id="magicError"></div>
            <div id="magicSuccess" style="display:none">
              <div class="login-success">登录链接已发送，请查收邮件</div>
            </div>
            <button class="btn-primary login-btn" id="magicBtn">发送登录链接</button>
            <div class="login-switch">
              <span class="login-switch-btn" id="toPwdBtn">返回密码登录</span>
            </div>
          </div>
        </div>
      </div>
    </div>`;
  root.appendChild(page);

  // 元素引用
  const pwdMode = page.querySelector('#pwdMode');
  const magicMode = page.querySelector('#magicMode');
  const loginEmail = page.querySelector('#loginEmail');
  const loginPwd = page.querySelector('#loginPassword');
  const loginError = page.querySelector('#loginError');
  const loginBtn = page.querySelector('#loginBtn');
  const magicEmail = page.querySelector('#magicEmail');
  const magicError = page.querySelector('#magicError');
  const magicSuccess = page.querySelector('#magicSuccess');
  const magicBtn = page.querySelector('#magicBtn');

  // 如果 URL 带错误参数，显示错误
  if (urlError) {
    showError(loginError, urlError);
    loginBtn.disabled = false;
    loginBtn.textContent = '登 录';
  }

  // 切换模式
  page.querySelector('#toMagicBtn').addEventListener('click', () => {
    pwdMode.style.display = 'none';
    magicMode.style.display = '';
    // 同步邮箱
    magicEmail.value = loginEmail.value;
    magicEmail.focus();
  });
  page.querySelector('#toPwdBtn').addEventListener('click', () => {
    magicMode.style.display = 'none';
    pwdMode.style.display = '';
    loginEmail.value = magicEmail.value;
    loginEmail.focus();
  });

  // 密码登录
  loginPwd.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') doLogin();
  });
  loginEmail.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') loginPwd.focus();
  });
  loginBtn.addEventListener('click', doLogin);

  // Magic Link
  magicEmail.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') doMagicLink();
  });
  magicBtn.addEventListener('click', doMagicLink);

  async function doLogin() {
    const email = loginEmail.value.trim();
    const password = loginPwd.value;
    clearError(loginError);

    if (!email) { showError(loginError, '请输入邮箱'); loginEmail.focus(); return; }
    if (!password) { showError(loginError, '请输入密码'); loginPwd.focus(); return; }

    loginBtn.disabled = true;
    loginBtn.textContent = '登录中…';

    try {
      const data = await window.API.post('/auth/login', { email, password });
      window._authChecked = true;
      window._currentUser = data.user;
      window.toast('登录成功');
      window.Router.go('/');
    } catch (e) {
      showError(loginError, e.message || '登录失败，请检查邮箱和密码');
    }
  }

  async function doMagicLink() {
    const email = magicEmail.value.trim();
    clearError(magicError);
    magicSuccess.style.display = 'none';

    if (!email) { showError(magicError, '请输入邮箱'); magicEmail.focus(); return; }

    magicBtn.disabled = true;
    magicBtn.textContent = '发送中…';

    try {
      await window.API.post('/auth/magic-link/send', { email });
      magicSuccess.style.display = '';
      magicBtn.style.display = 'none';
    } catch (e) {
      showError(magicError, e.message || '发送失败，请稍后重试');
    }
  }

  function showError(el, msg) {
    el.textContent = msg;
    el.classList.add('show');
    loginBtn.disabled = false;
    loginBtn.textContent = '登 录';
    magicBtn.disabled = false;
    magicBtn.textContent = '发送登录链接';
  }

  function clearError(el) {
    el.textContent = '';
    el.classList.remove('show');
  }
}

export { render };
