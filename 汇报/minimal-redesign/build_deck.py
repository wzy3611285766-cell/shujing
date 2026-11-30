# -*- coding: utf-8 -*-
"""数境 · 极简改版提案 PPT 构建脚本"""
import pathlib
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报/minimal-redesign')
OUT = BASE / '数境-极简改版提案.pptx'

BG = RGBColor(0x0B, 0x0C, 0x0F)
PANEL = RGBColor(0x14, 0x16, 0x1B)
LINE = RGBColor(0x26, 0x29, 0x31)
TXT = RGBColor(0xEC, 0xEF, 0xF4)
MUTED = RGBColor(0x8B, 0x93, 0x9F)
DIM = RGBColor(0x78, 0x80, 0x8D)
GOLD = RGBColor(0xD9, 0xA5, 0x66)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = 'Microsoft YaHei'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

W = 13.333
MARGIN = 0.9
CONTENT_W = W - MARGIN * 2


def new_slide():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    return s


def style_run(run, size=14, color=TXT, bold=False, spc=None, italic=False, font=FONT):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.name = font
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set('typeface', font)
    if spc is not None:
        rPr.set('spc', str(int(spc * 100)))


def add_text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    tf.vertical_anchor = anchor
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get('align', PP_ALIGN.LEFT)
        if p.get('line'):
            para.line_spacing = p['line']
        if p.get('sb'):
            para.space_before = Pt(p['sb'])
        if p.get('sa'):
            para.space_after = Pt(p['sa'])
        for txt, st in p['runs']:
            r = para.add_run()
            r.text = txt
            style_run(r, **st)
    return tb


def P(runs, **kw):
    d = {'runs': runs}
    d.update(kw)
    return d


def R(text, size=14, color=TXT, bold=False, spc=None, italic=False):
    return (text, {'size': size, 'color': color, 'bold': bold, 'spc': spc, 'italic': italic})


def header(s, idx, section, title, sub=None, title_size=31):
    add_text(s, MARGIN, 0.52, 6, 0.3, [P([R(section, 10, GOLD, spc=2.4)])])
    add_text(s, MARGIN, 0.86, CONTENT_W, 0.62, [P([R(title, title_size, TXT, bold=True, spc=0.6)], line=1.15)])
    if sub:
        add_text(s, MARGIN, 1.40, 11.4, 0.32, [P([R(sub, 12.5, MUTED, spc=0.3)], line=1.3)])
    # 页码
    add_text(s, W - MARGIN - 0.8, 0.52, 0.8, 0.3, [P([R(f'{idx:02d}', 10, DIM, spc=1.6)], align=PP_ALIGN.RIGHT)])


def footer(s, text='数境 · 极简改版提案'):
    add_text(s, MARGIN, 7.05, 7, 0.25, [P([R(text, 9, DIM, spc=1.2)])])


def phone(s, name, x, y, h, label=None, label_above=True):
    path = BASE / name
    w = h * 780 / 1688
    pic = s.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))
    if label:
        ly = y - 0.31 if label_above else y + h + 0.14
        add_text(s, x - 0.04, ly, w + 0.1, 0.24, [P([R(label, 9, DIM, spc=2.2)], align=PP_ALIGN.LEFT)])
    return w


def caption(s, x, y, w, text, color=MUTED, size=10):
    add_text(s, x, y, w, 0.3, [P([R(text, size, color, spc=0.8)])])


def rule(s, x, y, w, color=LINE, h=0.008):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def rrect(s, x, y, w, h, fill=None, line=None, radius=0.06, line_w=0.75):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        sh.adjustments[0] = radius
    except Exception:
        pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    return sh


def shape_text(sh, text, size=11, color=TXT, bold=False, spc=0.6, align=PP_ALIGN.LEFT):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(0.16); tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.02); tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run(); r.text = text
    style_run(r, size=size, color=color, bold=bold, spc=spc)


# ============================================================ 01 封面
s = new_slide()
add_text(s, MARGIN, 1.42, 6.6, 0.3, [P([R('数境 · 界面改版提案', 11, GOLD, spc=2.6)])])
add_text(s, MARGIN, 1.86, 6.9, 2.3, [
    P([R('把画面', 52, TXT, bold=True, spc=1.2)], line=1.18),
    P([R('减到只剩内容', 52, TXT, bold=True, spc=1.2)], line=1.18),
])
add_text(s, MARGIN, 4.36, 6.2, 1.3, [
    P([R('十个入口、七十二种颜色、八档字号——', 14.5, MUTED, spc=0.4)], line=1.7),
    P([R('功能一条没少，画面却一直在抢注意力。', 14.5, MUTED, spc=0.4)], line=1.7),
])
rule(s, MARGIN, 5.95, 2.2, LINE)
add_text(s, MARGIN, 6.18, 6.2, 0.9, [
    P([R('设计稿 6 张  ·  390 × 844  ·  落地路线 3 期', 11.5, MUTED, spc=1.0)], line=1.6),
    P([R('2026.11', 11.5, DIM, spc=1.4)], line=1.6),
])
phone(s, 'p-home.png', 9.42, 0.50, 6.60)

