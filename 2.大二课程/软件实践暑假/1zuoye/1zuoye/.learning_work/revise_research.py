from pathlib import Path
import shutil
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent.parent / '全球城市碳排放数据分析' / '调研报告部分'
WORK = ROOT / '.learning_work' / 'research_revision'
WORK.mkdir(exist_ok=True)
for name in ['全球城市碳排放调研报告.docx', '全球城市碳排放调研报告.md']:
    dest = WORK / ('修改前_' + name)
    if not dest.exists():
        shutil.copy2(SOURCE / name, dest)
old = Document(SOURCE / '全球城市碳排放调研报告.docx')
(WORK / 'original_text.txt').write_text('\n'.join(p.text for p in old.paragraphs), encoding='utf-8')
print('original:',len(old.paragraphs),'paragraphs;',len(old.inline_shapes),'images')

doc = Document(SOURCE / '全球城市碳排放调研报告.docx')
# 保留原报告的页面设置和样式，按当前代码重写内容。
for child in list(doc._element.body):
    if child.tag != qn('w:sectPr'):
        doc._element.body.remove(child)
for name in ['Normal', 'Title', 'Heading 1', 'Heading 2', 'Caption']:
    style = doc.styles[name]
    style.font.name = 'Microsoft YaHei'
    style._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), 'Microsoft YaHei')
    style.font.color.rgb = RGBColor(0,0,0)
doc.styles['Normal'].font.size = Pt(10.5)
doc.styles['Normal'].font.bold = False
doc.styles['Normal'].paragraph_format.line_spacing = 1.25
doc.styles['Normal'].paragraph_format.space_after = Pt(6)
for name, size in [('Title',20),('Heading 1',15),('Heading 2',12)]:
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].paragraph_format.keep_with_next = True
    doc.styles[name].paragraph_format.space_before = Pt(10)
    doc.styles[name].paragraph_format.space_after = Pt(6)
doc.styles['Caption'].font.size = Pt(9)
for sec in doc.sections:
    for grid in sec._sectPr.findall(qn('w:docGrid')):
        sec._sectPr.remove(grid)
    sec.page_width,sec.page_height=Cm(21),Cm(29.7)
    sec.top_margin,sec.bottom_margin=Cm(1.8),Cm(1.8)
    sec.left_margin,sec.right_margin=Cm(2.1),Cm(2.1)

md=(ROOT/'全球城市碳排放调研报告_修订版.md').read_text(encoding='utf-8')
lines=md.splitlines()
i=0
page_pending=False
while i<len(lines):
    line=lines[i].strip()
    if not line:
        i+=1;continue
    if line=='[[PAGE]]':
        page_pending=True
    elif line.startswith('# '):
        p=doc.add_paragraph(line[2:],'Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    elif line.startswith('## '):
        p=doc.add_heading(line[3:],1)
        if page_pending:p.paragraph_format.page_break_before=True;page_pending=False
    elif line.startswith('### '):
        doc.add_heading(line[4:],2)
    elif line.startswith('!['):
        caption, image=line[2:].split('](',1)
        path=ROOT/image[:-1]
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next=True
        shape=p.add_run().add_picture(str(path),width=Cm(15.8))
        # 竖向图按高度缩放，避免被推到下一页。
        if shape.height>Cm(10.2):
            shape.width=int(shape.width*Cm(10.2)/shape.height);shape.height=Cm(10.2)
        shape._inline.docPr.set('descr',caption)
        p=doc.add_paragraph(caption,'Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    elif line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
            if not all(set(c)<=set('-: ') for c in cells):rows.append(cells)
            i+=1
        table=doc.add_table(rows=0,cols=len(rows[0]));table.autofit=False
        widths={2:[4,12.8],3:[3.2,5.7,7.9],4:[2.4,4.8,4.8,4.8]}.get(len(rows[0]),[16.8/len(rows[0])]*len(rows[0]))
        if rows[0][0]=='簇':widths=[1.3,1.8,13.7]
        for col,w in zip(table.columns,widths):col.width=Cm(w)
        for ri,row in enumerate(rows):
            cells=table.add_row().cells
            for cell,txt,w in zip(cells,row,widths):
                cell.width=Cm(w);cell.text=txt
                tcpr=cell._tc.get_or_add_tcPr()
                margins=OxmlElement('w:tcMar')
                for side in ['top','left','bottom','right']:
                    el=OxmlElement('w:'+side);el.set(qn('w:w'),'85');el.set(qn('w:type'),'dxa');margins.append(el)
                tcpr.append(margins)
                borders=OxmlElement('w:tcBorders')
                for side in ['top','left','bottom','right']:
                    el=OxmlElement('w:'+side);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');borders.append(el)
                tcpr.append(borders)
                if ri==0:
                    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2');tcpr.append(shade)
                for p in cell.paragraphs:
                    p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1.1
                    for r in p.runs:r.font.size=Pt(9);r.bold=(ri==0)
            trpr=table.rows[-1]._tr.get_or_add_trPr()
            trpr.append(OxmlElement('w:cantSplit'))
            if ri==0:trpr.append(OxmlElement('w:tblHeader'))
        doc.add_paragraph().paragraph_format.space_after=Pt(0)
        continue
    else:
        doc.add_paragraph(line)
    i+=1
out=ROOT/'全球城市碳排放调研报告_修订版.docx'
doc.save(out)
print(out)
print('new:',len(doc.paragraphs),'paragraphs;',len(doc.tables),'tables;',len(doc.inline_shapes),'images')
