# -*- coding: utf-8 -*-
import io, re

SRC = r"D:\Project Qoder\mc\web\mengchong-shinkai-v3.html"
OUT = r"D:\Project Qoder\mc\web\mengchong-shinkai-v4.html"

html = io.open(SRC, "r", encoding="utf-8").read()

# ---------- 1. <head> title ----------
html = html.replace("新海诚写实风 v3", "插画风 v4")

# ---------- 2. overlay / scrim / ray 调成插画适配 ----------
html = html.replace(
    "radial-gradient(ellipse 90% 60% at 50% 0%, rgba(255,238,200,0.35) 0%, rgba(255,238,200,0) 55%),\n"
    "      radial-gradient(ellipse 120% 80% at 50% 110%, rgba(120,180,220,0.30) 0%, rgba(120,180,220,0) 50%),\n"
    "      linear-gradient(180deg, rgba(180,220,245,0.10) 0%, rgba(200,230,250,0) 35%, rgba(255,250,235,0.05) 70%, rgba(230,245,255,0.15) 100%);\n"
    "    mix-blend-mode:screen; }",
    "radial-gradient(ellipse 80% 50% at 50% 0%, rgba(255,240,205,0.20) 0%, rgba(255,240,205,0) 55%),\n"
    "      radial-gradient(ellipse 110% 70% at 50% 112%, rgba(130,185,225,0.18) 0%, rgba(130,185,225,0) 52%),\n"
    "      linear-gradient(180deg, rgba(185,222,246,0.06) 0%, rgba(205,232,250,0) 38%, rgba(255,250,235,0.03) 72%, rgba(232,246,255,0.10) 100%);\n"
    "    mix-blend-mode:soft-light; opacity:0.85; }"
)

html = html.replace(
    "background:linear-gradient(180deg, rgba(245,250,255,0.35) 0%, rgba(245,250,255,0.12) 20%, rgba(245,250,255,0.0) 40%, rgba(240,248,255,0.0) 70%, rgba(225,242,255,0.25) 100%); }",
    "background:linear-gradient(180deg, rgba(250,253,255,0.46) 0%, rgba(250,253,255,0.18) 16%,\n"
    "     rgba(248,252,255,0.12) 40%, rgba(240,248,255,0.12) 64%,\n"
    "     rgba(220,240,255,0.44) 100%); }"
)

html = html.replace(
    "background:linear-gradient(180deg, rgba(255,245,210,0.28), transparent 72%); filter:blur(8px); opacity:0.5; }",
    "background:linear-gradient(180deg, rgba(255,245,210,0.16), transparent 72%); filter:blur(10px); opacity:0.28; }"
)

# ---------- 3. 配色微调（全局 hue 偏移）----------
html = html.replace("#4A90D9", "#3E8BD8")
html = html.replace("#6BAAD9", "#5FA6D8")
html = html.replace("#FF8C42", "#FF7E3A")
html = html.replace("#FF9A6C", "#FF8C5A")
html = html.replace("#FF7B3A", "#FF6F2E")
# 繁殖绿松石 -> 主蓝（plogo / FAB）
html = html.replace("linear-gradient(135deg,#70BB9B,#4DB6AC)", "linear-gradient(135deg,#3E8BD8,#2F6FB8)")
html = html.replace("linear-gradient(135deg,#70BB9B,#4DB6AC)", "linear-gradient(135deg,#3E8BD8,#2F6FB8)")  # FAB 屏4

# ---------- 4. 吉祥物：圆形照 -> 插画风圆角矩形 contain，去白边，上移到导航之上 ----------
html = html.replace(
    ".mascot { position:absolute; bottom:18px; right:14px; width:104px; height:104px; z-index:60; pointer-events:none;\n"
    "    border-radius:50%; object-fit:cover; box-shadow:0 6px 16px rgba(20,60,100,0.25), 0 0 0 3px rgba(255,255,255,0.6);\n"
    "    filter:drop-shadow(0 2px 6px rgba(0,0,0,0.15)); }",
    ".mascot { position:absolute; bottom:172px; right:14px; width:104px; height:108px; z-index:55; pointer-events:none;\n"
    "    border-radius:18px; object-fit:contain; filter:drop-shadow(0 6px 14px rgba(20,60,100,0.30)); }"
)
html = html.replace('<img class="mascot" src="assets/img/parrot5.jpg" alt="">',
                     '<img class="mascot" src="assets/img/mascot-alt.png" alt="">')

