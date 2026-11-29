"""保留用户现有报告内容，按课程要求调整正文与图表格式。"""
from pathlib import Path
import shutil, json, re
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT.parent.parent/'全球城市碳排放数据分析/调研报告部分/调研报告-徐新锐.docx'
WORK=ROOT/'.learning_work/format_check'
WORK.mkdir(exist_ok=True)
BACKUP=WORK/'调研报告-徐新锐_格式调整前.docx'
if not BACKUP.exists():shutil.copy2(SOURCE,BACKUP)
doc=Document(BACKUP)
before=[]
for p in doc.paragraphs:
    if p.text:
        before.append({'text':p.text[:45],'style':p.style.name,'line':str(p.paragraph_format.line_spacing),'indent':str(p.paragraph_format.first_line_indent),'runs':[{'font':r.font.name,'size':r.font.size.pt if r.font.size else None,'rpr':r._r.rPr.xml if r._r.rPr is not None else ''} for r in p.runs[:2]]})
(WORK/'before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')

def font(run,size=12,chinese='宋体',bold=False):
    run.font.name='Times New Roman';run.font.size=Pt(size)
    run.font.bold=bold;run.font.italic=False;run.font.color.rgb=RGBColor(0,0,0)
    pr=run._r.get_or_add_rPr();rf=pr.get_or_add_rFonts()
    for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
        rf.attrib.pop(qn('w:'+key),None)
    for key,value in [('ascii','Times New Roman'),('hAnsi','Times New Roman'),('eastAsia',chinese),('cs','Times New Roman')]:rf.set(qn('w:'+key),value)
    sz=pr.find(qn('w:szCs'))
    if sz is None:sz=OxmlElement('w:szCs');pr.append(sz)
    sz.set(qn('w:val'),str(int(size*2)))

def para(p,indent=True,line=20):
    f=p.paragraph_format;f.line_spacing=Pt(line);f.line_spacing_rule=WD_LINE_SPACING.EXACTLY
    f.space_before=Pt(0);f.space_after=Pt(0)
    f.keep_with_next=False;f.keep_together=False;f.widow_control=True
    f.first_line_indent=Pt(24 if indent else 0)
    pr=p._p.get_or_add_pPr();ind=pr.find(qn('w:ind'))
    if ind is None:ind=OxmlElement('w:ind');pr.append(ind)
    for key in ['hanging','hangingChars','leftChars','rightChars']:
        ind.attrib.pop(qn('w:'+key),None)
    ind.set(qn('w:firstLineChars'),'200' if indent else '0')
    snap=pr.find(qn('w:snapToGrid'))
    if snap is None:snap=OxmlElement('w:snapToGrid');pr.append(snap)
    snap.set(qn('w:val'),'0')

# 为原有四张表补充上方题注，并使题注与表格同页。
table_names=['原始数据字段及处理方式','城市聚类九维特征的计算口径','四个簇的成员及部门结构','工程主要模块与输出文件']
for i,(table,name) in enumerate(zip(doc.tables,table_names),1):
    previous=table._tbl.getprevious()
    if previous is not None and previous.tag==qn('w:p') and ''.join(previous.itertext()).startswith('表'):
        p=Paragraph(previous,table._parent)
    else:
        el=OxmlElement('w:p');table._tbl.addprevious(el);p=Paragraph(el,table._parent)
    p.text=f'表{i} {name}';p.style=doc.styles['Caption']

insertions={
    '原始文件保存在 data 目录':'原始记录字段及处理方式见表1。',
    'build_features() 将明细数据整理':'九维特征的计算方式与解释口径见表2。',
    '现有聚类结果中，簇 0':'各簇成员示例及工业占比见表3。',
    'analysis.py 是分析入口':'主要函数入口与输出文件见表4。',
    '聚类完成后，PCA(':'图2展示了四个簇在前两个主成分方向上的分布。',
    'get_forecast(steps=12)':'图3同时展示历史观测、未来点预测和模型区间。',
}
for p in doc.paragraphs:
    for prefix,sentence in insertions.items():
        if p.text.startswith(prefix) and sentence not in p.text:p.add_run(sentence)

