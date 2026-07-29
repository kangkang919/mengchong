/* ============================================================
 * router.js —— Hash 手写路由（无框架）
 * 路由表见 PRD §9.6
 * ============================================================ */
export const Router = (() => {
  /** @type {Map<string, Function>} 已编译的路由规则 */
  const routes = [];
  let notFoundHandler = null;
  let beforeEach = null;

  /**
   * 注册路由
   * @param {string} pattern 例如 "/bird/:id" 或 "/"
   * @param {Function} handler (params, query) => void
   */
  function add(pattern, handler) {
    const paramNames = [];
    const regexStr = pattern
      .replace(/\//g, '\\/')
      .replace(/:(\w+)/g, (_, name) => {
        paramNames.push(name);
        return '([^\\/]+)';
      });
    const regex = new RegExp('^' + regexStr + '$');
    routes.push({ regex, paramNames, handler });
  }

  function setNotFound(handler) {
    notFoundHandler = handler;
  }

  function setBeforeEach(fn) {
    beforeEach = fn;
  }

  function parseHash() {
    let hash = window.location.hash.slice(1) || '/';
    if (!hash.startsWith('/')) hash = '/' + hash;
    const [pathPart, queryPart] = hash.split('?');
    const query = {};
    if (queryPart) {
      queryPart.split('&').forEach((kv) => {
        const [k, v] = kv.split('=');
        if (k) query[decodeURIComponent(k)] = decodeURIComponent(v || '');
      });
    }
    return { path: pathPart, query };
  }

  async function resolve() {
    const { path, query } = parseHash();
    if (beforeEach) {
      const go = await beforeEach(path, query);
      if (go === false) return; // 阻止
    }
    for (const r of routes) {
      const m = path.match(r.regex);
      if (m) {
        const params = {};
        r.paramNames.forEach((name, i) => { params[name] = m[i + 1]; });
        r.handler(params, query);
        return;
      }
    }
    if (notFoundHandler) notFoundHandler(path);
  }

  function start() {
    window.addEventListener('hashchange', resolve);
    resolve();
  }

  /** 编程式导航 */
  function go(path) {
    if (window.location.hash.slice(1) === path) {
      resolve(); // 相同路径强制刷新
    } else {
      window.location.hash = path;
    }
  }

  return { add, start, go, setNotFound, setBeforeEach, parseHash };
})();

window.Router = Router;