# ---------- 5. 默认头像占位（未上传真实头像）----------
# 首页 4 张 bird-card
for p in ["parrot1.jpg", "parrot2.jpg", "parrot3.jpg", "parrot4.jpg"]:
    html = html.replace(f'<div class="bavatar"><img src="assets/img/{p}" alt=""></div>',
                        '<div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>')
# 详情 hero-avatar
html = html.replace('<div class="hero-avatar"><img src="assets/img/parrot1.jpg" alt=""></div>',
                    '<div class="hero-avatar"><img src="assets/img/mascot-default.png" alt=""></div>')
# 繁殖 psm（4 处：蓝天/白云、橙子/云朵 各 2）
for p in ["parrot2.jpg", "parrot3.jpg", "parrot4.jpg", "parrot5.jpg"]:
    html = html.replace(f'<div class="psm"><img src="assets/img/{p}"></div>',
                        '<div class="psm"><img src="assets/img/mascot-default.png"></div>')
# gallery 保留 parrot 照（"已上传"示例）-> 不替换

# ---------- 6. 背景图 forest -> bg ----------
html = html.replace("assets/img/forest1.jpg", "assets/img/bg-1.png")
html = html.replace("assets/img/forest2.jpg", "assets/img/bg-2.png")
html = html.replace("assets/img/forest3.jpg", "assets/img/bg-3.png")
html = html.replace("assets/img/forest4.jpg", "assets/img/bg-4.png")

# ---------- 7. 删除外部 nav-bar ----------
html = re.sub(r'<nav class="nav-bar" id="navBar">[\s\S]*?</nav>\s*', '', html)

# ---------- 8. 切换函数：从 #navBar 改同步 .in-app-nav ----------
html = html.replace(
    "function switchPage(idx){ document.querySelectorAll('.screen').forEach((s,i)=>s.classList.toggle('active',i===idx));\n"
    "  document.querySelectorAll('#navBar button').forEach((b,i)=>b.classList.toggle('active',i===idx)); }",
    "function switchPage(idx){ document.querySelectorAll('.screen').forEach((s,i)=>s.classList.toggle('active',i===idx));\n"
    "  document.querySelectorAll('.in-app-nav').forEach(nav=>nav.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('active',i===idx))); }"
)

# ---------- 9. frow 行间距（出生日期等上下行贴死）----------
html = html.replace(".frow { display:flex; gap:10px; }",
                    ".frow { display:flex; gap:10px; margin-top:15px; margin-bottom:15px; }")
html = html.replace(".frow > * { flex:1; }",
                    ".frow > * { flex:1; min-width:0; }")

# ---------- 10. 注入 in-app-nav 样式 + content top 调整 ----------
html = html.replace(
    "  .sb-icons { display:flex; align-items:center; gap:6px; }",
    "  .sb-icons { display:flex; align-items:center; gap:6px; }\n\n"
    "  /* v4: in-app nav inside phone frame */\n"
    "  .in-app-nav { position:absolute; top:54px; left:0; right:0; z-index:90; display:flex; gap:5px; padding:8px 16px; justify-content:center; }\n"
    "  .in-app-nav button { flex:1; max-width:86px; font-family:'Noto Sans SC'; font-size:12px; font-weight:600; padding:7px 0; border:none; border-radius:14px; cursor:pointer; color:#3d6a8c; background:rgba(255,255,255,0.62); backdrop-filter:blur(12px); transition:all .25s; box-shadow:0 2px 8px rgba(20,60,100,0.06); }\n"
    "  .in-app-nav button.active { background:linear-gradient(135deg,#3E8BD8,#5FA6D8); color:#fff; box-shadow:0 2px 10px rgba(62,139,216,0.35); }"
)
html = html.replace(
    "  .content { position:absolute; top:54px; left:0; right:0; bottom:100px; overflow-y:auto; overflow-x:hidden;",
    "  .content { position:absolute; top:104px; left:0; right:0; bottom:100px; overflow-y:auto; overflow-x:hidden;"
)