# ============================================================ 02 诊断
s = new_slide()
header(s, 2, '01 · 诊断', '为什么现在的画面显得「重」',
       '数境不缺功能。缺的是一条规则：什么该出现在画面上，什么该等玩家来找。')

stats = [
    ('10', '个顶栏入口', '另有区域、难度、结晶 3 个常驻状态条'),
    ('72 + 202', '种颜色', '十六进制与 rgba 各一套，没有语义分工'),
    ('21', '种圆角写法', '另有 36 处渐变、70 处投影'),
    ('8', '档字号', '每档还带 calc() 缩放，同一层级的字说大就大'),
]
y = 2.20
for num, label, note in stats:
    add_text(s, MARGIN, y, 2.15, 0.55, [P([R(num, 26, GOLD, bold=True, spc=0.6)], line=1.0)])
    add_text(s, MARGIN + 2.18, y + 0.04, 3.4, 0.3, [P([R(label, 13.5, TXT, spc=0.8)])])
    add_text(s, MARGIN + 2.18, y + 0.40, 3.4, 0.3, [P([R(note, 10.5, DIM, spc=0.4)])])
    y += 1.06

phone(s, 'before_intro.png', 7.50, 2.32, 4.54, '现在 · 打开就是说明书')
phone(s, 'before_menu.png', 9.96, 2.32, 4.54, '现在 · 菜单 10 张卡片')
add_text(s, MARGIN, 6.62, 6.0, 0.3, [P([R('数据来自 src/css 静态统计', 9, DIM, spc=1.0)])])
footer(s)

# ============================================================ 03 五条减法
s = new_slide()
header(s, 3, '02 · 原则', '五条减法',
       '不是删功能，是给功能立规矩——每一条都能在代码里验收。')

rules = [
    ('01', '一屏一个主动作', '其余动作降级为文字链接，或收进菜单抽屉。'),
    ('02', '一个强调色', '暖金只留给「能按下去」和「正在前进」，其余全走墨色灰阶。'),
    ('03', '四档字号', '12 / 15 / 22 / 30；行高两档，留白也算进系统。'),
    ('04', '一套形状', '圆角 12、发丝线 1px，取消渐变、毛玻璃与投影。'),
    ('05', '入口从 10 到 2', '顶栏只留「当前在哪」和「菜单」，其余进一列抽屉。'),
]
y = 2.02
for num, title, desc in rules:
    add_text(s, MARGIN, y + 0.06, 0.8, 0.4, [P([R(num, 15, GOLD, spc=1.4)])])
    add_text(s, MARGIN + 0.78, y, 6.1, 0.36, [P([R(title, 17, TXT, bold=True, spc=1.0)])])
    add_text(s, MARGIN + 0.78, y + 0.40, 6.2, 0.34, [P([R(desc, 11.5, MUTED, spc=0.2)], line=1.35)])
    if num != '05':
        rule(s, MARGIN, y + 0.94, 6.95, LINE)
    y += 1.02

phone(s, 'p-quiz.png', 9.86, 2.21, 4.71, '改后 · 一屏只回答一个问题')
footer(s)

# ============================================================ 04 设计令牌
s = new_slide()
header(s, 4, '03 · 设计系统', '把 21 种圆角、8 档字号收成一套令牌',
       '颜色只分「底、面、线、字、强调」五级；强调色全屏最多出现一次。')

swatches = [
    ('#0A0B0E', '墨 · 底', RGBColor(0x0A, 0x0B, 0x0E)),
    ('#111318', '面 · 卡片', RGBColor(0x11, 0x13, 0x18)),
    ('#262931', '线 · 分隔', RGBColor(0x26, 0x29, 0x31)),
    ('#8B939F', '次要文字', RGBColor(0x8B, 0x93, 0x9F)),
    ('#ECEEF2', '正文', RGBColor(0xEC, 0xEE, 0xF2)),
    ('#D9A566', '强调 · 暖金', RGBColor(0xD9, 0xA5, 0x66)),
]
sx = MARGIN
for hexv, name, col in swatches:
    sh = rrect(s, sx, 2.10, 1.78, 0.52, fill=col, line=RGBColor(0x46, 0x4B, 0x56), radius=0.14)
    add_text(s, sx, 2.72, 1.78, 0.5, [
        P([R(name, 9, MUTED, spc=0.4)]),
        P([R(hexv, 8.5, DIM, spc=0.8)]),
    ], )
    sx += 1.94

