/* ============================================================
 * tag-input.js —— 标签选择器（含新建）
 * 展示已有标签 + 新建输入框；选择后高亮；受 maxChars 限制。
 * ============================================================ */
const TagInput = (() => {
  /**
   * @param {object} opts {
   *   category: 'breed'|'genotype'|'breeding_stage'|'knowledge_category',
   *   maxChars: number,
   *   multiple: boolean (是否多选，默认 true),
   *   value: string|string[] (已选 tagId),
   *   allowCreate: boolean (是否允许新建，默认 true),
   *   onClear: boolean (允许清空选择，仅单选时)
   * }
   * @returns {{el, getSelected, refresh, setValue}}
   */
  async function create(opts = {}) {
    const category = opts.category;
    const maxChars = opts.maxChars || 6;
    const multiple = opts.multiple !== false;
      const maxSelect = opts.maxSelect || 99;  // 多选上限
    let selected = opts.value ? (Array.isArray(opts.value) ? opts.value.slice() : [opts.value]) : [];
    const el = document.createElement('div');
    el.className = 'tag-input';

    const allTags = await window.API.get('/tags', { category });
    renderTags();

    function renderTags() {
      el.innerHTML = '';
      const wrap = document.createElement('div');
      wrap.className = 'ti-list';
      allTags.forEach((t) => {
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'tag-chip' + (selected.includes(t.id) ? ' active' : '');
        chip.textContent = t.name;
        chip.addEventListener('click', () => {
          if (multiple) {
            if (selected.includes(t.id)) selected = selected.filter((x) => x !== t.id);
            else if (selected.length < maxSelect) selected.push(t.id);
            else { window.toast(`最多选择${maxSelect}个`); return; }
          } else {
            selected = selected.includes(t.id) ? [] : [t.id];
          }
          renderTags();
          opts.onChange && opts.onChange(selected.slice());
        });
        wrap.appendChild(chip);
      });
      el.appendChild(wrap);

      // 新建输入
      if (opts.allowCreate !== false) {
        const row = document.createElement('div');
        row.className = 'ti-new';
        const input = document.createElement('input');
        input.className = 'finput';
        input.placeholder = `新建标签（≤${maxChars}字）`;
        input.maxLength = maxChars;
        const btn = document.createElement('button');
        btn.className = 'btn-secondary';
        btn.textContent = '添加';
        btn.style.height = '44px';
        btn.addEventListener('click', async () => {
          const name = input.value.trim();
          if (!name) return;
          if (name.length > maxChars) { window.toast(`不能超过${maxChars}字`); return; }
          try {
            const t = await window.API.post('/tags', { name, category, maxChars });
            allTags.push(t);
            if (!selected.includes(t.id)) {
              if (multiple) selected.push(t.id);
              else selected = [t.id];
            }
            input.value = '';
            renderTags();
            opts.onChange && opts.onChange(selected.slice());
          } catch (err) {
            window.toast(err.message || '创建失败');
          }
        });
        input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); btn.click(); } });
        row.appendChild(input);
        row.appendChild(btn);
        el.appendChild(row);
      }
    }

    return {
      el,
      getSelected: () => selected.slice(),
      getSelectedId: () => (multiple ? selected.slice() : (selected[0] || null)),
      refresh: renderTags,
      setValue: (v) => { selected = v ? (Array.isArray(v) ? v.slice() : [v]) : []; renderTags(); },
    };
  }

  return { create };
})();

window.TagInput = TagInput;
