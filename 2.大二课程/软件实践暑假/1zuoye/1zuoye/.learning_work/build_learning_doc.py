"""将学习稿转成 Word；仅用于生成新增指南，不参与原工程分析。"""
from pathlib import Path
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
sec.left_margin, sec.right_margin = Cm(2), Cm(2)
for name, size in [('Normal',11), ('Title',21), ('Heading 1',16), ('Heading 2',12.5)]:
    style = doc.styles[name]
    style.font.name = 'SimSun' if name == 'Normal' else 'Microsoft YaHei'
    style.font.size = Pt(size)
    style.font.bold = name != 'Normal'
    style.font.color.rgb = RGBColor(0,0,0)
    style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'SimSun' if name == 'Normal' else 'Microsoft YaHei')
    style.paragraph_format.line_spacing = 1.25
    style.paragraph_format.space_after = Pt(7)
    if name.startswith('Heading'):
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(12)
doc.styles['Heading 1'].paragraph_format.page_break_before = False
# 去掉默认模板可能自带的标题横线，正文不继承任何装饰边框。
for element in list(doc.styles.element.iter(qn('w:pBdr'))):
    element.getparent().remove(element)
doc.core_properties.title = '全球城市碳排放工程理解与答辩指南'
doc.core_properties.subject = '面向 Python 初学者的工程实现讲解'
doc.core_properties.author = ''

# 正文内的长英文路径允许换行，防止表格宽度被撑开。
def runs(p, text):
    for i,part in enumerate(re.split(r'(`[^`]+`)',text)):
        if part.startswith('`') and part.endswith('`'):
            run=p.add_run(part[1:-1])
            run.font.name='Consolas'
        else:
            p.add_run(part)

def table(rows):
    t=doc.add_table(rows=0, cols=len(rows[0]))
    t.style='Table Grid'
    t.autofit=False
    widths = [4.6,6.2,6.2] if len(rows[0])==3 else [4.25]*len(rows[0])
    for col,width in zip(t.columns,widths): col.width=Cm(width)
    for n,row in enumerate(rows):
        cells=t.add_row().cells
        for cell,txt,width in zip(cells,row,widths):
            cell.width=Cm(width)
            p=cell.paragraphs[0]
            p.paragraph_format.space_after=Pt(4)
            p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.line_spacing=1.15
            p.paragraph_format.keep_with_next=n==0
            runs(p,txt)
            for run in p.runs:
                run.font.size=Pt(9)
                run.bold=n==0
            if n==0:
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'EEEEEE');cell._tc.get_or_add_tcPr().append(shade)
        trpr=t.rows[-1]._tr.get_or_add_trPr()
        no_split=OxmlElement('w:cantSplit');trpr.append(no_split)
        if n==0: trpr.append(OxmlElement('w:tblHeader'))
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

lines=(ROOT/'工程理解与答辩指南.md').read_text(encoding='utf-8').splitlines()
i=0
while i<len(lines):
    line=lines[i]
    if not line.strip():i+=1;continue
    if line.startswith('```'):
        content=[];i+=1
        while i<len(lines) and not lines[i].startswith('```'):
            content.append(lines[i]);i+=1
        for code_index, code_line in enumerate(content):
            p=doc.add_paragraph()
            p.paragraph_format.left_indent=Cm(.25)
            p.paragraph_format.space_after=Pt(2)
            p.paragraph_format.line_spacing=1.1
            p.paragraph_format.keep_with_next=code_index<len(content)-1
            p.paragraph_format.keep_together=True
            run=p.add_run(code_line)
            run.font.name='Consolas';run.font.size=Pt(9)
            run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Microsoft YaHei')
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'F4F4F4');p._p.get_or_add_pPr().append(shade)
        i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            cells=[c.strip() for c in lines[i].strip('|').split('|')]
            if not all(re.fullmatch(r'[-: ]+',c) for c in cells):rows.append(cells)
            i+=1
        table(rows);continue
    if line.startswith('### '):doc.add_heading(line[4:],2)
    elif line.startswith('## '):doc.add_heading(line[3:],1)
    elif line.startswith('# '):doc.add_paragraph(line[2:],'Title')
    else:runs(doc.add_paragraph(),line)
    i+=1

# 学习手册较长，页码方便对照定位。
footer=sec.footer.paragraphs[0]
footer.alignment=2
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
output=ROOT/'工程理解与答辩指南.docx'
doc.save(output)
print(output)
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables))
