# -*- coding: utf-8 -*-
"""
build_v6.py — 从 v5 构建 6 屏完整交互原型
6 屏：首页 / 档案详情 / 新增档案 / 繁殖事件详情 / 知识库列表 / 设置页
"""
import io, re

SRC = r"D:\Project Qoder\mc\web\mengchong-shinkai-v5.html"
OUT = r"D:\Project Qoder\mc\web\mengchong-shinkai-v6.html"

v5 = io.open(SRC, "r", encoding="utf-8").read()

# 提取 CSS
css_m = re.search(r'<style>(.*?)</style>', v5, re.DOTALL)
css = css_m.group(1) if css_m else ""

# 修复：v6 每台 phone 独立，去掉 screen 全局隐藏
css = css.replace(
    ".screen { display:none; width:100%; height:100%; position:relative; overflow:hidden; }",
    ".screen { width:100%; height:100%; position:relative; overflow:hidden; }"
)
css = css.replace(
    ".screen.active { display:block; animation:fade .45s ease; }",
    ".screen { animation:fade .45s ease; }"
)

# 追加 v6 新屏样式
css += """
  /* ===== v6 新增样式 ===== */
  .k-card { padding:13px 15px; margin-bottom:11px; cursor:pointer; }
  .k-card .k-cat { display:inline-flex; align-items:center; justify-content:center; padding:2px 9px; border-radius:9px; font-size:10.5px; font-weight:500; color:#fff; min-height:18px; background:linear-gradient(135deg,#5BA8D0,#3E8BD8); }
  .k-card .k-title { font-size:15px; font-weight:600; color:#103a5e; margin-top:5px; line-height:1.4; }
  .k-card .k-summary { font-size:12px; color:#3d6a8c; margin-top:4px; line-height:1.45; }
  .k-card .k-meta { font-size:10.5px; color:#5f87ab; margin-top:5px; }
  .k-detail-card { padding:16px; margin-bottom:12px; }
  .k-detail-card .k-body { font-size:13.5px; color:#0c3157; line-height:1.7; margin-top:10px; }
  .k-detail-card .k-body p { margin-bottom:8px; }
  .k-detail-card .k-src { font-size:11px; color:#5f87ab; margin-top:10px; }
  .sect-card { background:rgba(255,255,255,0.82); border-radius:20px; border:1px solid rgba(255,255,255,0.75);
    box-shadow:0 6px 26px rgba(20,60,100,0.14); overflow:hidden; margin-bottom:12px; }
  .sect-item { display:flex; align-items:center; justify-content:space-between; padding:14px 16px;
    border-bottom:1px solid rgba(200,225,245,0.5); cursor:pointer; }
  .sect-item:last-child { border-bottom:none; }
  .tag-group { padding:16px; }
  .tag-group .tg-title { font-size:12.5px; font-weight:600; color:#103a5e; margin-bottom:8px; }
  .tag-list { display:flex; flex-wrap:wrap; gap:7px; }
  .tag-item { display:inline-flex; align-items:center; gap:6px; padding:5px 11px; border-radius:11px;
    font-size:12px; font-weight:500; color:#2c5680; background:rgba(255,255,255,0.7);
    border:1px solid rgba(255,255,255,0.75); }
  .tag-item .ti-del { width:16px; height:16px; border-radius:50%; background:rgba(200,225,245,0.5);
    display:flex; align-items:center; justify-content:center; cursor:pointer; color:#5f87ab; font-size:10px; line-height:1; }
  .tag-add { display:inline-flex; align-items:center; gap:4px; padding:5px 12px; border-radius:11px;
    font-size:12px; font-weight:500; color:#3E8BD8; background:rgba(62,139,216,0.08);
    border:1px dashed rgba(62,139,216,0.4); cursor:pointer; }
  .export-btn { display:flex; align-items:center; gap:10px; padding:14px 16px; cursor:pointer; }
  .export-btn .eb-icon { width:40px; height:40px; border-radius:12px; background:rgba(62,139,216,0.1);
    display:flex; align-items:center; justify-content:center; }
  .export-btn .eb-icon svg { width:20px; height:20px; color:#3E8BD8; }
  .export-btn .eb-label { font-size:14px; font-weight:500; color:#103a5e; }
  .export-btn .eb-desc { font-size:11px; color:#5f87ab; margin-top:1px; }
  .about-area { text-align:center; padding:20px; }
  .about-area .alogo { width:48px; height:48px; border-radius:14px; background:linear-gradient(135deg,#FF8C5A,#FF7E3A);
    display:flex; align-items:center; justify-content:center; margin:0 auto 10px;
    box-shadow:0 4px 14px rgba(255,140,66,0.3); }
  .about-area .alogo svg { width:28px; height:28px; color:#fff; }
  .about-area .aname { font-family:'Noto Serif SC'; font-size:18px; font-weight:700; color:#103a5e; }
  .about-area .aver { font-size:11px; color:#5f87ab; margin-top:4px; }
  .evt-hero { padding:14px 16px; margin-bottom:10px; background:rgba(255,255,255,0.82); border-radius:20px;
    border:1px solid rgba(255,255,255,0.75); box-shadow:0 6px 26px rgba(20,60,100,0.14); }
  .evt-hero .eh-pair { display:flex; align-items:center; gap:10px; }
  .evt-hero .eh-badge { display:inline-flex; align-items:center; gap:4px; padding:3px 10px; border-radius:8px;
    font-size:11px; font-weight:500; }
  .evt-hero .eh-active { background:rgba(76,175,80,0.12); color:#4CAF50; }
  .evt-hero .eh-date { font-size:12px; color:#3d6a8c; margin-top:8px; }
  .add-stage-btn { display:flex; align-items:center; justify-content:center; gap:6px; padding:12px;
    border-radius:15px; border:1.5px dashed rgba(62,139,216,0.4); background:rgba(62,139,216,0.04);
    cursor:pointer; margin-top:10px; font-size:13px; font-weight:500; color:#3E8BD8; }
  .k-imgs { display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-top:10px; }
  .k-imgs .ki { aspect-ratio:1; border-radius:10px; overflow:hidden; background:linear-gradient(135deg,#cfe8f5,#a8d4ea); }
  .k-imgs .ki img { width:100%; height:100%; object-fit:cover; }
"""

