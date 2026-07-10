/* ============================================================
 * store.js —— 简易内存状态管理
 * 硬约束：禁用 localStorage / IndexedDB / sessionStorage。
 * 所有业务数据仅存于内存，刷新即清空，数据一律走 API。
 * ============================================================ */
export const Store = (() => {
  /** @type {Record<string, any>} */
  const state = {
    currentBird: null,
    currentBreeding: null,
    currentKnowledge: null,
    pageData: null,
  };

  function get(key) {
    return state[key];
  }

  function set(key, value) {
    state[key] = value;
    return value;
  }

  function clear(key) {
    if (key === undefined) {
      Object.keys(state).forEach((k) => { state[k] = null; });
    } else {
      state[key] = null;
    }
  }

  return { get, set, clear };
})();

// 暴露到全局
window.Store = Store;