for p in doc.paragraphs:
    if p._p.xpath('.//w:drawing'):
        para(p,False);p.paragraph_format.line_spacing=1.0
        p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.SINGLE
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
        p.paragraph_format.space_before=Pt(5);p.paragraph_format.space_after=Pt(5)
        continue
    text=p.text.strip()
    is_caption=bool(re.match(r'^[图表]\s*\d+\s',text))
    is_heading=p.style.name.startswith('Heading') or p.style.name=='Title'
    para(p,not(is_caption or is_heading or text.startswith(('姓名：','课程：'))))
    if is_caption:
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next=text.startswith('表')
        p.paragraph_format.keep_together=True
        p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(4)
        for r in p.runs:font(r,10.5)
    elif is_heading:
        size=16 if p.style.name=='Title' else 14 if p.style.name=='Heading 1' else 12
        p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(8);p.paragraph_format.space_after=Pt(4)
        if p.style.name=='Title':p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:font(r,size,'黑体',True)
    else:
        for r in p.runs:font(r)

for table in doc.tables:
    for ri,row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                para(p,False)
                for r in p.runs:font(r,12,bold=ri==0)

# 清除旧样式中残留的字体定义，防止后续编辑继承微软雅黑。
for name in ['Normal','Caption','Body Text']:
    if name in doc.styles:
        s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(10.5 if name=='Caption' else 12)
        s._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'宋体')
        s.paragraph_format.line_spacing=Pt(20)

# 用连贯正文自然分页，避免增大字号后出现大块空白或空页。
for p in doc.paragraphs:
    p.paragraph_format.page_break_before=False
    if p.text.strip()=='参考文献':p.paragraph_format.page_break_before=True
for sec in doc.sections:
    for grid in sec._sectPr.findall(qn('w:docGrid')):sec._sectPr.remove(grid)

OUT=ROOT/'调研报告-徐新锐_格式核对版.docx'
doc.save(OUT)

# 对最终 OOXML 做硬性要求检查。
check=Document(OUT);errors=[];body_count=0;captions=[]
for p in check.paragraphs:
    t=p.text.strip()
    if p._p.xpath('.//w:drawing'):
        assert p.paragraph_format.line_spacing_rule==WD_LINE_SPACING.SINGLE
        assert p._p.xpath('.//wp:inline') and not p._p.xpath('.//wp:anchor')
        continue
    if not t:continue
    cap=bool(re.match(r'^[图表]\s*\d+\s',t))
    if p.style.name.startswith('Heading') or p.style.name=='Title':continue
    for r in p.runs:
        if not r.text:continue
        assert r.font.size.pt==(10.5 if cap else 12),(t,r.font.size)
        assert r._r.rPr.rFonts.get(qn('w:eastAsia'))=='宋体'
        assert r._r.rPr.rFonts.get(qn('w:ascii'))=='Times New Roman'
    assert p.paragraph_format.line_spacing==Pt(20)
    if cap:
        assert p.alignment==WD_ALIGN_PARAGRAPH.CENTER;captions.append(t)
    elif not t.startswith(('姓名：','课程：')):
        assert p._p.pPr.find(qn('w:ind')).get(qn('w:firstLineChars'))=='200';body_count+=1
assert len(check.inline_shapes)==3 and len(check.tables)==4
assert len(captions)==7,captions
for i,t in enumerate(check.tables,1):
    prev=t._tbl.getprevious();assert ''.join(prev.xpath('.//w:t/text()')).startswith(f'表{i} ')
texts=[p.text for p in check.paragraphs if not re.match(r'^[图表]\d+\s',p.text)]
for prefix,n in [('图',3),('表',4)]:
    for i in range(1,n+1):assert any(re.search(rf'{prefix}\s*{i}(?!\d)',t) for t in texts),(prefix,i)
report={'body_paragraphs_checked':body_count,'inline_images':3,'figure_captions':3,'table_captions':4,'font':'宋体 / Times New Roman','body_points':12,'line_points':20,'indent_chars':2,'all_assertions_passed':True}
(WORK/'format_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