# ---- 通用 HTML 片段 ----
STATUSBAR = '''    <div class="island"></div>
    <div class="statusbar"><span>9:41</span><div class="sb-icons">
      <div style="display:flex;align-items:flex-end;gap:2px;height:11px"><div style="width:3px;height:4px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:6px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:9px;background:currentColor;border-radius:1px"></div><div style="width:3px;height:11px;background:currentColor;border-radius:1px"></div></div>
      <svg width="16" height="12" viewBox="0 0 16 12" fill="none" style="color:#103a5e"><path d="M8 11.5a1 1 0 100-2 1 1 0 000 2z" fill="currentColor"/><path d="M3 7.5a7 7 0 0110 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/><path d="M1 4.5a11 11 0 0114 0" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.7"/></svg>
      <div style="width:26px;height:12px;border:1.5px solid currentColor;border-radius:3px;padding:1px;position:relative;opacity:0.85"><div style="width:75%;height:100%;background:currentColor;border-radius:1px"></div><div style="position:absolute;top:3px;right:-3px;width:2px;height:6px;background:currentColor;border-radius:0 1px 1px 0"></div></div>
    </div></div>'''

def bg(bg_num, rays=True):
    r = ''
    if rays:
        r = '    <div class="ray" style="left:14%; transform:rotate(-12deg)"></div>\n    <div class="ray" style="left:60%; transform:rotate(8deg); opacity:.35"></div>\n'
    return ('    <div class="bg-photo" style="background-image:url(\'assets/img/bg-%d.png\')\"></div>\n'
            '    <div class="bg-overlay"></div>\n%s    <div class="bg-scrim"></div>') % (bg_num, r)