# 字号
add_text(s, MARGIN, 3.58, 4, 0.3, [P([R('字号', 10, GOLD, spc=2.2)])])
sizes = [('30', '标题 / 数字', 30), ('22', '题干', 22), ('15', '正文 / 选项', 15), ('12', '注释 / 角标', 12)]
y = 3.95
for num, name, fs in sizes:
    add_text(s, MARGIN, y, 0.85, 0.45, [P([R('Aa', fs, TXT, bold=False, spc=0.5)], line=1.0)])
    add_text(s, MARGIN + 0.95, y + 0.05, 1.6, 0.3, [P([R(f'{num} pt', 10.5, GOLD, spc=0.6)])])
    add_text(s, MARGIN + 2.35, y + 0.05, 2.2, 0.3, [P([R(name, 11, MUTED, spc=0.4)])])
    y += 0.62

# 形状与控件：三件套 + 右侧名称
add_text(s, 6.95, 3.58, 4, 0.3, [P([R('形状与控件', 10, GOLD, spc=2.2)])])
b1 = rrect(s, 6.95, 3.98, 3.05, 0.56, fill=GOLD, line=None, radius=0.09)
shape_text(b1, '开始 · 约 6 分钟', size=11.5, color=RGBColor(0x0B, 0x0C, 0x0F), bold=True, spc=1.0)
b2 = rrect(s, 6.95, 4.70, 3.05, 0.56, fill=RGBColor(0x0E, 0x10, 0x14), line=LINE, radius=0.09)
shape_text(b2, 'A    (1, 2)', size=11.5, color=TXT, spc=1.0)
add_text(s, 6.95, 5.48, 3.2, 0.3, [P([R('跳过', 11, MUTED, spc=0.8)])])
add_text(s, 10.24, 4.12, 2.2, 0.3, [P([R('主按钮', 10.5, MUTED, spc=0.6)])])
add_text(s, 10.24, 4.84, 2.2, 0.3, [P([R('选项行', 10.5, MUTED, spc=0.6)])])
add_text(s, 10.24, 5.52, 2.2, 0.3, [P([R('文字按钮', 10.5, MUTED, spc=0.6)])])
add_text(s, 6.95, 5.94, 5.3, 0.3, [P([R('圆角 12 · 描边 1px · 无投影 · 无渐变', 10.5, DIM, spc=0.6)])])

rule(s, MARGIN, 6.28, CONTENT_W, LINE)
add_text(s, MARGIN, 6.46, CONTENT_W, 0.4, [P([
    R('间距 4 / 8 / 12 / 24', 10.5, MUTED, spc=0.6),
    R('      ·      图标 1.5px 单色线性', 10.5, MUTED, spc=0.6),
    R('      ·      字重只分正文与强调', 10.5, MUTED, spc=0.6),
    R('      ·      全站零毛玻璃（也顺手省掉一层合成开销）', 10.5, MUTED, spc=0.6),
])])
footer(s)

# ============================================================ 05 总览
s = new_slide()
header(s, 5, '04 · 总览', '改版后的五个画面',
       '同一套骨架：顶部一句状态、中间一块内容、底部一个主动作。')
shots = [
    ('p-home.png', '首页'), ('p-map.png', '地图'), ('p-quiz.png', '答题'),
    ('p-fb.png', '反馈'), ('p-wb.png', '错题'),
]
x = MARGIN
for name, label in shots:
    w = phone(s, name, x, 1.86, 4.56)
    add_text(s, x, 6.52, w, 0.3, [P([R(label, 11, MUTED, spc=1.6)])])
    x += w + 0.245
footer(s)

# ============================================================ 06 首页
s = new_slide()
header(s, 6, '05 · 首页', '打开先给「今天做什么」，而不是一张地图',
       '现在的首屏是一屏说明，菜单是十张卡片；改后是一句目标、一个按钮、三个入口。')
