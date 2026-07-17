#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
build_full.py — 萌宠档案全量交互原型
从 v6 提取 CSS，构建单台手机多屏切换的完整交互稿

页面清单（单台手机，底部导航4Tab + FAB + 弹层）：
Tab 0: 首页（鸟只列表 + 三态筛选 + 搜索）
Tab 1: 繁殖列表（配对历史）
Tab 2: 知识库列表
Tab 3: 设置页

子页面（从各Tab进入）：
- 档案详情（从首页点击鸟卡）
- 新增/编辑档案（从首页FAB或详情编辑按钮）
- 繁殖事件详情（从繁殖列表点击）
- 新建繁殖事件（从繁殖列表FAB）
- 知识详情（从知识库列表点击）
- 新建知识（从知识库FAB）

弹层：
- 全屏图片查看器
- 删除确认弹层
"""
import io, re, textwrap

SRC = r"D:\Project Qoder\mc\web\mengchong-shinkai-v6.html"
OUT = r"D:\Project Qoder\mc\web\mengchong-shinkai-full.html"

v6 = io.open(SRC, "r", encoding="utf-8").read()

# === 提取 CSS（从 <style> 到 </style>） ===
css_m = re.search(r'<style>(.*?)</style>', v6, re.DOTALL)
base_css = css_m.group(1) if css_m else ""

# === 额外 CSS（新增页面样式 + 弹层 + 单台切换） ===
extra_css = """
  /* 单台手机 + 多屏切换 */
  .phone { width:393px; height:852px; border-radius:60px; overflow:hidden; position:relative; flex-shrink:0;
    box-shadow:0 0 0 12px #0a0a0a,0 0 0 14px #2a2a2a,0 30px 70px rgba(30,96,145,0.28),0 10px 30px rgba(0,0,0,0.12); background:#fff; margin:0 auto; }
  .screen { width:100%; height:100%; position:relative; overflow:hidden; display:none; }
  .screen.active { display:block; animation:fade .35s ease; }
  @keyframes fade { from{opacity:0} to{opacity:1} }

  /* ===== 弹层系统 ===== */
  .modal-overlay { position:absolute; inset:0; background:rgba(0,0,0,0.55); backdrop-filter:blur(12px); z-index:200; display:none; justify-content:center; align-items:center; }
  .modal-overlay.open { display:flex; }
  .modal-box { background:rgba(255,255,255,0.92); backdrop-filter:blur(20px); border-radius:24px; width:85%; max-width:340px; padding:24px 20px 20px; box-shadow:0 20px 60px rgba(0,0,0,0.25); text-align:center; animation:modalIn .3s ease; }
  @keyframes modalIn { from{opacity:0;transform:scale(0.92) translateY(12px)} to{opacity:1;transform:scale(1) translateY(0)} }
  .modal-box .m-icon { width:44px; height:44px; border-radius:50%; margin:0 auto 12px; display:flex; align-items:center; justify-content:center; font-size:20px; }
  .modal-box .m-title { font-size:17px; font-weight:700; color:#103a5e; margin-bottom:6px; }
  .modal-box .m-desc { font-size:13px; color:#3d6a8c; line-height:1.5; margin-bottom:18px; }
  .modal-box .m-actions { display:flex; gap:10px; }
  .modal-box .m-actions button { flex:1; padding:12px; border-radius:14px; font-size:14px; font-weight:600; border:none; cursor:pointer; font-family:inherit; }
  .modal-box .m-cancel { background:rgba(200,225,245,0.4); color:#3d6a8c; }
  .modal-box .m-confirm { background:linear-gradient(135deg,#FF7043,#E64A19); color:#fff; box-shadow:0 3px 12px rgba(255,112,67,0.3); }

  /* ===== 全屏图片查看器 ===== */
  .viewer-overlay { position:absolute; inset:0; background:rgba(0,0,0,0.88); z-index:210; display:none; flex-direction:column; }
  .viewer-overlay.open { display:flex; }
  .viewer-top { display:flex; align-items:center; justify-content:space-between; padding:12px 16px; z-index:1; }
  .viewer-close { width:36px; height:36px; border-radius:50%; background:rgba(255,255,255,0.15); display:flex; align-items:center; justify-content:center; cursor:pointer; color:#fff; font-size:20px; }
  .viewer-counter { font-size:14px; color:rgba(255,255,255,0.7); }
  .viewer-body { flex:1; display:flex; align-items:center; justify-content:center; padding:0 10px; }
  .viewer-body img { max-width:100%; max-height:100%; object-fit:contain; border-radius:8px; }
  .viewer-nav { display:flex; justify-content:center; gap:12px; padding:16px; }
  .viewer-nav button { width:40px; height:40px; border-radius:50%; background:rgba(255,255,255,0.12); border:none; color:#fff; font-size:18px; cursor:pointer; display:flex; align-items:center; justify-content:center; }

  /* ===== 表单页保存栏 ===== */
  .save-bar { position:absolute; bottom:88px; left:0; right:0; padding:10px 16px; background:linear-gradient(180deg,transparent,rgba(207,226,240,0.95) 25%); z-index:50; }
  .save-btn { width:100%; padding:15px; border-radius:17px; border:none; background:linear-gradient(135deg,#3E8BD8,#5FA6D8); color:#fff; font-size:16px; font-weight:700; cursor:pointer; box-shadow:0 4px 16px rgba(74,144,217,0.34); font-family:inherit; }

  /* ===== 繁殖列表页 ===== */
  .breed-list-item { padding:14px 16px; margin-bottom:10px; cursor:pointer; }
  .breed-list-item .bli-head { display:flex; align-items:center; gap:8px; }
  .bli-avatars { display:flex; align-items:center; }
  .bli-avatars .ba { width:36px; height:36px; border-radius:50%; overflow:hidden; border:2px solid #fff; display:flex; align-items:center; justify-content:center; color:#fff; font-size:14px; font-weight:700; font-family:'Noto Serif SC'; }
  .bli-avatars .ba + .ba { margin-left:-8px; }
  .bli-avatars .ba img { width:100%; height:100%; object-fit:cover; }
  .bli-info { flex:1; min-width:0; }
  .bli-names { font-size:14px; font-weight:600; color:#103a5e; }
  .bli-stats { display:flex; gap:6px; margin-top:3px; }
  .bli-stat { font-size:10.5px; color:#3d6a8c; }
  .bli-badge { font-size:10px; padding:1px 7px; border-radius:6px; font-weight:500; }
  .bli-badge.active { background:rgba(76,175,80,0.12); color:#4CAF50; }
  .bli-badge.done { background:rgba(158,158,158,0.12); color:#757575; }

  /* ===== 新建繁殖事件页 ===== */
  .pair-select { display:flex; align-items:center; gap:10px; padding:12px 14px; background:rgba(255,255,255,0.68); border-radius:15px; border:1.5px solid rgba(255,255,255,0.75); cursor:pointer; margin-bottom:12px; }
  .pair-select .ps-avatars { display:flex; }
  .pair-select .ps-avatars .ba { width:32px; height:32px; border-radius:50%; overflow:hidden; border:2px solid #fff; }
  .pair-select .ps-avatars .ba + .ba { margin-left:-6px; }
  .pair-select .ps-avatars .ba img { width:100%; height:100%; object-fit:cover; }
  .pair-select .ps-text { flex:1; font-size:13.5px; color:#103a5e; }
  .pair-select .ps-arrow { color:#5f87ab; font-size:16px; }

  /* ===== 知识库列表页（全量） ===== */
  .knowledge-page .k-section-title { font-size:13px; font-weight:600; color:#3d6a8c; margin:14px 0 8px; }

  /* ===== 新增知识页 ===== */
  .k-form-cat { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px; }
  .k-form-cat .kc-opt { padding:6px 13px; border-radius:10px; font-size:12px; font-weight:500; border:1.5px solid rgba(255,255,255,0.75); background:rgba(255,255,255,0.6); cursor:pointer; color:#2c5680; transition:all .2s; }
  .k-form-cat .kc-opt.sel { border-color:#3E8BD8; background:linear-gradient(135deg,rgba(74,144,217,0.14),rgba(91,168,208,0.1)); color:#3E8BD8; }
  .k-textarea { width:100%; min-height:100px; padding:12px 15px; border-radius:15px; border:1.5px solid rgba(255,255,255,0.75); background:rgba(255,255,255,0.68); backdrop-filter:blur(14px); font-size:14px; color:#103a5e; outline:none; font-family:inherit; resize:vertical; }
  .k-textarea:focus { border-color:#3E8BD8; }

  /* ===== 删除弹层 - 鹦鹉 ===== */
  .m-icon.warn { background:rgba(255,112,67,0.12); color:#FF7043; }
"""

# 合并 CSS，去掉 v6 中的 body 多台平铺样式（单台用）
base_css = base_css.replace(
    "body { font-family:'Noto Sans SC',-apple-system,sans-serif; background:#cfe2f0; min-height:100vh;\n    display:flex; justify-content:center; align-items:flex-start; padding:30px 20px; gap:28px; flex-wrap:wrap; }",
    "body { font-family:'Noto Sans SC',-apple-system,sans-serif; background:#cfe2f0; min-height:100vh;\n    display:flex; justify-content:center; align-items:center; padding:30px; margin:0; }"
)

# 移除 v6 中的 phone 多台 margin（只保留一个 phone 居中）
base_css = re.sub(
    r'\.phone \{[^}]*width:393px; height:852px; border-radius:60px; overflow:hidden; position:relative; flex-shrink:0;[^}]*\}',
    '', base_css
)

# 移除 v6 中的 .screen 全显示样式（改为默认隐藏+active显示）
base_css = re.sub(
    r'\.screen \{ width:100%; height:100%; position:relative; overflow:hidden; \}\n  \.screen \{ animation:fade \.45s ease; \}',
    '', base_css
)

# 移除 v6 中的 save-bar/save-btn（已移到 extra_css）
base_css = re.sub(
    r'  \.save-bar \{.*?\}\n  \.save-btn \{.*?\}\n',
    '', base_css, flags=re.DOTALL
)

# 合并最终 CSS
final_css = base_css + extra_css

# ============================================================
# HTML 片段
# ============================================================

STATUSBAR = '''    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>'''

def bg(bg_num):
    return ('    <div class="bg-photo" style="background-image:url(\'assets/img/bg-%d.png\')\"></div>\n'
            '    <div class="bg-overlay"></div>\n'
            '    <div class="ray" style="left:14%%; transform:rotate(-12deg)"></div>\n'
            '    <div class="ray" style="left:60%%; transform:rotate(8deg); opacity:.35"></div>\n'
            '    <div class="bg-scrim"></div>') % bg_num

def screen_wrap(content, bg_num=1, bottom_idx=0, mascot=False, fab=False):
    """包裹一个屏幕内容，带背景、statusbar、底部导航"""
    items_html = ''
    nav_labels = ['首页', '繁殖', '知识库', '设置']
    nav_icons = [
        '<path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        '<path d="M12 2.69l5.66 5.66a8 8 0 11-11.31 0z"/>',
        '<path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>',
        '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z"/>'
    ]
    for i, (label, icon) in enumerate(zip(nav_labels, nav_icons)):
        stroke = "'#fff'" if i == bottom_idx else "'currentColor'"
        items_html += '      <div class="nitem%s" onclick="switchScreen(%d)"><svg viewBox="0 0 24 24" fill="none" stroke=%s stroke-width="2">%s</svg><span>%s</span></div>\n' % (
            ' active' if i == bottom_idx else '', i, stroke, icon, label
        )
    bottom_html = '    <div class="bottom-nav"><div class="nav-pill">\n%s    </div></div>' % items_html

    mascot_html = '    <img class="mascot" src="assets/img/mascot-alt.png" alt="">\n' if mascot else ''
    fab_html = '    <button class="fab"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg></button>\n' if fab else ''

    return (
        '    <div class="screen" id="s%d">\n' % bottom_idx
        + bg(bg_num) + '\n'
        + STATUSBAR + '\n'
        + content + '\n'
        + mascot_html
        + fab_html
        + bottom_html
        + '    </div>'
    )

# ============================================================
# 页面内容
# ============================================================

def page_home():
    return screen_wrap('''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 7a4 4 0 01-8 0"/><path d="M4 21v-2a4 4 0 014-4h8a4 4 0 014 4v2"/><circle cx="9" cy="11" r="1.5" fill="#fff" stroke="none"/><circle cx="15" cy="11" r="1.5" fill="#fff" stroke="none"/><path d="M12 14v3"/></svg></div><span class="pname">萌宠档案</span></div>
        <div class="haction search-trigger" onclick="toggleSearch('searchWrapHome')"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>
      </div>

      <div class="tabs">
        <button class="tab active" data-st="keeping" onclick="filterStatus('keeping',this)">在养 (4)</button>
        <button class="tab" data-st="transferred" onclick="filterStatus('transferred',this)">已转 (2)</button>
        <button class="tab" data-st="deceased" onclick="filterStatus('deceased',this)">安息 (1)</button>
      </div>

      <div class="search-wrap open" id="searchWrapHome">
      <div class="search-row">
        <div class="sbox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg><input placeholder="搜索昵称或脚环号..."></div>
        <div class="fbtn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg></div>
      </div>
      </div>

      <div class="ccard bird-card" data-status="keeping" onclick="openDetail(0)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">小太阳 ☀</div>
          <div class="bmeta"><span class="tag t-breed">原始灰</span><span class="tag t-male">♂ 公</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">›</span>
      </div>
      <div class="ccard bird-card" data-status="keeping" onclick="openDetail(1)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">❄ 雪球</div>
          <div class="bmeta"><span class="tag t-breed">珍珠</span><span class="tag t-female">♀ 母</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">›</span>
      </div>
      <div class="ccard bird-card" data-status="keeping" onclick="openDetail(2)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">🐤 橙子</div>
          <div class="bmeta"><span class="tag t-breed">黄化</span><span class="tag t-male">♂ 公</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">›</span>
      </div>
      <div class="ccard bird-card" data-status="keeping" onclick="openDetail(3)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">☁ 云朵</div>
          <div class="bmeta"><span class="tag t-breed">古铜</span><span class="tag t-female">♀ 母</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">›</span>
      </div>

      <div class="ccard bird-card" data-status="transferred" onclick="openDetail(4)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">🌟 闪闪</div>
          <div class="bmeta"><span class="tag t-breed">原始灰</span><span class="tag t-male">♂ 公</span><span class="tag t-status t-transferred">已转</span></div></div>
        <span class="barrow">›</span>
      </div>
      <div class="ccard bird-card" data-status="transferred" onclick="openDetail(5)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">🌈 彩虹</div>
          <div class="bmeta"><span class="tag t-breed">珍珠</span><span class="tag t-female">♀ 母</span><span class="tag t-status t-transferred">已转</span></div></div>
        <span class="barrow">›</span>
      </div>
      <div class="ccard bird-card" data-status="deceased" onclick="openDetail(6)">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">🕊 老白</div>
          <div class="bmeta"><span class="tag t-breed">古铜</span><span class="tag t-male">♂ 公</span><span class="tag t-status t-deceased">安息</span></div></div>
        <span class="barrow">›</span>
      </div>

      <div class="spacer"></div>
    </div>
''', bg_num=1, bottom_idx=0, mascot=True, fab=True)

def page_breeding():
    return screen_wrap('''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo" style="background:linear-gradient(135deg,#70BB9B,#4DB6AC)"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.69l5.66 5.66a8 8 0 11-11.31 0z"/></svg></div><span class="pname">繁殖追踪</span></div>
        <div style="width:38px"></div>
      </div>

      <div class="ccard breed-list-item" onclick="openBreedingDetail()">
        <div class="bli-head">
          <div class="bli-avatars">
            <div class="ba" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)"><img src="assets/img/mascot-default.png"></div>
            <div class="ba" style="background:linear-gradient(135deg,#F48FB1,#EC407A)"><img src="assets/img/mascot-default.png"></div>
          </div>
          <div class="bli-info">
            <div class="bli-names">蓝天 ♥ 白云</div>
            <div class="bli-stats">
              <span class="bli-stat">已配对 2 次</span>
              <span class="bli-badge active">进行中</span>
            </div>
          </div>
          <span class="barrow">›</span>
        </div>
      </div>

      <div class="ccard breed-list-item" onclick="openBreedingDetail()">
        <div class="bli-head">
          <div class="bli-avatars">
            <div class="ba" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)"><img src="assets/img/mascot-default.png"></div>
            <div class="ba" style="background:linear-gradient(135deg,#F48FB1,#EC407A)"><img src="assets/img/mascot-default.png"></div>
          </div>
          <div class="bli-info">
            <div class="bli-names">小红 ♥ 小花</div>
            <div class="bli-stats">
              <span class="bli-stat">已配对 1 次</span>
              <span class="bli-badge done">已完成</span>
            </div>
          </div>
          <span class="barrow">›</span>
        </div>
      </div>

      <div class="ccard breed-list-item" onclick="openBreedingDetail()">
        <div class="bli-head">
          <div class="bli-avatars">
            <div class="ba" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)"><img src="assets/img/mascot-default.png"></div>
            <div class="ba" style="background:linear-gradient(135deg,#F48FB1,#EC407A)"><img src="assets/img/mascot-default.png"></div>
          </div>
          <div class="bli-info">
            <div class="bli-names">大蓝 ♥ 雪儿</div>
            <div class="bli-stats">
              <span class="bli-stat">已配对 3 次</span>
              <span class="bli-badge done">已完成</span>
            </div>
          </div>
          <span class="barrow">›</span>
        </div>
      </div>

      <div class="spacer"></div>
    </div>
''', bg_num=5, bottom_idx=1, fab=True)

def page_knowledge():
    return screen_wrap('''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo" style="background:linear-gradient(135deg,#5BA8D0,#3E8BD8)"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/></svg></div><span class="pname">知识库</span></div>
        <div class="haction search-trigger" onclick="toggleSearch('searchWrapKb')"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>
      </div>

      <div class="search-wrap" id="searchWrapKb">
      <div class="search-row" style="margin-bottom:10px">
        <div class="sbox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg><input placeholder="搜索知识库..."></div>
      </div>
      </div>

      <div class="tabs" style="margin-bottom:10px">
        <button class="tab active" onclick="filterKbTab('all',this)">全部</button>
        <button class="tab" onclick="filterKbTab('genetics',this)">配对遗传</button>
        <button class="tab" onclick="filterKbTab('health',this)">常见病学</button>
        <button class="tab" onclick="filterKbTab('care',this)">饲养技巧</button>
      </div>

      <div class="ccard k-card" onclick="openKbDetail()">
        <span class="k-cat">配对遗传</span>
        <div class="k-title">玄凤鹦鹉常见基因组合与表现型</div>
        <div class="k-summary">原始灰、珍珠、古铜、黄化的基因组合规律，以及不同组合的后代表现型概率...</div>
        <div class="k-meta">收藏于 2026-06-15 · 2张图片</div>
      </div>
      <div class="ccard k-card" onclick="openKbDetail()">
        <span class="k-cat">常见病学</span>
        <div class="k-title">鹦鹉常见疾病症状与家庭护理</div>
        <div class="k-summary">呼吸道感染、羽虱、维生素缺乏症的早期识别和基础护理方法...</div>
        <div class="k-meta">收藏于 2026-05-20 · 3张图片</div>
      </div>
      <div class="ccard k-card" onclick="openKbDetail()">
        <span class="k-cat">饲养技巧</span>
        <div class="k-title">繁殖箱布置与垫料选择指南</div>
        <div class="k-summary">不同季节的垫料选择、消毒频率、繁殖箱大小和摆放位置的建议...</div>
        <div class="k-meta">收藏于 2026-04-08 · 1张图片</div>
      </div>

      <div class="spacer"></div>
    </div>
''', bg_num=6, bottom_idx=2, fab=True)

def page_settings():
    return screen_wrap('''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo" style="background:linear-gradient(135deg,#78909C,#546E7A)"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z"/></svg></div><span class="pname">设置</span></div>
        <div style="width:38px"></div>
      </div>

      <div class="section"><div class="stitle">标签管理</div></div>
      <div class="sect-card">
        <div class="tag-group">
          <div class="tg-title">品种标签</div>
          <div class="tag-list">
            <div class="tag-item">原始灰<div class="ti-del">✕</div></div>
            <div class="tag-item">珍珠<div class="ti-del">✕</div></div>
            <div class="tag-item">古铜<div class="ti-del">✕</div></div>
            <div class="tag-item">黄化<div class="ti-del">✕</div></div>
            <div class="tag-add">+ 新增</div>
          </div>
        </div>
        <div class="tag-group" style="border-top:1px solid rgba(200,225,245,0.5);padding-top:12px">
          <div class="tg-title">繁殖阶段标签</div>
          <div class="tag-list">
            <div class="tag-item">下蛋<div class="ti-del">✕</div></div>
            <div class="tag-item">孵化<div class="ti-del">✕</div></div>
            <div class="tag-item">破壳<div class="ti-del">✕</div></div>
            <div class="tag-item">更换垫料<div class="ti-del">✕</div></div>
            <div class="tag-item">探头<div class="ti-del">✕</div></div>
            <div class="tag-item">出窝<div class="ti-del">✕</div></div>
            <div class="tag-item">独立进食<div class="ti-del">✕</div></div>
            <div class="tag-add">+ 新增</div>
          </div>
        </div>
        <div class="tag-group" style="border-top:1px solid rgba(200,225,245,0.5);padding-top:12px">
          <div class="tg-title">知识库分类</div>
          <div class="tag-list">
            <div class="tag-item">配对遗传<div class="ti-del">✕</div></div>
            <div class="tag-item">常见病学<div class="ti-del">✕</div></div>
            <div class="tag-item">饲养技巧<div class="ti-del">✕</div></div>
            <div class="tag-add">+ 新增</div>
          </div>
        </div>
      </div>

      <div class="section"><div class="stitle">数据管理</div></div>
      <div class="sect-card">
        <div class="export-btn">
          <div class="eb-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg></div>
          <div><div class="eb-label">导出全部数据</div><div class="eb-desc">JSON格式，含所有档案、繁殖事件、知识库</div></div>
        </div>
      </div>

      <div class="section"><div class="stitle">关于</div></div>
      <div class="about-area">
        <div class="alogo"><img src="assets/img/mascot-alt-logo.png" alt=""></div>
        <div class="aname">萌宠档案</div>
      </div>

      <div class="spacer"></div>
    </div>
''', bg_num=7, bottom_idx=3)

# ============================================================
# 子页面（全屏覆盖，不占底部导航）
# ============================================================

def page_detail(bird_idx=0):
    names = ['小太阳 ☀', '❄ 雪球', '🐤 橙子', '☁ 云朵', '🌟 闪闪', '🌈 彩虹', '🕊 老白']
    breeds = ['原始灰', '珍珠', '黄化', '古铜', '原始灰', '珍珠', '古铜']
    sexes = ['♂ 公', '♀ 母', '♂ 公', '♀ 母', '♂ 公', '♀ 母', '♂ 公']
    statuses = ['t-keeping', 't-keeping', 't-keeping', 't-keeping', 't-transferred', 't-transferred', 't-deceased']
    status_labels = ['在养', '在养', '在养', '在养', '已转', '已转', '安息']
    ages = ['🕒 1岁3个月 · 2025年3月出生', '🕒 8个月 · 2025年11月出生', '🕒 5个月 · 2026年2月出生', '🕒 1岁1个月 · 2025年6月出生', '🕒 已转 · 原主人: 同事', '🕒 已转 · 原主人: 鸟友', '🕒 安息 · 2026年4月']
    rings = ['CG-2025-012', 'CG-2025-045', 'CG-2026-008', 'CG-2025-023', 'CG-2025-015', 'CG-2025-038', 'CG-2024-011']
    sources = ['自繁', '购入', '自繁', '鸟友赠', '购入', '自繁', '购入']
    genes = ['绿/ splits 澳闪', '珍珠', '黄化', '古铜', '原始灰', '珍珠', '古铜']
    notes = ['性格活泼亲人', '胆小但黏人', '爱吃水果', '安静乖巧', '已转给同事小明', '转给鸟友阿强', '2026年4月意外']

    name = names[bird_idx % len(names)]
    breed = breeds[bird_idx % len(breeds)]
    sex = sexes[bird_idx % len(sexes)]
    status = statuses[bird_idx % len(statuses)]
    status_label = status_labels[bird_idx % len(status_labels)]
    age = ages[bird_idx % len(ages)]
    ring = rings[bird_idx % len(rings)]
    source = sources[bird_idx % len(sources)]
    gene = genes[bird_idx % len(genes)]
    note = notes[bird_idx % len(notes)]

    return '''
    <div class="screen subpage" id="sDetail">
    <div class="bg-photo" style="background-image:url('assets/img/bg-2.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead" style="padding:4px 2px 6px">
        <div class="ptitle" style="cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="20" height="20" style="margin-right:4px"><path d="M15 18l-6-6 6-6"/></svg><span class="pname" style="font-size:16px">返回</span></div>
        <div class="edit-btn" onclick="openFormEdit()"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>
      </div>
      <div class="hero">
        <div class="hero-avatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="hero-name">''' + name + '''</div>
        <div class="hero-tags"><span class="tag t-breed">''' + breed + '''</span><span class="tag t-male">''' + sex + '''</span><span class="tag t-status ''' + status + '''">''' + status_label + '''</span></div>
        <div class="hero-age">''' + age + '''</div>
      </div>

      <div class="section"><div class="stitle">基本信息</div><div class="grid2">
        <div class="iitem"><div class="ilabel">脚环号</div><div class="ivalue">''' + ring + '''</div></div>
        <div class="iitem"><div class="ilabel">来源</div><div class="ivalue">''' + source + '''</div></div>
        <div class="iitem"><div class="ilabel">基因型</div><div class="ivalue">''' + gene + '''</div></div>
        <div class="iitem"><div class="ilabel">备注</div><div class="ivalue">''' + note + '''</div></div>
      </div></div>

      <div class="section"><div class="stitle">亲鸟信息</div><div class="parent-row">
        <div class="parent-card"><div class="pavatar" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)">♂</div><div class="pname2">蓝天</div><div class="pnote">活泼亲人</div></div>
        <div class="parent-card"><div class="pavatar" style="background:linear-gradient(135deg,#F48FB1,#EC407A)">♀</div><div class="pname2">白云</div><div class="pnote empty">未填写</div></div>
      </div></div>

      <div class="section"><div class="stitle">照片画廊</div><div class="gallery">
        <div class="gthumb" onclick="openViewer(0)"><img src="assets/img/parrot2.jpg"></div>
        <div class="gthumb" onclick="openViewer(1)"><img src="assets/img/parrot3.jpg"></div>
        <div class="gthumb" onclick="openViewer(2)"><img src="assets/img/parrot4.jpg"></div>
        <div class="gthumb" onclick="openViewer(3)"><img src="assets/img/parrot5.jpg"></div>
        <div class="gthumb" onclick="openViewer(4)"><img src="assets/img/parrot1.jpg"></div>
        <div class="gthumb" onclick="openViewer(5)"><img src="assets/img/parrot3.jpg"></div>
      </div></div>

      <div class="section"><div class="stitle">繁殖阶段</div><div class="timeline">
        <div class="ti"><div class="tdot" style="background:#4CAF50"></div><div class="tdate">2026-03-15</div><div class="ttag" style="background:#70BB9B">独立进食</div><div class="tcontent">开始自己吃小米和蔬果了，成长顺利！</div></div>
        <div class="ti"><div class="tdot" style="background:#81C784"></div><div class="tdate">2026-02-28</div><div class="ttag" style="background:#66BB6A">出窝</div><div class="tcontent">第一次走出繁殖箱，探索大世界~</div></div>
        <div class="ti"><div class="tdot" style="background:#FFB74D"></div><div class="tdate">2026-02-20</div><div class="ttag" style="background:#FF7E3A">探头</div><div class="tcontent">在洞口探头探脑，好奇的小家伙</div></div>
        <div class="ti"><div class="tdot" style="background:#EF5350"></div><div class="tdate">2026-01-28</div><div class="ttag" style="background:#EF5350">破壳</div><div class="tcontent">第1只破壳！健康活泼的男宝宝</div></div>
        <div class="ti"><div class="tdot" style="background:#AB47BC"></div><div class="tdate">2026-01-05</div><div class="ttag" style="background:#AB47BC">孵化</div><div class="tcontent">进入孵化期，鸟妈妈开始坐窝</div></div>
        <div class="ti"><div class="tdot" style="background:#42A5F5"></div><div class="tdate">2025-12-28</div><div class="ttag" style="background:#42A5F5">下蛋</div><div class="tcontent">产下5枚蛋，期待新生命的到来</div></div>
      </div></div>
      <div class="spacer"></div>
    </div>
    </div>'''

def page_form(edit_mode=False):
    title = '编辑档案' if edit_mode else '新增档案'
    return '''
    <div class="screen subpage" id="sForm">
    <div class="bg-photo" style="background-image:url('assets/img/bg-3.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead">
        <div class="ptitle"><div style="width:28px;display:flex;align-items:center;justify-content:center;cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="22" height="22"><path d="M15 18l-6-6 6-6"/></svg></div>
        <span class="pname">''' + title + '''</span></div>
        <div style="width:28px"></div>
      </div>

      <div class="fgroup"><div class="flabel">头像照片</div>
        <div class="upzone"><div class="upreview"><svg class="icz" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg></div><p>点击上传头像</p><span style="font-size:11.5px;color:#5f87ab">支持正方形剪裁（圆形显示）</span></div>
      </div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 昵称</div><input class="finput" placeholder="给小鸟取个名字吧" value="小太阳 ☀"></div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 性别</div><div class="radio-grp"><div class="ropt sel">♂ 公</div><div class="ropt">♀ 母</div><div class="ropt">未知</div></div></div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 品种</div><input class="finput" placeholder="选择或输入品种标签" style="cursor:pointer" value="原始灰"></div>
      <div class="frow">
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">基因型</div><input class="finput" placeholder="选填" value="绿/ splits 澳闪"></div>
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">脚环号</div><input class="finput" placeholder="选填" value="CG-2025-012"></div>
      </div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 出生日期</div><div class="dopt-grp"><div class="dopt sel">年月日</div><div class="dopt">仅年月</div><div class="dopt">仅年份</div><div class="dopt">未知</div></div></div>
      <div class="frow">
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">来源</div><input class="finput" placeholder="自繁/购入/赠与" value="自繁"></div>
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">状态</div><div class="radio-grp"><div class="ropt sel" style="padding:8px 14px;font-size:13px">在养</div><div class="ropt" style="padding:8px 14px;font-size:13px">已转</div><div class="ropt" style="padding:8px 14px;font-size:13px">安息</div></div></div>
      </div>
      <div class="fgroup"><div class="flabel">备注</div><input class="finput" placeholder="选填，最多50字" value="性格活泼亲人"></div>
      <div class="fgroup"><div class="flabel">鸟爸</div><input class="finput" placeholder="选择已有公鸟或填写描述" style="cursor:pointer" value="蓝天"></div>
      <div class="fgroup"><div class="flabel">鸟妈</div><input class="finput" placeholder="选择已有母鸟或填写描述" style="cursor:pointer" value="白云"></div>
      <div style="height:96px"></div>
    </div>

    <div class="save-bar"><button class="save-btn" onclick="closeSubpage()">保存档案</button></div>
    </div>'''

def page_breeding_detail():
    return '''
    <div class="screen subpage" id="sBreedDetail">
    <div class="bg-photo" style="background-image:url('assets/img/bg-5.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead" style="padding:4px 2px 6px">
        <div class="ptitle" style="cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="20" height="20" style="margin-right:4px"><path d="M15 18l-6-6 6-6"/></svg><span class="pname" style="font-size:16px">返回</span></div>
        <div class="haction"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>
      </div>

      <div class="evt-hero">
        <div class="eh-pair">
          <div class="psm" style="width:40px;height:40px"><img src="assets/img/mascot-default.png"></div>
          <svg class="pheart" width="18" height="18" viewBox="0 0 24 24" fill="#FF7E3A"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>
          <div class="psm" style="width:40px;height:40px"><img src="assets/img/mascot-default.png"></div>
          <div><div class="pn-text" style="font-size:14px">蓝天 ♥ 白云</div><span class="eh-badge eh-active">进行中</span></div>
        </div>
        <div class="eh-date">开始日期：2026-01-05 · 已记录 6 个阶段</div>
      </div>

      <div class="section"><div class="stitle">阶段时间线</div>
      <div class="timeline">
        <div class="ti"><div class="tdot" style="background:#4CAF50"></div><div class="tdate">2026-03-15</div><div class="ttag" style="background:#70BB9B">独立进食</div><div class="tcontent">开始自己吃小米和蔬果了，成长顺利！</div></div>
        <div class="ti"><div class="tdot" style="background:#81C784"></div><div class="tdate">2026-02-28</div><div class="ttag" style="background:#66BB6A">出窝</div><div class="tcontent">第一次走出繁殖箱，探索大世界~</div></div>
        <div class="ti"><div class="tdot" style="background:#FFB74D"></div><div class="tdate">2026-02-20</div><div class="ttag" style="background:#FF7E3A">探头</div><div class="tcontent">在洞口探头探脑，好奇的小家伙</div></div>
        <div class="ti"><div class="tdot" style="background:#EF5350"></div><div class="tdate">2026-01-28</div><div class="ttag" style="background:#EF5350">破壳</div><div class="tcontent">第1只破壳！健康活泼的男宝宝 <span style="display:inline-flex;align-items:center;gap:3px;padding:1px 6px;border-radius:5px;background:rgba(255,255,255,0.4);font-size:11px;margin-left:4px">建档 ›</span></div></div>
        <div class="ti"><div class="tdot" style="background:#AB47BC"></div><div class="tdate">2026-01-05</div><div class="ttag" style="background:#AB47BC">孵化</div><div class="tcontent">进入孵化期，鸟妈妈开始坐窝</div></div>
        <div class="ti"><div class="tdot" style="background:#42A5F5"></div><div class="tdate">2025-12-28</div><div class="ttag" style="background:#42A5F5">下蛋</div><div class="tcontent">产下5枚蛋，期待新生命的到来</div></div>
      </div>
      </div>

      <div class="add-stage-btn"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 5v14M5 12h14"/></svg>添加阶段记录</div>

      <div class="spacer"></div>
    </div>
    </div>'''

def page_new_breeding():
    return '''
    <div class="screen subpage" id="sNewBreed">
    <div class="bg-photo" style="background-image:url('assets/img/bg-5.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead">
        <div class="ptitle"><div style="width:28px;display:flex;align-items:center;justify-content:center;cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="22" height="22"><path d="M15 18l-6-6 6-6"/></svg></div>
        <span class="pname">新建繁殖事件</span></div>
        <div style="width:28px"></div>
      </div>

      <div class="fgroup"><div class="flabel"><span class="req">*</span> 选择配对</div>
      <div class="pair-select">
        <div class="ps-avatars">
          <div class="ba" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)"><img src="assets/img/mascot-default.png"></div>
          <div class="ba" style="background:linear-gradient(135deg,#F48FB1,#EC407A)"><img src="assets/img/mascot-default.png"></div>
        </div>
        <span class="ps-text">蓝天 ♥ 白云</span>
        <span class="ps-arrow">›</span>
      </div>
      </div>

      <div class="fgroup"><div class="flabel"><span class="req">*</span> 开始日期</div><input class="finput" placeholder="选择日期" value="2026-06-01" style="cursor:pointer"></div>
      <div class="fgroup"><div class="flabel">备注</div><input class="finput" placeholder="选填，记录本次繁殖的特别信息"></div>

      <div style="height:96px"></div>
    </div>

    <div class="save-bar"><button class="save-btn" onclick="closeSubpage()">创建繁殖事件</button></div>
    </div>'''

def page_kb_detail():
    return '''
    <div class="screen subpage" id="sKbDetail">
    <div class="bg-photo" style="background-image:url('assets/img/bg-6.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead" style="padding:4px 2px 6px">
        <div class="ptitle" style="cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="20" height="20" style="margin-right:4px"><path d="M15 18l-6-6 6-6"/></svg><span class="pname" style="font-size:16px">返回</span></div>
        <div class="haction"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>
      </div>

      <div class="ccard k-detail-card">
        <span class="k-cat" style="margin-bottom:6px">配对遗传</span>
        <div style="font-size:16px;font-weight:600;color:#103a5e;margin-bottom:6px">玄凤鹦鹉常见基因组合与表现型</div>
        <div class="k-body">
          <p><strong>原始灰（Normal Grey）</strong>：野生型，灰色体羽，黄色头部，橙色脸颊斑。显性基因。</p>
          <p><strong>珍珠（Pearl）</strong>：体羽带珍珠状斑点，母鸟终身保留，公鸟换羽后可能消失。性连锁隐性。</p>
          <p><strong>古铜（Cinnamon）</strong>：体羽呈暖棕色调，替代灰色。性连锁隐性。</p>
          <p><strong>黄化（Lutino）</strong>：全身黄色，红眼。性连锁隐性。</p>
        </div>
        <div class="k-imgs">
          <div class="ki" onclick="openViewer(0)"><img src="assets/img/parrot1.jpg"></div>
          <div class="ki" onclick="openViewer(0)"><img src="assets/img/parrot2.jpg"></div>
          <div class="ki" onclick="openViewer(0)"><img src="assets/img/parrot3.jpg"></div>
        </div>
        <div class="k-src">来源：birdkeeper.com.au</div>
      </div>

      <div class="spacer"></div>
    </div>
    </div>'''

def page_new_knowledge():
    return '''
    <div class="screen subpage" id="sNewKb">
    <div class="bg-photo" style="background-image:url('assets/img/bg-6.png')"></div>
    <div class="bg-overlay"></div>
    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>
    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>
    <div class="bg-scrim"></div>    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>
<div class="content">
      <div class="phead">
        <div class="ptitle"><div style="width:28px;display:flex;align-items:center;justify-content:center;cursor:pointer" onclick="closeSubpage()"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="22" height="22"><path d="M15 18l-6-6 6-6"/></svg></div>
        <span class="pname">新增知识</span></div>
        <div style="width:28px"></div>
      </div>

      <div class="fgroup"><div class="flabel"><span class="req">*</span> 分类</div>
      <div class="k-form-cat">
        <div class="kc-opt sel">配对遗传</div>
        <div class="kc-opt">常见病学</div>
        <div class="kc-opt">饲养技巧</div>
      </div>
      </div>

      <div class="fgroup"><div class="flabel"><span class="req">*</span> 标题</div><input class="finput" placeholder="输入知识标题，≤30字"></div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 正文</div><textarea class="k-textarea" placeholder="输入知识内容..."></textarea></div>
      <div class="fgroup"><div class="flabel">来源链接</div><input class="finput" placeholder="选填，粘贴原文章URL"></div>

      <div style="height:96px"></div>
    </div>

    <div class="save-bar"><button class="save-btn" onclick="closeSubpage()">保存知识</button></div>
    </div>'''

# ============================================================
# 弹层
# ============================================================

def modal_delete():
    return '''    <div class="modal-overlay" id="modalDelete">
      <div class="modal-box">
        <div class="m-icon warn"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg></div>
        <div class="m-title">确认删除</div>
        <div class="m-desc">删除后无法恢复，且该档案关联的繁殖事件将标记为"已删除的鸟"。</div>
        <div class="m-actions">
          <button class="m-cancel" onclick="closeModal('modalDelete')">取消</button>
          <button class="m-confirm" onclick="closeModal('modalDelete')">确认删除</button>
        </div>
      </div>
    </div>'''

def viewer_overlay():
    return '''    <div class="viewer-overlay" id="viewerOverlay">
      <div class="viewer-top">
        <div class="viewer-close" onclick="closeViewer()">✕</div>
        <div class="viewer-counter" id="viewerCounter">1 / 6</div>
        <div style="width:36px"></div>
      </div>
      <div class="viewer-body">
        <img id="viewerImg" src="assets/img/parrot2.jpg" alt="">
      </div>
      <div class="viewer-nav">
        <button onclick="viewerPrev()">‹</button>
        <button onclick="viewerNext()">›</button>
      </div>
    </div>'''

# ============================================================
# JS
# ============================================================
JS = '''
<script>
// 图片查看器
var viewerImages = ['assets/img/parrot2.jpg','assets/img/parrot3.jpg','assets/img/parrot4.jpg','assets/img/parrot5.jpg','assets/img/parrot1.jpg','assets/img/parrot3.jpg'];
var viewerIndex = 0;

function openViewer(idx) {
  viewerIndex = idx;
  updateViewer();
  document.getElementById('viewerOverlay').classList.add('open');
}
function closeViewer() {
  document.getElementById('viewerOverlay').classList.remove('open');
}
function viewerPrev() {
  viewerIndex = (viewerIndex - 1 + viewerImages.length) % viewerImages.length;
  updateViewer();
}
function viewerNext() {
  viewerIndex = (viewerIndex + 1) % viewerImages.length;
  updateViewer();
}
function updateViewer() {
  document.getElementById('viewerImg').src = viewerImages[viewerIndex];
  document.getElementById('viewerCounter').textContent = (viewerIndex + 1) + ' / ' + viewerImages.length;
}

// 弹层
function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// 搜索 toggle
function toggleSearch(id) {
  var w = document.getElementById(id);
  if(w) w.classList.toggle('open');
}

// 首页状态筛选
function filterStatus(st, btn) {
  document.querySelectorAll('#s0 .tabs .tab').forEach(function(t){t.classList.remove('active');});
  btn.classList.add('active');
  document.querySelectorAll('#s0 .bird-card').forEach(function(c){
    c.style.display = (st==='all' || c.dataset.status===st) ? '' : 'none';
  });
}

// 知识库 Tab 筛选
function filterKbTab(cat, btn) {
  document.querySelectorAll('#s2 .tabs .tab').forEach(function(t){t.classList.remove('active');});
  btn.classList.add('active');
}

// 屏幕切换
function switchScreen(idx) {
  document.querySelectorAll('.screen').forEach(function(s){
    if(!s.classList.contains('subpage')) {
      s.classList.remove('active');
    }
  });
  var target = document.getElementById('s' + idx);
  if(target) target.classList.add('active');
}

// 子页面
function openDetail(idx) {
  // 先关闭所有主屏，显示详情子页面
  document.querySelectorAll('.screen').forEach(function(s){s.classList.remove('active');});
  document.getElementById('sDetail').classList.add('active');
}
function openFormEdit() {
  document.querySelectorAll('.screen').forEach(function(s){s.classList.remove('active');});
  document.getElementById('sForm').classList.add('active');
}
function openBreedingDetail() {
  document.querySelectorAll('.screen').forEach(function(s){s.classList.remove('active');});
  document.getElementById('sBreedDetail').classList.add('active');
}
function openKbDetail() {
  document.querySelectorAll('.screen').forEach(function(s){s.classList.remove('active');});
  document.getElementById('sKbDetail').classList.add('active');
}
function closeSubpage() {
  // 回到当前 Tab 的主页
  document.querySelectorAll('.screen').forEach(function(s){s.classList.remove('active');});
  document.getElementById('s0').classList.add('active');
}
</script>'''

# ============================================================
# 组装
# ============================================================
html = (
    '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
    '<title>\u840c\u5ba0\u6863\u6848 \u2014 \u5168\u91cf\u4ea4\u4e92\u539f\u578b</title>\n'
    '<style>\n' + final_css + '\n</style>\n</head>\n<body>\n\n'
    '<div class="phone">\n'
    + page_home() + '\n'
    + page_breeding() + '\n'
    + page_knowledge() + '\n'
    + page_settings() + '\n'
    + page_detail() + '\n'
    + page_form() + '\n'
    + page_breeding_detail() + '\n'
    + page_new_breeding() + '\n'
    + page_kb_detail() + '\n'
    + page_new_knowledge() + '\n'
    + modal_delete() + '\n'
    + viewer_overlay() + '\n'
    + '</div>\n'
    + JS
    + '\n<script>\n// 默认显示首页\ndocument.getElementById("s0").classList.add("active");\n</script>\n'
    + '\n</body>\n</html>'
)

io.open(OUT, "w", encoding="utf-8").write(html)

# 校验
opens = len(re.findall(r'<div\b', html)); closes = len(re.findall(r'</div>', html))
print("=" * 50)
print("Full prototype built!")
print("div open/close:", opens, closes, "balanced:", opens == closes)
print("screens:", html.count('class="screen"'))
print("subpages:", html.count('class="screen subpage"'))
print("size:", len(html), "bytes")
print("OK:", OUT)