def bottom_nav(active_idx):
    """返回底部导航 HTML，active_idx 是高亮的 Tab 索引"""
    tabs = [
        ('首页', '<path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/>', 0),
        ('繁殖', '<path d="M12 2.69l5.66 5.66a8 8 0 11-11.31 0z"/>', 3),
        ('知识库', '<path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>', 4),
        ('设置', '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z"/>', 5),
    ]
    items = ''
    for i, (label, path, phone_idx) in enumerate(tabs):
        cls = ' active' if i == active_idx else ''
        stroke = "'#fff'" if i == active_idx else "'currentColor'"
        items += (
            '      <div class="nitem%s" onclick="navigateTab(%d,%d)">'
            '<svg viewBox="0 0 24 24" fill="none" stroke=%s stroke-width="2">%s</svg>'
            '<span>%s</span></div>\n'
        ) % (cls, i, phone_idx, stroke, path, label)
    return '    <div class="bottom-nav"><div class="nav-pill">\n%s    </div></div>' % items


# ============ 各屏 ============

def screen_home():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s0">\n'
        + bg(1)
        + STATUSBAR
        + '''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 7a4 4 0 01-8 0"/><path d="M4 21v-2a4 4 0 014-4h8a4 4 0 014 4v2"/><circle cx="9" cy="11" r="1.5" fill="#fff" stroke="none"/><circle cx="15" cy="11" r="1.5" fill="#fff" stroke="none"/><path d="M12 14v3"/></svg></div><span class="pname">萌宠档案</span></div>
        <div class="haction search-trigger" onclick="toggleSearch()"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>
      </div>

      <div class="tabs">
        <button class="tab active" data-st="keeping" onclick="filterStatus('keeping',this)">在养 (4)</button>
        <button class="tab" data-st="transferred" onclick="filterStatus('transferred',this)">已转 (2)</button>
        <button class="tab" data-st="deceased" onclick="filterStatus('deceased',this)">安息 (1)</button>
      </div>

      <div class="search-wrap" id="searchWrap">
      <div class="search-row">
        <div class="sbox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg><input placeholder="搜索昵称或脚环号..."></div>
        <div class="fbtn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg></div>
      </div>
      </div>

      <div class="ccard bird-card" data-status="keeping">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">小太阳 \\u2600</div>
          <div class="bmeta"><span class="tag t-breed">原始灰</span><span class="tag t-male">\\u2642 \\u516c</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>
      <div class="ccard bird-card" data-status="keeping">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\u2744 \\u96ea\\u7403</div>
          <div class="bmeta"><span class="tag t-breed">珍珠</span><span class="tag t-female">\\u2640 \\u6bcd</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>
      <div class="ccard bird-card" data-status="keeping">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\ud83d\\udc24 \\u6a59\\u5b50</div>
          <div class="bmeta"><span class="tag t-breed">黄化</span><span class="tag t-male">\\u2642 \\u516c</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>
      <div class="ccard bird-card" data-status="keeping">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\u2601 \\u4e91\\u6735</div>
          <div class="bmeta"><span class="tag t-breed">古铜</span><span class="tag t-female">\\u2640 \\u6bcd</span><span class="tag t-status t-keeping">在养</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>

      <div class="ccard bird-card" data-status="transferred">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\ud83c\\udf1f \\u95ea\\u95ea</div>
          <div class="bmeta"><span class="tag t-breed">原始灰</span><span class="tag t-male">\\u2642 \\u516c</span><span class="tag t-status t-transferred">已转</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>
      <div class="ccard bird-card" data-status="transferred">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\ud83c\\udf08 \\u5f69\\u8679</div>
          <div class="bmeta"><span class="tag t-breed">珍珠</span><span class="tag t-female">\\u2640 \\u6bcd</span><span class="tag t-status t-transferred">已转</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>
      <div class="ccard bird-card" data-status="deceased">
        <div class="bavatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="binfo"><div class="bname">\\ud83d\\udd4a \\u8001\\u767d</div>
          <div class="bmeta"><span class="tag t-breed">古铜</span><span class="tag t-male">\\u2642 \\u516c</span><span class="tag t-status t-deceased">安息</span></div></div>
        <span class="barrow">\\u203a</span>
      </div>

      <div class="spacer"></div>
    </div>

    <img class="mascot" src="assets/img/mascot-alt.png" alt="">
    <button class="fab"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg></button>
'''
        + bottom_nav(0)
        + '    </div>\n  </div>'
    )