phone(s, 'before_intro.png', 0.90, 2.35, 4.55, '现在')
phone(s, 'p-home.png', 3.60, 2.35, 4.55, '改后')
add_text(s, 6.55, 2.18, 5.2, 0.3, [P([R('改了什么', 10, GOLD, spc=2.2)])])
items = [
    ('继续远征', '把上次的世界、区域、石碑直接接上，不用先选模式、再选难度。'),
    ('三个入口', '探索 / 练习 / 复习，按行为分，不按功能清单分。'),
    ('一行数据', '本周题量与正确率放在页脚，不抢主按钮的位置。'),
]
y = 2.56
for t, d in items:
    add_text(s, 6.55, y, 5.8, 0.3, [P([R(t, 13.5, TXT, bold=True, spc=0.8)])])
    add_text(s, 6.55, y + 0.34, 5.8, 0.62, [P([R(d, 11, MUTED, spc=0.2)], line=1.5)])
    y += 1.38
add_text(s, 6.55, 6.36, 5.8, 0.5, [P([R('「说明」不再当首屏：挪进首次进入时的一次性浮层，可跳过。', 9.5, DIM, spc=0.3)], line=1.4)])
footer(s)

# ============================================================ 07 地图
s = new_slide()
header(s, 7, '06 · 地图', '地图上只留两样东西：我在哪，我能做什么',
       '常驻控件从 4 层减到 2 层，把画面还给地形和角色。')
phone(s, 'before_map.png', 0.90, 2.35, 4.55, '现在')
phone(s, 'p-map.png', 3.60, 2.35, 4.55, '改后')
add_text(s, 6.55, 2.18, 5.2, 0.3, [P([R('改了什么', 10, GOLD, spc=2.2)])])
items = [
    ('顶栏 10 → 2', '只留区名与菜单；结晶、难度、目标条改到菜单与结算里，顶栏不再有第二排。'),
    ('进度变成一条线', '区域探索度用顶部 2px 细线，不再占一排胶囊。'),
    ('小地图收起来', '需要时从菜单展开；拇指区只留摇杆与互动键。'),
]
y = 2.56
for t, d in items:
    add_text(s, 6.55, y, 5.8, 0.3, [P([R(t, 13.5, TXT, bold=True, spc=0.8)])])
    add_text(s, 6.55, y + 0.34, 5.8, 0.62, [P([R(d, 11, MUTED, spc=0.2)], line=1.5)])
    y += 1.38
add_text(s, 6.55, 6.36, 5.8, 0.5, [P([R('底图取自当前版本真实画面，只替换了 HUD。', 9.5, DIM, spc=0.3)], line=1.4)])
footer(s)

# ============================================================ 08 答题
s = new_slide()
header(s, 8, '07 · 答题', '一屏只做一件事：读题、选一个、提交',
       '连对、连击、金币、两段思路、结算条，全部延后到答完之后。')
phone(s, 'before_quiz.png', 0.90, 2.35, 4.55, '现在')
phone(s, 'p-quiz.png', 3.60, 2.35, 4.55, '改后')
add_text(s, 6.55, 2.18, 5.2, 0.3, [P([R('改了什么', 10, GOLD, spc=2.2)])])
items = [
    ('状态只留题号', '03 / 10 与一条进度线；连对、连击、金币都移到结算页。'),
    ('选项改单列', '从 2×2 网格改成单列通栏，长选项不再挤成两行。'),
    ('解析默认收起', '答完先给一句「为什么」，想看完整推导再展开。'),
]
y = 2.56
for t, d in items:
    add_text(s, 6.55, y, 5.8, 0.3, [P([R(t, 13.5, TXT, bold=True, spc=0.8)])])
    add_text(s, 6.55, y + 0.34, 5.8, 0.62, [P([R(d, 11, MUTED, spc=0.2)], line=1.5)])
    y += 1.38
add_text(s, 6.55, 6.36, 5.8, 0.5, [P([R('选项贴底，拇指正好落在 A–D 上。', 9.5, DIM, spc=0.3)], line=1.4)])
footer(s)

# ============================================================ 09 反馈 / 错题 / 菜单
s = new_slide()
header(s, 9, '08 · 反馈与复习', '反馈回答三个问题，错题只留一个动作',
       '对错、为什么、下一步；复习列表按行排，不做卡片墙。')
w1 = phone(s, 'p-fb.png', 0.90, 2.35, 4.55, '反馈')
phone(s, 'p-wb.png', 0.90 + w1 + 0.24, 2.35, 4.55, '错题')
phone(s, 'p-menu.png', 0.90 + (w1 + 0.24) * 2, 2.35, 4.55, '菜单')
add_text(s, 8.02, 2.18, 4.3, 0.3, [P([R('规则', 10, GOLD, spc=2.2)])])
pts = [
    ('反馈页', '一个符号、一句话、一条主按钮；解析默认收起，不铺开。'),
    ('错题页', '一行一题，只保留「再做」；掌握与筛选放次级标签。'),
    ('菜单页', '十项功能一列排完，右侧只给一个数字，不给图标、不给底色。'),
]
y = 2.56
for t, d in pts:
    add_text(s, 8.02, y, 4.45, 0.3, [P([R(t, 12.5, TXT, bold=True, spc=0.8)])])
    add_text(s, 8.02, y + 0.32, 4.45, 0.9, [P([R(d, 10.5, MUTED, spc=0.2)], line=1.55)])
    y += 1.50
