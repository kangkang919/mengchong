/* ============================================================
 * api.js —— API 请求封装
 * basePath=/api，统一错误解析，超时 15s。业务数据不缓存（PRD §9.1）。
 * ============================================================ */
export const API = (() => {
  const BASE = '/api';
  const TIMEOUT = 15000;

  function _buildUrl(path, query) {
    let url = BASE + path;
    if (query) {
      const qs = Object.keys(query)
        .filter((k) => query[k] !== undefined && query[k] !== null && query[k] !== '')
        .map((k) => `${encodeURIComponent(k)}=${encodeURIComponent(query[k])}`)
        .join('&');
      if (qs) url += (url.includes('?') ? '&' : '?') + qs;
    }
    return url;
  }

  function _timeout(ms) {
    return new Promise((_, reject) => setTimeout(() => reject(new Error('请求超时')), ms));
  }

  async function request(path, { method = 'GET', query, body, isForm = false, timeout = TIMEOUT } = {}) {
    const url = _buildUrl(path, query);
    const opts = { method, headers: {} };
    if (body && !isForm) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    } else if (isForm) {
      opts.body = body; // FormData
    }
    try {
      const resp = await Promise.race([fetch(url, opts), _timeout(timeout)]);

      // 401 未授权
      if (resp.status === 401) {
        const isAuthEndpoint = path.startsWith('/auth/');
        if (!isAuthEndpoint) {
          // 非认证接口：清除登录状态，跳转登录页
          window._authChecked = false;
          window._currentUser = null;
          if (!window.location.hash.includes('/login')) {
            window.Router.go('/login');
          }
        }
        // 尝试读取后端返回的真实错误信息（如"邮箱或密码错误"）
        let msg = '请先登录';
        try {
          const j = await resp.json();
          if (j.message) msg = j.message;
        } catch (_) { /* 无 JSON 体则用默认提示 */ }
        const err = new Error(msg);
        err.code = 401;
        throw err;
      }

      let json;
      const ct = resp.headers.get('Content-Type') || '';
      if (ct.includes('application/json')) {
        json = await resp.json();
      } else {
        // 非 JSON（如导出文件、重定向）——原样返回
        return { _raw: resp };
      }
      if (json.code !== 0) {
        // 业务层 401（如 cookie 过期）
        if (json.code === 401) {
          window._authChecked = false;
          window._currentUser = null;
          if (!window.location.hash.includes('/login')) {
            window.Router.go('/login');
          }
        }
        const err = new Error(json.message || '请求失败');
        err.code = json.code;
        throw err;
      }
      return json.data;
    } catch (e) {
      if (e.message === '请求超时') throw e;
      if (e.code === 401) throw e; // 401 已处理，直接抛出
      if (!navigator.onLine) {
        const err = new Error('无网络连接');
        err.offline = true;
        throw err;
      }
      throw e;
    }
  }

  return {
    get: (path, query) => request(path, { method: 'GET', query }),
    post: (path, body, opts = {}) => request(path, { method: 'POST', body, ...opts }),
    put: (path, body, opts = {}) => request(path, { method: 'PUT', body, ...opts }),
    del: (path, query) => request(path, { method: 'DELETE', query }),
    // 原样 fetch（导出下载用）
    rawGet: (path, query) => request(path, { method: 'GET', query }),
    _buildUrl,
  };
})();

window.API = API;