def screen_detail():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s1">\n'
        + bg(2)
        + STATUSBAR
        + '''
<div class="content">
      <div class="hero">
        <div class="edit-btn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>
        <div class="hero-avatar"><img src="assets/img/mascot-default.png" alt=""></div>
        <div class="hero-name">小太阳 \\u2600</div>
        <div class="hero-tags"><span class="tag t-breed">原始灰</span><span class="tag t-male">\\u2642 \\u516c</span><span class="tag t-status t-keeping">在养</span></div>
        <div class="hero-age">\\ud83d\\udd52 1岁3个月 \\u00b7 2025年3月出生</div>
      </div>

      <div class="section"><div class="stitle">基本信息</div><div class="grid2">
        <div class="iitem"><div class="ilabel">脚环号</div><div class="ivalue">CG-2025-012</div></div>
        <div class="iitem"><div class="ilabel">来源</div><div class="ivalue">自繁</div></div>
        <div class="iitem"><div class="ilabel">基因型</div><div class="ivalue">绿/ splits 澳闪</div></div>
        <div class="iitem"><div class="ilabel">备注</div><div class="ivalue">性格活泼亲人</div></div>
      </div></div>

      <div class="section"><div class="stitle">亲鸟信息</div><div class="parent-row">
        <div class="parent-card"><div class="pavatar" style="background:linear-gradient(135deg,#64B5F6,#42A5F5)">\\u2642</div><div class="pname2">蓝天</div><div class="pnote">活泼亲人，亲人度很高，爱哼唧</div></div>
        <div class="parent-card"><div class="pavatar" style="background:linear-gradient(135deg,#F48FB1,#EC407A)">\\u2640</div><div class="pname2">白云</div><div class="pnote empty">未填写</div></div>
      </div></div>

      <div class="section"><div class="stitle">照片画廊</div><div class="gallery">
        <div class="gthumb"><img src="assets/img/parrot2.jpg"></div>
        <div class="gthumb"><img src="assets/img/parrot3.jpg"></div>
        <div class="gthumb"><img src="assets/img/parrot4.jpg"></div>
        <div class="gthumb"><img src="assets/img/parrot5.jpg"></div>
        <div class="gthumb"><img src="assets/img/parrot1.jpg"></div>
        <div class="gthumb"><img src="assets/img/parrot3.jpg"></div>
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
'''
        + bottom_nav(0)
        + '    </div>\n  </div>'
    )

def screen_form():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s2">\n'
        + bg(3)
        + STATUSBAR
        + '''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div style="width:28px;display:flex;align-items:center;justify-content:center;cursor:pointer"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="22" height="22"><path d="M15 18l-6-6 6-6"/></svg></div></div>
        <span class="pname">新增档案</span>
        <div style="width:28px"></div>
      </div>

      <div class="fgroup"><div class="flabel">头像照片</div>
        <div class="upzone"><div class="upreview"><svg class="icz" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg></div><p>点击上传头像</p><span style="font-size:11.5px;color:#5f87ab">支持正方形剪裁（圆形显示）</span></div>
      </div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 昵称</div><input class="finput" placeholder="给小鸟取个名字吧"></div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 性别</div><div class="radio-grp"><div class="ropt sel">\\u2642 \\u516c</div><div class="ropt">\\u2640 \\u6bcd</div><div class="ropt">未知</div></div></div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 品种</div><input class="finput" placeholder="选择或输入品种标签" style="cursor:pointer"></div>
      <div class="frow">
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">基因型</div><input class="finput" placeholder="选填"></div>
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">脚环号</div><input class="finput" placeholder="选填"></div>
      </div>
      <div class="fgroup"><div class="flabel"><span class="req">*</span> 出生日期</div><div class="dopt-grp"><div class="dopt sel">年月日</div><div class="dopt">仅年月</div><div class="dopt">仅年份</div><div class="dopt">未知</div></div></div>
      <div class="frow">
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">来源</div><input class="finput" placeholder="自繁/购入/赠与"></div>
        <div class="fgroup" style="margin-bottom:0"><div class="flabel">状态</div><div class="radio-grp"><div class="ropt sel" style="padding:8px 14px;font-size:13px">在养</div><div class="ropt" style="padding:8px 14px;font-size:13px">已转</div><div class="ropt" style="padding:8px 14px;font-size:13px">安息</div></div></div>
      </div>
      <div class="fgroup"><div class="flabel">备注</div><input class="finput" placeholder="选填，最多50字"></div>
      <div class="fgroup"><div class="flabel">鸟爸</div><input class="finput" placeholder="选择已有公鸟或填写描述" style="cursor:pointer"></div>
      <div class="fgroup"><div class="flabel">鸟妈</div><input class="finput" placeholder="选择已有母鸟或填写描述" style="cursor:pointer"></div>
      <div style="height:96px"></div>
    </div>

    <div class="save-bar"><button class="save-btn">保存档案</button></div>
'''
        + bottom_nav(0)
        + '    </div>\n  </div>'
    )