# ---------- 11. 可见性增强样式（追加到 </style> 前）----------
visibility_css = """
  /* ===== v4 fixes: legibility / mascot / default avatar ===== */
  .ptitle { background:rgba(255,255,255,0.55); padding:5px 13px; border-radius:15px;
     backdrop-filter:blur(10px); box-shadow:0 2px 10px rgba(20,60,100,0.10); }
  .hero { background:rgba(255,255,255,0.46); backdrop-filter:blur(14px);
     border-radius:20px; margin:8px 2px 0; padding:18px 12px 14px;
     box-shadow:0 4px 18px rgba(20,60,100,0.10); }
  .pname, .hero-name, .hero-age, .stitle, .flabel, .pn-text, .tdate, .tcontent,
  .ivalue, .pname2, .bname, .binfo .bmeta { text-shadow:0 1px 5px rgba(255,255,255,0.75), 0 0 2px rgba(255,255,255,0.5); }
  .tab.active { box-shadow:0 2px 12px rgba(74,144,217,0.42); }
  .ropt.sel { background:linear-gradient(135deg,#3E8BD8,#3F7FC4); color:#fff; text-shadow:none; box-shadow:0 2px 10px rgba(74,144,217,0.4); }
  .dopt.sel { background:linear-gradient(135deg,#FF7E3A,#F2742A); color:#fff; text-shadow:none; box-shadow:0 2px 10px rgba(255,140,66,0.4); }
  .bird-card { background:rgba(255,255,255,0.82); }
  .pair-card { background:rgba(255,255,255,0.82); }
"""
html = html.replace("</style>", visibility_css + "</style>")

# ---------- 12. 逐屏插入 in-app-nav（作为 .screen 直接子元素，statusbar 闭合后、content 前）----------
# 以 SCREEN 注释切分，每段独立替换其第一个 <div class="content">
parts = re.split(r'(<!-- ===== SCREEN \d+: .*? -->)', html)
# parts: [pre, comment1, body1, comment2, body2, ...]
acts = [0, 1, 2, 3]
nav_block = (
    '<div class="in-app-nav">\n'
    '    <button class="{a0}" onclick="switchPage(0)">首页</button>\n'
    '    <button class="{a1}" onclick="switchPage(1)">档案</button>\n'
    '    <button class="{a2}" onclick="switchPage(2)">新增</button>\n'
    '    <button class="{a3}" onclick="switchPage(3)">繁殖</button>\n'
    '  </div>\n'
)
out_parts = [parts[0]]
ci = 1
for i in range(len(parts) - 1):
    if i % 2 == 0:  # comment
        out_parts.append(parts[ci]); ci += 1
    else:           # body
        body = parts[ci]; ci += 1
        screen_idx = i // 2
        a = ["", "", "", ""]; a[acts[screen_idx]] = "active"
        nav = nav_block.format(a0=a[0], a1=a[1], a2=a[2], a3=a[3])
        # 在第一个 <div class="content"> 前插入
        body = body.replace('<div class="content">', nav + '<div class="content">', 1)
        out_parts.append(body)
html = "".join(out_parts)

io.open(OUT, "w", encoding="utf-8").write(html)

# ---------- 校验 ----------
opens = len(re.findall(r'<div\b', html)); closes = len(re.findall(r'</div>', html))
print("div open/close:", opens, closes, "balanced:", opens == closes)
print("in-app-nav:", html.count('class="in-app-nav"'))
print("switchPage refs:", html.count("switchPage") - html.count("function switchPage"))
print("content:", html.count('class="content"'))
print("bg png refs:", len(re.findall(r'bg-\d\.png', html)))
print("mascot-default uses:", html.count("mascot-default.png"))
print("nav-bar present:", "nav-bar" in html)