footer(s)

# ============================================================ 10 落地
s = new_slide()
header(s, 10, '09 · 落地', '分三期改，每一期都能单独上线',
       '先动令牌，再动骨架，最后逐屏替换——每期结束都能回滚。')
phases = [
    ('第一期', '1–2 周', '设计令牌', ['收敛颜色、字号、圆角、间距，', '删掉渐变与多余投影。全局生效，风险最低。']),
    ('第二期', '2–3 周', '骨架', ['顶栏 10 → 2，新增菜单抽屉与首页；', '老玩法切换保留一键入口。']),
    ('第三期', '3–4 周', '逐屏替换', ['答题、反馈、错题、报告四屏重排；', '每屏配回归截图与像素比对。']),
]
x = MARGIN
for i, (ph, wk, title, descs) in enumerate(phases):
    add_text(s, x, 2.10, 3.5, 0.3, [P([R(f'{ph}  ·  {wk}', 10, GOLD, spc=1.6)])])
    add_text(s, x, 2.45, 3.5, 0.35, [P([R(title, 17, TXT, bold=True, spc=1.0)])])
    add_text(s, x, 2.90, 3.42, 1.2, [P([R(d, 10.5, MUTED, spc=0.2)], line=1.55) for d in descs])
    if i < 2:
        sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 3.58), Inches(2.14), Inches(0.008), Inches(1.62))
        sh.fill.solid(); sh.fill.fore_color.rgb = LINE; sh.line.fill.background(); sh.shadow.inherit = False
    x += 3.92

metrics = [
    ('顶栏入口', '10', '2'), ('字号档位', '8', '4'), ('圆角写法', '21', '1'), ('渐变 / 投影', '36 / 70', '0'),
]
add_text(s, MARGIN, 4.20, 5, 0.3, [P([R('验收指标', 10, GOLD, spc=2.0)])])
x = MARGIN
for name, a, b in metrics:
    box = rrect(s, x, 4.58, 2.62, 1.12, fill=PANEL, line=LINE, radius=0.10)
    add_text(s, x + 0.22, 4.72, 1.6, 0.3, [P([R(name, 9.5, MUTED, spc=0.8)])])
    add_text(s, x + 0.22, 5.00, 2.3, 0.45, [P([
        R(a, 22, DIM, bold=True, spc=0.4), R('  →  ', 14, DIM), R(b, 22, GOLD, bold=True, spc=0.4)
    ])])
    x += 2.95

add_text(s, MARGIN, 6.12, CONTENT_W, 0.6, [
    P([R('验收方式', 10, GOLD, spc=2.0)], line=1.2),
    P([R('每期结束跑一次 tools/check.py 与 42 项无头冒烟；新界面按 390×844 出图比对，像素差异超过 2% 打回。', 10.5, MUTED, spc=0.2)], line=1.5),
])
footer(s)

# ============================================================ 11 结语
s = new_slide()
add_text(s, MARGIN, 1.62, 7.6, 0.3, [P([R('结语', 11, GOLD, spc=2.6)])])
add_text(s, MARGIN, 2.06, 7.6, 2.6, [
    P([R('简约不是把功能删掉，', 38, TXT, bold=True, spc=0.8)], line=1.35),
    P([R('是让每一屏只回答一个问题。', 38, TXT, bold=True, spc=0.8)], line=1.35),
])
add_text(s, MARGIN, 4.62, 6.6, 1.2, [
    P([R('六张设计稿按 390×844 出图，', 13, MUTED, spc=0.3)], line=1.75),
    P([R('颜色、字号、间距都写在 HTML 里，可直接进开发标注。', 13, MUTED, spc=0.3)], line=1.75),
])
rule(s, MARGIN, 6.02, 2.2, LINE)
add_text(s, MARGIN, 6.24, 6.0, 0.6, [
    P([R('设计稿：汇报/minimal-redesign/mockups.html', 10, DIM, spc=0.6)], line=1.6),
    P([R('出图：6 张 PNG · 2× 分辨率', 10, DIM, spc=0.6)], line=1.6),
])
phone(s, 'p-menu.png', 9.58, 0.62, 6.3)

prs.save(str(OUT))
print('saved', OUT)