def screen_breeding_detail():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s3">\n'
        + bg(5)
        + STATUSBAR
        + '''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div style="width:28px;display:flex;align-items:center;justify-content:center;cursor:pointer"><svg viewBox="0 0 24 24" fill="none" stroke="#103a5e" stroke-width="2.5" width="22" height="22"><path d="M15 18l-6-6 6-6"/></svg></div><span class="pname">繁殖事件</span></div>
        <div class="haction"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>
      </div>

      <div class="evt-hero">
        <div class="eh-pair">
          <div class="psm" style="width:40px;height:40px"><img src="assets/img/mascot-default.png"></div>
          <svg class="pheart" width="18" height="18" viewBox="0 0 24 24" fill="#FF7E3A"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>
          <div class="psm" style="width:40px;height:40px"><img src="assets/img/mascot-default.png"></div>
          <div><div class="pn-text" style="font-size:14px">蓝天 \\u2665 白云</div><span class="eh-badge eh-active">进行中</span></div>
        </div>
        <div class="eh-date">开始日期：2026-01-05 \\u00b7 已记录 6 个阶段</div>
      </div>

      <div class="section"><div class="stitle">阶段时间线</div>
      <div class="timeline">
        <div class="ti"><div class="tdot" style="background:#4CAF50"></div><div class="tdate">2026-03-15</div><div class="ttag" style="background:#70BB9B">独立进食</div><div class="tcontent">开始自己吃小米和蔬果了，成长顺利！</div></div>
        <div class="ti"><div class="tdot" style="background:#81C784"></div><div class="tdate">2026-02-28</div><div class="ttag" style="background:#66BB6A">出窝</div><div class="tcontent">第一次走出繁殖箱，探索大世界~</div></div>
        <div class="ti"><div class="tdot" style="background:#FFB74D"></div><div class="tdate">2026-02-20</div><div class="ttag" style="background:#FF7E3A">探头</div><div class="tcontent">在洞口探头探脑，好奇的小家伙</div></div>
        <div class="ti"><div class="tdot" style="background:#EF5350"></div><div class="tdate">2026-01-28</div><div class="ttag" style="background:#EF5350">破壳</div><div class="tcontent">第1只破壳！健康活泼的男宝宝 <span style="display:inline-flex;align-items:center;gap:3px;padding:1px 6px;border-radius:5px;background:rgba(255,255,255,0.4);font-size:11px;margin-left:4px">建档 \\u203a</span></div></div>
        <div class="ti"><div class="tdot" style="background:#AB47BC"></div><div class="tdate">2026-01-05</div><div class="ttag" style="background:#AB47BC">孵化</div><div class="tcontent">进入孵化期，鸟妈妈开始坐窝</div></div>
        <div class="ti"><div class="tdot" style="background:#42A5F5"></div><div class="tdate">2025-12-28</div><div class="ttag" style="background:#42A5F5">下蛋</div><div class="tcontent">产下5枚蛋，期待新生命的到来</div></div>
      </div>
      </div>

      <div class="add-stage-btn"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 5v14M5 12h14"/></svg>添加阶段记录</div>

      <div class="spacer"></div>
    </div>
'''
        + bottom_nav(1)
        + '    </div>\n  </div>'
    )

