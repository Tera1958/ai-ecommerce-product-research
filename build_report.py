# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.abspath(__file__))
CHART = os.path.join(ROOT, 'charts')
SCREEN = os.path.join(ROOT, 'screenshots')
OUT = os.path.join(ROOT, 'report', '用Agent做亚马逊宠物用品选品报告.docx')

HEI = '黑体'
SONG = '宋体'
KAI = '楷体'
EN = 'Times New Roman'
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x59, 0x59, 0x59)

doc = Document()

# ---------- page setup ----------
sec = doc.sections[0]
sec.page_height = Cm(29.7)
sec.page_width = Cm(21.0)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)


def set_font(run, cn=SONG, size=12, bold=False, color=BLACK, en=EN, italic=False):
    run.font.name = en
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def style_base(name, cn, size, bold, color, before=0, after=0, indent=None, line=1.5):
    st = doc.styles[name]
    st.font.name = EN
    st.element.rPr.rFonts.set(qn('w:eastAsia'), cn)
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.color.rgb = color
    pf = st.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent is not None:
        pf.first_line_indent = indent
    else:
        pf.first_line_indent = Pt(0)
    return st


# Normal: 宋体 12, justified, 1.5 line, first-line indent 2 chars (24pt)
style_base('Normal', SONG, 12, False, BLACK, after=0, line=1.5, indent=Pt(24))
doc.styles['Normal'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for nm, cn, sz, b, af in [('Heading 1', HEI, 16, True, 6), ('Heading 2', HEI, 14, True, 5), ('Heading 3', HEI, 12, True, 4)]:
    style_base(nm, cn, sz, b, BLACK, before=(14 if nm == 'Heading 1' else 11), after=af, line=1.5, indent=Pt(0))
    doc.styles[nm].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
try:
    style_base('Title', HEI, 18, True, BLACK, after=18, line=1.5, indent=Pt(0))
    doc.styles['Title'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
except Exception:
    pass


def heading(text, level):
    p = doc.add_paragraph(style='Heading %d' % level)
    r = p.add_run(text)
    set_font(r, cn=HEI, size=(16, 14, 12)[level - 1], bold=True, color=BLACK)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.keep_with_next = True
    return p


def body(text, indent=True):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_font(r, cn=SONG, size=12)
    p.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    p.paragraph_format.line_spacing = 1.5
    return p


def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text)
    set_font(r, cn=SONG, size=12)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.5
    return p


def center_line(text, cn=SONG, size=12, bold=False, color=BLACK, after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_font(r, cn=cn, size=size, bold=bold, color=color)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(after)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_font(r, cn=SONG, size=10.5, color=BLACK)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    return p


def source_line(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_font(r, cn=SONG, size=10.5, color=GRAY)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    return p


def add_image(fname, width_cm, cap, src):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run()
    run.add_picture(os.path.join(CHART, fname), width=Cm(width_cm))
    caption(cap)
    source_line(src)


def add_screenshot(fname, cap, width_cm=16.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run()
    run.add_picture(os.path.join(SCREEN, fname), width=Cm(width_cm))
    caption(cap)


def shade(cell, hexfill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), hexfill)
    tcPr.append(shd)


def set_cell(cell, text, bold=False, align='left', header=False):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                   'right': WD_ALIGN_PARAGRAPH.RIGHT}[align]
    r = p.add_run(text)
    set_font(r, cn=SONG, size=10.5, bold=bold or header)
    if header:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def make_table(headers, rows, aligns, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        set_cell(hdr[i], h, header=True)
        shade(hdr[i], 'D9D9D9')
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader')
    th.set(qn('w:val'), 'true')
    trPr.append(th)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            set_cell(cells[i], val, align=aligns[i])
    # cant split every row
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit')
        trPr.append(cs)
    if widths:
        for i, w in enumerate(widths):
            for r in t.rows:
                r.cells[i].width = Cm(w)
    return t


def page_break():
    doc.add_paragraph().paragraph_format.first_line_indent = Pt(0)
    doc.add_page_break()


# ================= COVER =================
for _ in range(4):
    doc.add_paragraph().paragraph_format.first_line_indent = Pt(0)
center_line('用 Agent 做亚马逊宠物用品店铺选品', cn=HEI, size=26, bold=True, after=10)
center_line('——跨境电商运营期末项目报告', cn=KAI, size=15, after=30)
for _ in range(6):
    doc.add_paragraph().paragraph_format.first_line_indent = Pt(0)
info = [('项目方向', '项目二：跨境电商运营'), ('研究主题', '用 Agent 做亚马逊宠物用品店铺选品'),
        ('选定行业', '宠物行业'), ('姓名 / 学号', '黄欣芸 / 2024020296'),
        ('专业', '深圳大学 经济学专业（辅修计算机）'), ('完成时间', '2026 年 11 月')]
ct = doc.add_table(rows=0, cols=2)
ct.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in info:
    c = ct.add_row().cells
    set_cell(c[0], k, bold=True, align='center')
    set_cell(c[1], v, align='left')
    c[0].width = Cm(4.5)
    c[1].width = Cm(9.5)
page_break()

# ================= TOC =================
center_line('目  录', cn=HEI, size=16, bold=True, after=12)
p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Pt(0)
run = p.add_run()
fldBegin = OxmlElement('w:fldChar'); fldBegin.set(qn('w:fldCharType'), 'begin')
instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve')
instr.text = 'TOC \\o "1-2" \\h \\z \\u'
fldSep = OxmlElement('w:fldChar'); fldSep.set(qn('w:fldCharType'), 'separate')
tt = OxmlElement('w:t'); tt.text = '打开文档后右键“更新域”可生成目录页码'
fldEnd = OxmlElement('w:fldChar'); fldEnd.set(qn('w:fldCharType'), 'end')
for e in (fldBegin, instr, fldSep, tt, fldEnd):
    run._r.append(e)
# auto update fields on open
settings = doc.settings.element
upd = OxmlElement('w:updateFields'); upd.set(qn('w:val'), 'true')
settings.append(upd)
page_break()

# ================= ABSTRACT =================
heading('报告摘要', 1)
body('本报告围绕一个尚未开店的宠物用品店主如何用 Agent 完成亚马逊选品这一真实出海问题展开。在没有店铺销量、广告和盈利数据的前提下，选品是唯一可以仅依靠公开数据完整跑通的环节。本次研究严格限定在选品边界内，不做广告费用、流量、盈利、单位经济以及 ACOS、CPC 等依赖真实运营反馈的测算，所有结论只用亚马逊（amazon.com）与 1688 国内版的真实数据支撑。')
body('研究先用亚马逊畅销榜、新品热卖榜和搜索补全关键词验证需求真实存在，再对自动移动玩具、普通益智玩具、大型犬嗅闻垫三条赛道各采集一整页共 48 条真实在售商品进行量化对比。结果显示，自动移动玩具评论中位数仅 58 条、价格战明显且存在质量翻车，普通益智玩具评论中位数高达 3350 条、进入壁垒高，而大型犬嗅闻垫价格中位数达 23.79 美元、54% 是评论不超过 600 条的新品，其中 11 个售价在 26 美元以上，兼具较高价位与新品能够出单的特征。')
body('结合头部商品 AWOOF 的真实差评痛点（真空压缩导致毛毡叶片压平、难度过低、垫子被掀翻、材质偏薄）与低评论赢家 YOPSI 的对症卖点，报告把选品方向收敛到大型及超大尺寸犬用嗅闻垫，并在 1688 国内版找到 45 个真实供应商，核对了两家代表性工厂的 MOQ、价格与资质，确认布艺毛毡供应链与该品类高度匹配、最低 1 个即可起批。主要不确定性在于样本为单页截面数据、评论数只是销量的代理指标，且结论会随竞品进入和平台规则变化，需要在真实下单前由人工做最终决策。')
page_break()

# ================= 1 =================
heading('1  出海实际问题与任务边界', 1)
heading('1.1  要解决的实际问题：新手店主的选品信息困境', 2)
body('跨境电商出海的第一步不是投放广告，而是决定卖什么。对一个没有经验、没有店铺数据的新手店主来说，选品面临三个具体困难：一是信息分散，需求、竞品、供应链数据分布在不同平台，人工逐个查看耗时且容易遗漏；二是真假难辨，仅凭主观感觉或单个爆款容易误判，把白牌混战的红海当成机会；三是证据无法沉淀，选品过程缺少可复核的记录，答辩或复盘时说不清结论从何而来。本报告要验证的核心问题是：Agent 能否在选品环节承担批量取数、结构化整理和反证工作，帮助店主基于真实证据而不是感觉做出选品判断。')
heading('1.2  场景假设：尚未开店的宠物用品店主', 2)
body('本次身份设定为一名计划做宠物用品的店铺店主，但店铺实际上还没有开设，所有运营场景均为假设。选择宠物行业，是因为宠物用品在亚马逊上需求稳定、品类丰富，且大量商品为布艺、毛绒、毛毡等非电子结构，与国内成熟供应链匹配度高，适合新手作为切入行业。')
heading('1.3  明确边界：只做选品，不做运营反馈类测算', 2)
body('由于店铺尚未真实经营，广告费用、流量、盈利、单位经济以及 ACOS、CPC、CPA 等指标都需要店铺跑起来、有真实订单和广告投放之后才能取得反馈，本次一律不做；即使资料清单中包含相关技能，也按边界要求不采用。唯一的切入点是选品，因为在品类确定之前，选品不需要依赖店铺自身数据，只使用现有的公开数据就能把结果跑出来。这一边界既是数据可得性的客观限制，也保证了报告不出现没有证据支撑的推算。')
heading('1.4  研究对象与主线', 2)
body('研究对象为亚马逊美国站宠物用品中的犬用玩具与喂食益智类商品，主线按照需求验证、竞争分析、机会识别、供应链匹配四个环节依次推进，最后给出未来可行的 Agent 协作全链路设想。每个环节都标注数据来源与证据等级，关键的立项、下单和差异化决策保留给人工，Agent 不替代人做最终决定。')
page_break()

# ================= 2 =================
heading('2  数据源、工具与合规性', 1)
heading('2.1  数据源选择及原因', 2)
body('报告采用两条明确且相互独立的真实数据源。商品、竞品与评论调研一律使用亚马逊（amazon.com）真实数据，因为目标市场就是亚马逊美国站，平台上的在售价格、评分、评论和排名直接反映真实竞争情况；供应链调研一律使用 1688 国内版，因为它是国内源头工厂和批发商最集中的采购平台，能核对真实的起批量、阶梯价、工厂资质和发货能力。两条数据源分工清晰，不交叉混用，也不使用任何虚构或来源不明的数据。')
heading('2.2  工具：GitHub 技能库方法论加浏览器真实采集', 2)
body('本次参考了 GitHub 上的 sealeap-amazon-skills 技能库并完整克隆到本地。库内脚本主要面向需要付费 API 密钥的第三方数据服务，当前环境没有相关凭证，因此只借鉴其方法论，真实数据改用浏览器直接采集。具体做法是通过浏览器打开亚马逊和 1688 页面，用脚本在页面加载完成后提取真实渲染出来的字段，并以 JSON 格式落盘保存，保证每一个数字都能回溯到具体页面。')
add_screenshot('github_skill.png', '图 1  GitHub 上的 sealeap-amazon-skills 技能库（方法论来源）')
heading('2.3  证据分级与人类决策闸门', 2)
body('技能库的核心方法论是证据分级：把信息区分为 FACT（页面直接可见的事实）、ESTIMATE（基于真实数据的估算）、ASSUMPTION（明确标注的假设）和 UNKNOWN（无法取得的信息）。缺少证据时直接标记为 HOLD，不补造数据。本报告中价格、评分、评论数、MOQ 等均为 FACT；用评论数作为累计销量和成熟度的代理指标属于 ESTIMATE，并在文中明确说明；销量绝对值、广告转化等无法取得的内容标记为 UNKNOWN，不做猜测。与此同时，立项、下单和差异化方向由人类保留最终决策闸门，Agent 只负责取数、整理和反证。')
heading('2.4  合规性如何保证', 2)
bullet('只采集登录后正常可见的公开页面信息，不绕过付费墙、不破解权限、不调用无凭证的付费接口。')
bullet('需要登录或出现人机验证时，由本人在浏览器中亲自完成，Agent 不接触账号密码，验证通过后再继续采集。')
bullet('所有数据以原始页面渲染结果为准并落盘保存，不伪造商品、评论或供应商，不把估算值包装成事实。')
bullet('仅用于课程学习与选品方法研究，不发生任何实际下单、付款或对外发送信息的行为。')
page_break()

# ================= 3 =================
heading('3  需求验证：真实需求的证据', 1)
heading('3.1  畅销榜与新品榜给出的信号', 2)
body('报告采集了亚马逊宠物用品总畅销榜 30 条和新品热卖榜 30 条真实数据。总畅销榜前列被食品、零食、尿垫等大牌高频消耗品占据，说明宠物用品整体需求稳定但头部集中；新品热卖榜中则出现大量以极低评论数冲进榜单的自动互动玩具，例如自动弹跳球、感应玩具等，说明带有解闷、互动、益智属性的新品仍有快速进入榜单的机会，市场并不只认老牌商品。')
add_screenshot('amz_bsr.png', '图 2  亚马逊宠物用品总畅销榜（前列被尿垫、零食等消耗品占据）')
add_screenshot('amz_new_releases.png', '图 3  亚马逊宠物用品新品热卖榜（出现互动球、互动松鼠等低评论新品）')
heading('3.2  搜索补全验证真实长尾需求', 2)
body('为避免主观判断，报告调用亚马逊官方搜索补全接口，对 8 组种子词提取真实的用户搜索建议。结果显示需求围绕“自己动（self moving）”“解闷（boredom）”“嗅闻（sniffing/snuffle）”等场景展开，并存在大量按犬体型（small、medium、large dogs）、使用场景（indoor、anxiety、senior）和品牌词区分的长尾词。例如 interactive dog toy 一组就出现 for large dogs、for aggressive chewers、self-moving 等多条建议，证明“给大型犬解闷、慢食和嗅闻”是用户真实会搜索的需求，而不是凭空设想。')
add_screenshot('amz_autocomplete.png', '图 4  亚马逊搜索补全接口返回的真实关键词（含 for large dogs、large breed 等长尾）')
heading('3.3  需求验证小结', 2)
body('榜单数据证明宠物用品需求稳定且新品有机会，搜索补全进一步把需求聚焦到解闷、益智和嗅闻场景，尤其是按大型犬细分的长尾需求真实存在。需求环节的结论均为 FACT 与基于真实关键词的 ESTIMATE，为后续竞争分析提供了明确方向。')
page_break()

# ================= 4 =================
heading('4  竞争分析：三条赛道的真实对比', 1)
body('在需求方向明确后，报告选取自动移动玩具、普通益智玩具和大型犬嗅闻垫三个精准词，各采集一整页 48 条真实在售商品，统一比较价格、评论数、评分和低评论新品占比，确保同口径对比。')
heading('4.1  三赛道量化指标对比', 2)
make_table(
    ['指标', '大型犬嗅闻垫', '自动移动玩具', '普通益智玩具'],
    [
        ['每页样本数', '48', '48', '48'],
        ['价格样本数', '46', '24', '42'],
        ['价格区间（美元）', '9.94–44.99', '7.99–110.47', '7.19–36.99'],
        ['价格中位数（美元）', '23.79', '16.55', '15.64'],
        ['评论数中位数（条）', '556', '58', '3350'],
        ['平均评分（星）', '4.40', '4.40', '4.30'],
        ['低评论商品占比（≤600条）', '54%', '63%', '27%'],
        ['低评论且售价≥26美元（个）', '11', '5', '7'],
    ],
    aligns=['left', 'center', 'center', 'center'],
    widths=[4.6, 3.8, 3.8, 3.8])
caption('表 1  三条赛道基于各 48 条真实搜索结果的量化对比')
source_line('数据来源：亚马逊美国站搜索结果（每页 48 条），作者整理；价格按美元、评论数按页面显示值统计')
add_image('chart1_track_compare.png', 16.0,
          '图 5  三条赛道价格中位数、评论数中位数与低评论占比对比',
          '数据来源：亚马逊美国站真实搜索结果，作者整理')
add_screenshot('amz_search_snuffle.png', '图 6  大型犬嗅闻垫真实搜索结果页（共 825 条，本页为前 48 条采集来源）')
heading('4.2  自动移动玩具：低门槛但快速混战、价格战', 2)
body('自动移动玩具评论数中位数仅 58 条，低评论商品占 63%，看似进入门槛低，但价格中位数只有 16.55 美元，且大量白牌商品高度雷同，属于快速跟卖、打价格战的赛道。该类带电子结构的商品还存在质量翻车风险，样本中出现 2.8、2.9 分的低分商品，电子故障和退货压力对新手不友好。')
heading('4.3  普通益智玩具：高评论壁垒难以突破', 2)
body('普通益智玩具评论数中位数高达 3350 条，低评论商品仅占 27%，说明头部商品积累了深厚的销量和评价壁垒，新品很难在短期内获得信任和自然流量，不适合作为新手首款切入。')
heading('4.4  大型犬嗅闻垫：高价位与新品能出单并存', 2)
body('大型犬嗅闻垫价格中位数达 23.79 美元，明显高于另外两条赛道；评论数中位数为 556 条，54% 是评论不超过 600 条的新品，其中 11 个售价在 26 美元以上，平均评分 4.40。这说明该品类既没有被白牌完全同质化，又真实存在低评论新品以较高价格出单的空间，且非电子结构带来的质量、知识产权和退货风险更低。')
heading('4.5  头部商品差评揭示的真实痛点', 2)
body('报告对头部商品 AWOOF（ASIN B07N1JYYCW，约 2.19 万条评论、售价 9.94 美元的小尺寸基础款）的真实评论进行分析，归纳出重复出现的四类痛点：')
bullet('真空压缩包装导致毛毡叶片被压平，即使手动整理也难以立起来，影响藏食效果。')
bullet('难度过低、零食藏不住，狗会把整个垫子掀翻倒出食物，达不到慢食和益智目的。')
bullet('材质偏薄、做工 flimsy，部分用户需要喷水烘干才能让垫子恢复蓬松。')
bullet('少数狗对垫子感到害怕、不愿使用，存在个体接受度问题。')
add_screenshot('amz_awoof_reviews.png', '图 7  AWOOF 评论页真实评分分布（共 21,980 条，4.2 星）')
add_screenshot('amz_awoof_critical.png', '图 8  AWOOF 低星评论实例（垫子被压平、狗感到害怕）')
heading('4.6  低评论赢家如何对症解决', 2)
body('低评论赢家 YOPSI（ASIN B0CK87K3TT，514 条评论、售价 28.89 美元、4.6 星，2023 年 10 月上架）的卖点正好针对上述痛点：尺寸达 39.4×23.6 英寸，适合大型犬；提供多种难度和多种布料纹理，避免过于简单；带防滑底防止被掀翻；可机洗、无小塑料件，兼顾安全与耐用。它以不到头部商品零头的评论数、接近三倍的价格获得 4.6 星，是“对症设计即可高价出单”的直接证据。')
add_screenshot('amz_yopsi_detail.png', '图 9  低评论赢家 YOPSI 详情页（4.6 星、514 条、Amazon’s Choice、1K+ bought in past month）')
page_break()

# ================= 5 =================
heading('5  机会识别：收敛到大型犬嗅闻垫', 1)
heading('5.1  机会判断与证据', 2)
body('综合需求与竞争证据，报告把选品方向收敛到大型及超大尺寸犬用嗅闻垫。判断依据有三：一是真实搜索关键词和榜单证明大型犬解闷、嗅闻需求存在；二是该赛道价格中位数高、低评论新品占比过半且能卖出高价，进入壁垒与回报相对平衡；三是非电子布艺毛毡结构与国内供应链匹配，质量和合规风险可控。')
add_image('chart2_opportunity_scatter.png', 15.0,
          '图 10  大型犬嗅闻垫售价与评论数分布（机会区为低评论×高价格）',
          '数据来源：亚马逊美国站 snuffle mat for large dogs 真实搜索结果，作者整理')
body('图 2 中左上角虚线划分出的机会区集中了多个评论数低于 600 条、售价高于 26 美元的商品，而右下角的 AWOOF 虽然评论数巨大却只卖 9.94 美元，说明基础小尺寸款已饱和，真正的机会在大尺寸、差异化的新品上。')
heading('5.2  差异化方向（供人工决策）', 2)
make_table(
    ['真实差评痛点', '可落地的差异化方向'],
    [
        ['真空压缩导致叶片压平', '改进包装与填充工艺，增加不易压塌的立体结构，到货即蓬松'],
        ['难度过低、零食藏不住', '设计多难度分区与深浅不一的藏食结构，适配不同经验的犬只'],
        ['垫子被整个掀翻', '加大防滑底、增加配重或固定设计，强化稳定性'],
        ['材质偏薄、做工一般', '加厚毛毡与布料、加固缝线，突出耐用与可机洗'],
        ['大型犬适配不足', '主打超大尺寸与多纹理，明确标注适配大型、超大犬'],
    ],
    aligns=['left', 'left'],
    widths=[6.0, 10.0])
caption('表 2  基于真实差评的差异化方向')
source_line('数据来源：AWOOF 真实评论与 YOPSI 卖点，作者整理；最终是否采用由人工决定')
heading('5.3  风险与不确定性', 2)
bullet('评论数是累计销量和成熟度的代理指标，并非真实销量绝对值，存在估算成分（ESTIMATE）。')
bullet('样本为单页、单时点的截面数据，未覆盖全部品类和后续排名变化。')
bullet('若大量卖家跟进，机会区会快速拥挤，需要持续监控竞品和价格。')
page_break()

# ================= 6 =================
heading('6  供应链匹配：1688 国内版真实供应商', 1)
heading('6.1  供应商总览', 2)
body('在 1688 国内版登录后搜索“宠物嗅闻垫”，报告共整理出 45 个真实在售供应商，地域集中在河北南宫（毛毡布艺产业带）以及广州、绍兴、东莞、诸暨等地的宠物用品和家居用品公司，页面可见公司名称、店铺回头率、价格和起批信息，证明该品类在国内有充足且成熟的货源。')
add_screenshot('1688_search.png', '图 11  1688“宠物嗅闻垫”搜索结果（真实价格、回头率、销量与厂家标识）')
heading('6.2  两家代表性工厂核对', 2)
body('为拿到准确的 MOQ、价格和工厂资质，报告打开两家代表性工厂的真实详情页逐项核对，结果如下。')
body('需要说明的是，这两家并非按打分排名选出，而是目的抽样：在 45 个真实供应商中，先以“真实源头工厂、有回头率和履约数据”为基本标准，再各选一种合作模式的代表——一家入驻 11 年的老牌工厂，低 MOQ、多规格现货，适合小批量试单；一家四星新厂，回头率高、支持定制代发，适合后续差异化。')
make_table(
    ['对比项', '南宫尚全优毛毡有限公司', '南宫市创实纺织品有限公司'],
    [
        ['入驻年限', '11 年', '2 年'],
        ['供应链等级', '老牌工厂', '四星供应链'],
        ['起批量 MOQ', '1 个起批', '2 个起批'],
        ['价格（人民币）', '22.50–47.00 元（多规格）', '38.10 元'],
        ['累计已售', '4500+ 个', '200+ 个'],
        ['综合履约率', '96%', '94.9%'],
        ['店铺好评率 / 回头率', '好评 98.9% / 回头 48%', '品质达标 100% / 回头 55.7%'],
        ['支持服务', '多规格现货、大库存', '多色定制、贴标签、密文代发'],
        ['发货地', '广东深圳', '广东深圳'],
    ],
    aligns=['left', 'center', 'center'],
    widths=[3.8, 6.1, 6.1])
caption('表 3  两家 1688 真实供应商的 MOQ、价格与资质对比')
source_line('数据来源：1688 国内版工厂真实详情页，作者整理；价格为人民币、按页面显示值统计')
add_screenshot('1688_factory_detail.png', '图 12  南宫尚全优毛毡工厂详情页（入驻 11 年、1 个起批、¥22.50–47.00 多规格）')
body('对比可见，老牌工厂入驻 11 年、履约率 96%、1 个即可起批且规格齐全、库存充足，适合新手小批量试单；四星供应链工厂虽入驻时间短，但回头率更高、品质达标率 100%，并支持多色定制、贴标签和密文代发，适合后续做差异化和私有款。最低 1 个起批显著降低了新手的试错门槛。')
heading('6.3  供应链与选品的匹配性', 2)
body('嗅闻垫主要由毛毡、布料、防滑底等布艺材料缝制而成，不依赖复杂电子元器件，正好对应河北南宫等地成熟的毛毡布艺产业带；工厂普遍支持多规格、多颜色和定制，能够承接第 5 章提出的立体结构、加厚、防滑等差异化改动，且从深圳发货便于衔接后续跨境物流，供应链与选品方向高度匹配。')
heading('6.4  无官方接口下的浏览器采集局限与迭代', 2)
body('由于没有可用的官方数据接口或付费 API 凭证，Agent 无法直接取数，只能通过浏览器模拟人工操作采集。这种方式在真实推进中暴露出几个明显局限。')
bullet('虚拟滚动列表导致采集不完整：1688 同一时刻只有约 6 个卡片完整渲染，且广告卡与自然卡使用不同类名，整页一次性提取会出现价格截断、阶梯价和销量缺失，只能滚动增量提取，并打开商品详情页核对 MOQ 与价格。')
bullet('操作过快易触发人机验证：短时间内连续点击、翻页会触发亚马逊“I am human”等验证，Agent 不能自主绕过，必须暂停并由人工完成验证后才能继续，自动化连续性和效率受限。')
bullet('页面结构不稳定：平台会随时调整 DOM 结构与类名，采集脚本需要持续维护，无法一次写死长期复用。')
body('报告通过滚动加载、兼容两类类名、详情页核对等方式逐步修正，最终拿到完整数据。这一过程说明，在缺少官方接口时，Agent 采集需要针对页面结构持续迭代，且无法完全脱离人工接管。')
page_break()

# ================= 7 =================
heading('7  适用边界与不确定性', 1)
heading('7.1  结论的适用条件', 2)
body('本报告结论适用于没有店铺数据、希望用公开数据完成前期选品的新手店主，适用品类为亚马逊美国站宠物用品中的非电子布艺类商品。一旦店铺真实开设并产生订单、广告数据，选品方法就应与真实转化、复购和广告反馈结合，不能再只依赖公开页面数据。')
heading('7.2  数据局限', 2)
bullet('每个赛道只采集单页 48 条截面数据，未覆盖全部搜索结果和时间维度变化。')
bullet('评论数、评分和价格是页面时点值，会随时间波动；评论数仅作为销量代理指标。')
bullet('1688 价格与资质为页面显示信息，实际成交、打样质量和交期需在真实询价、验厂后确认。')
heading('7.3  本报告不能回答的问题', 2)
body('受边界限制，报告不回答广告投入产出、真实流量、盈利与单位经济、ACOS/CPC 等问题，也不预测具体销量和利润；这些内容必须在店铺真实运营、取得反馈数据后再分析。报告中所有此类内容均标记为 UNKNOWN，不做无依据推测。')
page_break()

# ================= 8 =================
heading('8  未来可行的 Agent 协作全链路', 1)
body('在选品被验证可行后，Agent 的协作可以沿选品、上架、视觉素材、店铺运营等环节向全链路延展，但不同环节的数据依赖和人类闸门不同。')
add_image('chart3_agent_flow.png', 16.0,
          '图 13  用 Agent 做宠物用品的全链路协作流程',
          '数据来源：作者基于 sealeap 技能方法论与本次实践整理')
heading('8.1  各环节的 Agent 分工', 2)
make_table(
    ['环节', 'Agent 可承担的工作', '人类保留的闸门'],
    [
        ['需求验证', '批量采集榜单、关键词与趋势', '判断是否进入该方向'],
        ['竞争分析', '结构化竞品 Listing、评论与痛点', '确认机会与差异化假设'],
        ['机会识别', '按价格、评论、评分量化筛选', '最终立项决策'],
        ['供应链匹配', '核对 1688 货源、MOQ 与资质', '选厂、打样与下单'],
        ['上架准备', '生成标题、五点、关键词与文案', '审核合规与品牌口径'],
        ['视觉素材', '生成主图、A+ 页面与场景图', '把关品牌形象与真实性'],
        ['店铺运营', '广告、流量、竞品跟进与改价建议（用亚马逊运营 skill）', '预算、调价与投放决策'],
    ],
    aligns=['center', 'left', 'left'],
    widths=[3.0, 6.5, 6.5])
caption('表 4  全链路 Agent 分工与人类决策闸门')
source_line('数据来源：作者基于本次真实实践与技能库治理方法整理')
heading('8.2  落地前提', 2)
body('全链路落地需要满足三个前提：一是数据始终真实可溯源，继续坚持证据分级，缺证据就 HOLD；二是人类保留立项、下单、差异化和合规的最终闸门，Agent 不自动决策；三是开店后再引入真实运营数据，广告、流量和盈利类环节在拿到反馈后才启动，避免在没有证据时提前测算。本次作业已用公开数据真实跑通前四个选品环节，验证了 Agent 参与选品在方法上可行，后续环节则作为开店后的延展方向。')

# ================= SOURCES =================
page_break()
heading('数据来源与参考资料', 1)
refs = [
    '亚马逊美国站（amazon.com）宠物用品畅销榜、新品热卖榜及搜索结果页面，采集时间：2026 年 11 月。',
    '亚马逊搜索补全接口 completion.amazon.com/api/2017/suggestions，美国站（mid=ATVPDKIKX0DER，language=en_US）。',
    '1688 国内版（1688.com）“宠物嗅闻垫”搜索结果及工厂商品详情页，采集时间：2026 年 11 月。',
    'sealeap-amazon-skills 技能库：https://github.com/xjli360/sealeap-amazon-skills，用于证据分级与人类闸门方法论参考。',
]
for r in refs:
    bullet(r)

heading('附录：本地数据文件清单', 2)
files = [
    'bsr_pet_supplies_overall.json：宠物用品总畅销榜 30 条',
    'new_releases_pet_supplies.json：新品热卖榜 30 条',
    'autocomplete_keywords.json：8 组种子词真实搜索补全',
    'search_self_moving_dog_toy.json：自动移动玩具搜索页 48 条',
    'search_dog_puzzle_toy.json：益智玩具搜索页 48 条',
    'search_snuffle_mat_large.json：大型犬嗅闻垫搜索页 48 条',
    'product_B0CK87K3TT_facts.json：YOPSI 商品完整事实',
    'reviews_awoof_1star.json：AWOOF 真实评论样本',
    'sourcing_1688_search.json：1688 供应商 45 个',
    'sourcing_suppliers_comparison.json：两家工厂对比数据',
]
for f in files:
    bullet(f)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print('saved:', OUT)
