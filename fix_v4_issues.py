# -*- coding: utf-8 -*-
"""
fix_v4_issues.py — 修复 v4 的 3 个问题，从原始 v4 重建 v5
"""
import io, re

SRC = r"D:\Project Qoder\mc\web\mengchong-shinkai-v4.html"
OUT = r"D:\Project Qoder\mc\web\mengchong-shinkai-v5.html"

html = io.open(SRC, "r", encoding="utf-8").read()

# ============================================================
# 1. 减少顶部留白
# ============================================================
html = html.replace(
    "  .content { position:absolute; top:104px; left:0; right:0; bottom:100px; overflow-y:auto; overflow-x:hidden;\n    padding:4px 16px 0; z-index:10; }",
    "  .content { position:absolute; top:70px; left:0; right:0; bottom:100px; overflow-y:auto; overflow-x:hidden;\n    padding:2px 16px 0; z-index:10; }"
)
html = html.replace(
    "  .phead { display:flex; align-items:center; justify-content:space-between; padding:14px 2px 12px; }",
    "  .phead { display:flex; align-items:center; justify-content:space-between; padding:6px 2px 8px; }"
)
html = html.replace(
    '<div class="phead" style="padding-top:6px">',
    '<div class="phead">'
)
html = html.replace(
    "  .hero { background:rgba(255,255,255,0.46); backdrop-filter:blur(14px);\n     border-radius:20px; margin:8px 2px 0; padding:18px 12px 14px;",
    "  .hero { background:rgba(255,255,255,0.46); backdrop-filter:blur(14px);\n     border-radius:20px; margin:4px 2px 0; padding:16px 12px 14px;"
)
html = html.replace(
    "  .section { margin-top:15px; }",
    "  .section { margin-top:12px; }"
)

# ============================================================
# 2. 搜索框可收起（仅首页）
# ============================================================
# 添加 CSS
html = html.replace(
    "</style>",
    "  /* ===== v5: 搜索框可收起 ===== */\n"
    "  .search-wrap { max-height:0; overflow:hidden; transition:max-height .35s ease, margin .35s ease; margin-bottom:0; }\n"
    "  .search-wrap.open { max-height:80px; margin-bottom:12px; }\n"
    "  .tabs { margin-bottom:10px; }\n"
    "  .haction.search-trigger { cursor:pointer; }\n"
    "</style>"
)

# 添加 toggleSearch 函数到 <script> 块
html = html.replace(
    "function switchPage(idx){",
    "function toggleSearch(){var w=document.getElementById('searchWrap');if(w)w.classList.toggle('open');}\n"
    "function switchPage(idx){"
)

# 首页 haction 加 onclick
# 在首页（第一个）haction 的 svg 外包裹 onclick
html = html.replace(
    '<!-- ===== SCREEN 1: HOME ===== -->',
    '<!-- ===== SCREEN 1: HOME ===== -->'
)
# 首页的 haction 后面紧跟的是搜索 svg，加 onclick
old_haction_home = '<div class="haction"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>'
new_haction_home = '<div class="haction search-trigger" onclick="toggleSearch()"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>'
html = html.replace(old_haction_home, new_haction_home, 1)

# 找到首页的 search-row 并包裹
# 定位首页 content 区域
s1_start = html.find('<!-- ===== SCREEN 1: HOME ===== -->')
s1_end = html.find('<!-- ===== SCREEN 2: DETAIL ===== -->')
s1 = html[s1_start:s1_end]

# 找到 search-row 块
sr_m = re.search(
    r'(      <div class="search-row">)'
    r'([\s\S]*?)'
    r'(      </div>\n)',
    s1
)
if sr_m:
    sr_open = sr_m.group(1)   # <div class="search-row">
    sr_body = sr_m.group(2)   # 中间内容
    sr_close = sr_m.group(3)  # </div>
    
    # 包裹
    new_sr = (
        '      <div class="search-wrap" id="searchWrap">\n'
        + sr_open + sr_body + sr_close +
        '      </div>\n'
    )
    s1_new = s1[:sr_m.start()] + new_sr + s1[sr_m.end():]
    html = html[:s1_start] + s1_new + html[s1_end:]
else:
    print("WARNING: search-row not found in home screen")

# ============================================================
# 输出
# ============================================================
io.open(OUT, "w", encoding="utf-8").write(html)

# ---------- 校验 ----------
opens = len(re.findall(r'<div\b', html)); closes = len(re.findall(r'</div>', html))
print("=" * 50)
print("div open/close:", opens, closes, "balanced:", opens == closes)
print("search-wrap:", html.count('id="searchWrap"'))
print("toggleSearch func:", html.count("function toggleSearch"))
print("toggleSearch calls:", html.count("toggleSearch()"))
print("haction search-trigger:", html.count('search-trigger'))
print("content:", html.count('class="content"'))
print("bottom-nav:", html.count('class="bottom-nav"'))
print("Screens:", html.count('class="screen"'), "(+active)")
print("Active screens:", html.count('class="screen active"'))
# 检查首页 content 结构
s1_start = html.find('<!-- ===== SCREEN 1: HOME ===== -->')
s1_end = html.find('<!-- ===== SCREEN 2: DETAIL ===== -->')
s1 = html[s1_start:s1_end]
ci = s1.find('<div class="content">')
print("\n--- 首页 content 顶部结构 ---")
print(s1[ci:ci+1200])