def screen_knowledge():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s4">\n'
        + bg(6)
        + STATUSBAR
        + '''
<div class="content">
      <div class="phead">
        <div class="ptitle"><div class="plogo" style="background:linear-gradient(135deg,#5BA8D0,#3E8BD8)"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/></svg></div><span class="pname">知识库</span></div>
        <div class="haction"><svg viewBox="0 0 24 24" fill="none" stroke="#2c5680" stroke-width="2" width="18" height="18"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg></div>
      </div>

      <div class="search-row" style="margin-bottom:10px">
        <div class="sbox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M16 16l4 4" stroke-linecap="round"/></svg><input placeholder="搜索知识库..."></div>
      </div>

      <div class="tabs" style="margin-bottom:10px">
        <button class="tab active">全部</button>
        <button class="tab">配对遗传</button>
        <button class="tab">常见病学</button>
        <button class="tab">饲养技巧</button>
      </div>

      <div class="ccard k-card">
        <span class="k-cat">配对遗传</span>
        <div class="k-title">玄凤鹦鹉常见基因组合与表现型</div>
        <div class="k-summary">原始灰、珍珠、古铜、黄化的基因组合规律，以及不同组合的后代表现型概率...</div>
        <div class="k-meta">收藏于 2026-06-15 \\u00b7 2张图片</div>
      </div>
      <div class="ccard k-card">
        <span class="k-cat">常见病学</span>
        <div class="k-title">鹦鹉常见疾病症状与家庭护理</div>
        <div class="k-summary">呼吸道感染、羽虱、维生素缺乏症的早期识别和基础护理方法...</div>
        <div class="k-meta">收藏于 2026-05-20 \\u00b7 3张图片</div>
      </div>
      <div class="ccard k-card">
        <span class="k-cat">饲养技巧</span>
        <div class="k-title">繁殖箱布置与垫料选择指南</div>
        <div class="k-summary">不同季节的垫料选择、消毒频率、繁殖箱大小和摆放位置的建议...</div>
        <div class="k-meta">收藏于 2026-04-08 \\u00b7 1张图片</div>
      </div>

      <div class="section"><div class="stitle">精选内容</div></div>
      <div class="ccard k-detail-card">
        <div class="k-cat" style="margin-bottom:6px">配对遗传</div>
        <div style="font-size:16px;font-weight:600;color:#103a5e;margin-bottom:6px">玄凤鹦鹉常见基因组合与表现型</div>
        <div class="k-body">
          <p><strong>原始灰（Normal Grey）</strong>：野生型，灰色体羽，黄色头部，橙色脸颊斑。显性基因。</p>
          <p><strong>珍珠（Pearl）</strong>：体羽带珍珠状斑点，母鸟终身保留，公鸟换羽后可能消失。性连锁隐性。</p>
          <p><strong>古铜（Cinnamon）</strong>：体羽呈暖棕色调，替代灰色。性连锁隐性。</p>
          <p><strong>黄化（Lutino）</strong>：全身黄色，红眼。性连锁隐性。</p>
        </div>
        <div class="k-imgs">
          <div class="ki"><img src="assets/img/parrot1.jpg"></div>
          <div class="ki"><img src="assets/img/parrot2.jpg"></div>
          <div class="ki"><img src="assets/img/parrot3.jpg"></div>
        </div>
        <div class="k-src">来源：birdkeeper.com.au</div>
      </div>

      <div class="spacer"></div>
    </div>

    <button class="fab" style="background:linear-gradient(135deg,#5BA8D0,#3E8BD8)"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg></button>
'''
        + bottom_nav(2)
        + '    </div>\n  </div>'
    )

