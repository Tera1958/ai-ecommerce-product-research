# -*- coding: utf-8 -*-
"""把本项目的 Word 报告转换为 GitHub 友好的 Markdown。

用法：
    python src/docx_to_markdown.py report/报告.docx docs/report.md

说明：
- 按正文顺序处理段落与表格；目录内容控件（w:sdt）会被整体跳过，Markdown 由 GitHub 自动生成锚点目录。
- 文档内嵌图片原样抽取到 Markdown 同级的 images/ 目录，不重新编码。
- 仅依赖 python-docx。
"""
import os
import re
import sys

from docx import Document
from docx.oxml.ns import qn

A_BLIP = qn('a:blip')
R_EMBED = qn('r:embed')
W_P = qn('w:p')
W_TBL = qn('w:tbl')
W_TC = qn('w:tc')


def run_to_md(run):
    text = run.text or ''
    if not text:
        return ''
    # 标题里的加粗不再重复加 **
    if run.font.bold:
        text = f'**{text}**'
    if run.font.italic:
        text = f'*{text}*'
    return text


def paragraph_text(p):
    """提取段落文本；若含图片，返回文本和 rId 列表。"""
    parts = []
    for node in p._p.iter():
        if node.tag == qn('w:t') and node.text:
            parts.append(node.text)
    text = ''.join(parts).strip()
    rids = []
    for blip in p._p.iter(A_BLIP):
        rid = blip.get(R_EMBED)
        if rid:
            rids.append(rid)
    return text, rids


def styled_text(p):
    """尽量保留 run 级加粗；普通段落使用。"""
    out = []
    for r in p.runs:
        out.append(run_to_md(r))
    text = ''.join(out).strip()
    if not text:
        text, _ = paragraph_text(p)
    return text


def is_page_break_only(p):
    if (p.text or '').strip():
        return False
    for br in p._p.iter(qn('w:br')):
        if br.get(qn('w:type')) == 'page':
            return True
    return False


def cell_to_md(tc):
    paras = []
    for p in tc.findall(W_P):
        texts = [t.text or '' for t in p.iter(qn('w:t'))]
        line = ''.join(texts).strip()
        if line:
            paras.append(line)
    cell = '<br>'.join(paras)
    cell = cell.replace('|', '\\|').replace('\n', ' ')
    return cell


def table_to_md(tbl):
    rows = []
    for tr in tbl.findall(qn('w:tr')):
        cells = [cell_to_md(tc) for tc in tr.findall(W_TC)]
        if any(c for c in cells):
            rows.append(cells)
    if not rows:
        return ''
    width = max(len(r) for r in rows)
    rows = [r + [''] * (width - len(r)) for r in rows]
    header = rows[0]
    lines = ['| ' + ' | '.join(header) + ' |',
             '| ' + ' | '.join(['---'] * width) + ' |']
    for r in rows[1:]:
        lines.append('| ' + ' | '.join(r) + ' |')
    return '\n'.join(lines)


def main():
    if len(sys.argv) < 3:
        print('usage: python docx_to_markdown.py <input.docx> <output.md>')
        sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    img_dir = os.path.join(os.path.dirname(os.path.abspath(dst)), 'images')
    os.makedirs(img_dir, exist_ok=True)

    doc = Document(src)
    rels = doc.part.related_parts
    body = doc.element.body

    md = []
    title_done = False
    skip_toc_title = False
    img_count = 0

    for child in body.iterchildren():
        if child.tag == W_TBL:
            md.append(table_to_md(child))
            md.append('')
            continue
        if child.tag != W_P:
            # w:sdt（目录控件）、w:sectPr 等直接跳过
            continue

        from docx.text.paragraph import Paragraph
        p = Paragraph(child, doc)
        style = (p.style.name if p.style else '') or ''
        text, rids = paragraph_text(p)

        # 跳过静态“目 录”标题（目录控件本身是 w:sdt，已被跳过）
        compact = re.sub(r'\s+', '', text)
        if compact == '目录':
            skip_toc_title = True
            continue
        if skip_toc_title:
            # 目录后到第一个标题前的空段跳过
            if not text and not rids:
                continue
            skip_toc_title = False

        if is_page_break_only(p):
            continue

        # 抽取图片
        img_lines = []
        for rid in rids:
            part = rels.get(rid)
            if part is None:
                continue
            basename = os.path.basename(part.partname)
            with open(os.path.join(img_dir, basename), 'wb') as f:
                f.write(part.blob)
            img_lines.append(f'![](images/{basename})')
            img_count += 1

        if not text and not img_lines:
            continue

        # 封面主标题：前几个非空段中的大号加粗
        if not title_done and text and not img_lines:
            max_size = 0
            for r in p.runs:
                if r.font.size:
                    max_size = max(max_size, r.font.size.pt)
            if max_size >= 18:
                md.append(f'# {text}')
                title_done = True
                continue

        if style.startswith('Heading 1'):
            md.append(f'## {text}')
        elif style.startswith('Heading 2'):
            md.append(f'### {text}')
        elif 'List Bullet' in style:
            md.append(f'- {styled_text(p) or text}')
        elif text.startswith('——'):
            md.append(f'> {text}')
        elif re.match(r'^图\s*\d+', text):
            md.append(f'*{text}*')
        else:
            md.append(styled_text(p) or text)

        for line in img_lines:
            md.append(line)
        md.append('')

    content = '\n'.join(md)
    content = re.sub(r'\n{3,}', '\n\n', content).strip() + '\n'
    header = ('<!-- 由 src/docx_to_markdown.py 从 report/ 下的 Word 报告转换；'
              '数据与结论以 Word/PDF 定稿为准。 -->\n\n')
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(header + content)
    print(f'wrote {dst}; images={img_count}; chars={len(content)}')


if __name__ == '__main__':
    main()