def screen_settings():
    return (
        '  <div class="phone">\n'
        '    <div class="screen" id="s5">\n'
        + bg(7)
        + STATUSBAR
        + '''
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
            <div class="tag-item">原始灰<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">珍珠<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">古铜<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">黄化<div class="ti-del">\\u2715</div></div>
            <div class="tag-add">+ 新增</div>
          </div>
        </div>
        <div class="tag-group" style="border-top:1px solid rgba(200,225,245,0.5);padding-top:12px">
          <div class="tg-title">繁殖阶段标签</div>
          <div class="tag-list">
            <div class="tag-item">下蛋<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">孵化<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">破壳<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">更换垫料<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">探头<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">出窝<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">独立进食<div class="ti-del">\\u2715</div></div>
            <div class="tag-add">+ 新增</div>
          </div>
        </div>
        <div class="tag-group" style="border-top:1px solid rgba(200,225,245,0.5);padding-top:12px">
          <div class="tg-title">知识库分类</div>
          <div class="tag-list">
            <div class="tag-item">配对遗传<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">常见病学<div class="ti-del">\\u2715</div></div>
            <div class="tag-item">饲养技巧<div class="ti-del">\\u2715</div></div>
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
        <div class="alogo"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 7a4 4 0 01-8 0"/><path d="M4 21v-2a4 4 0 014-4h8a4 4 0 014 4v2"/><circle cx="9" cy="11" r="1.5" fill="#fff" stroke="none"/><circle cx="15" cy="11" r="1.5" fill="#fff" stroke="none"/><path d="M12 14v3"/></svg></div>
        <div class="aname">萌宠档案</div>
        <div class="aver">v1.0 \\u00b7 每只鹦鹉的成长故事本</div>
      </div>

      <div class="spacer"></div>
    </div>
'''
        + bottom_nav(3)
        + '    </div>\n  </div>'
    )


# ============ JS ============
JS_CODE = '''
<script>
function toggleSearch(){var w=document.getElementById('searchWrap');if(w)w.classList.toggle('open');}
function filterStatus(st, btn){
  document.querySelectorAll('.tabs .tab').forEach(function(t){t.classList.remove('active');});
  btn.classList.add('active');
  document.querySelectorAll('#s0 .bird-card').forEach(function(c){
    c.style.display = (st==='all' || c.dataset.status===st) ? '' : 'none';
  });
}
function navigateTab(tabIdx, phoneIdx){
  var phones = document.querySelectorAll('.phone');
  if(phones[phoneIdx]) phones[phoneIdx].scrollIntoView({behavior:'smooth',block:'start'});
  document.querySelectorAll('.bottom-nav').forEach(function(nav){
    nav.querySelectorAll('.nitem').forEach(function(item,i){
      var isAct = i===tabIdx;
      item.classList.toggle('active',isAct);
      var svg = item.querySelector('svg');
      if(svg) svg.setAttribute('stroke', isAct ? '#fff' : 'currentColor');
    });
  });
}
</script>
'''

# ============ 组装 ============
html = (
    '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
    '<title>\u840c\u5ba0\u6863\u6848 \u2014 6\u5c4f\u4ea4\u4e92\u539f\u578b v6</title>\n'
    '<style>\n' + css + '\n</style>\n</head>\n<body>\n\n'
    + screen_home() + '\n'
    + screen_detail() + '\n'
    + screen_form() + '\n'
    + screen_breeding_detail() + '\n'
    + screen_knowledge() + '\n'
    + screen_settings() + '\n'
    + JS_CODE
    + '\n</body>\n</html>'
)

io.open(OUT, "w", encoding="utf-8").write(html)

# 校验
opens = len(re.findall(r'<div\b', html)); closes = len(re.findall(r'</div>', html))
print("=" * 50)
print("div open/close:", opens, closes, "balanced:", opens == closes)
print("screens:", html.count('class="screen"'))
print("phones:", html.count('class="phone"'))
print("bottom-nav:", html.count('class="bottom-nav"'))
print("navigateTab:", html.count('navigateTab'))
print("bg png refs:", len(re.findall(r'bg-\d\.png', html)))
print()
print("OK: v6 written to", OUT)
