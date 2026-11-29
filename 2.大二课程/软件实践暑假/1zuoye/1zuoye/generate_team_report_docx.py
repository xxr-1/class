# -*- coding: utf-8 -*-
"""生成杭州电子科技大学《软件开发实践1》团队大作业报告 docx。

不依赖 python-docx，使用 Python 标准库生成 Office Open XML 文档。
"""

# 【初学者】推迟类型注解求值；str | None 表示字符串或 None，不是实际的数据转换。
from __future__ import annotations

# 【初学者】标准库 html 用于转义 XML 中的特殊文字字符。
import html
# 【初学者】标准库 struct 按给定二进制格式从 PNG 文件头解出宽和高。
import struct
# 【初学者】标准库 zipfile 创建压缩包；DOCX 本质上就是包含 XML 与图片的 ZIP 包。
import zipfile
# 【初学者】标准库 Path 将路径当对象处理；路径对象之间的 / 表示拼接目录，不是数值除法。
from pathlib import Path

# 【阅读路线】先看最底部 main，再看 build_body，最后看 p/table/img 等排版助手。
# DOCX 是 ZIP 容器：word/document.xml 是正文，word/styles.xml 是样式，
# word/_rels/document.xml.rels 是图片关系表，word/media/ 存真正的 PNG。
# 三引号内的 <w:p> 是 XML 段落标签，<w:r> 是同一格式的文字片段，<w:t> 是文本。
# <w:tbl>/<w:tr>/<w:tc> 分别是表格/行/单元格；w:pPr 与 w:rPr 是段落/文字属性。
# XML 尺寸中 dxa 使用 twip：1440 twip=1 英寸；字号 w:sz 以半磅计，24 即 12 磅。
# rIdImg1 是关系编号，必须同时出现在正文图片引用与图片关系表中。
# 本脚本不计算报告中的统计数字，也不核实库版本、成员分工或 AI 使用经历；正文需按实际情况核对。


# 【初学者】以脚本所在目录为根目录，因此从别的工作目录启动也能找到数据。
BASE_DIR = Path(__file__).resolve().parent
# 【初学者】拼出分析产出目录；图像、CSV 和统计文本都放在这里。
OUT_DIR = BASE_DIR / "outputs"
# 【初学者】指定生成的 Word 文件位置；以写入模式生成会覆盖同名文件。
DOCX_PATH = BASE_DIR / "软件开发实践1_团队大作业报告_全球城市碳排放数据分析及可视化.docx"


# 【初学者】将正文中的 &、<、> 转成 XML 转义形式，避免文字被 Word 当成标签。quote=False 不转义引号，不能通用于任意属性内容。
def esc(s: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return html.escape(s, quote=False)


# 【初学者】只读 PNG 前 24 字节得到宽高，不解码整张图。非 PNG 返回默认尺寸，属于回退值，并非真正检测到的尺寸。
def png_size(path: Path) -> tuple[int, int]:
    # 【初学者】使用上下文管理器操作文件；无论正常结束或报错，都会关闭文件。
    with path.open("rb") as f:
        # 【初学者】以字节形式读 PNG 文件头的前 24 字节，包含签名和宽高字段。
        data = f.read(24)
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
        return 1200, 700
    # 【初学者】>II 表示按大端顺序读取两个无符号 32 位整数；PNG 第 16—23 字节存宽高。
    return struct.unpack(">II", data[16:24])


# 【初学者】把一段文字包装成 Word 段落 XML；style 为样式，align 为对齐方式，bold 为加粗，indent 控制首行缩进。返回字符串，不立即写文件。
def p(text: str = "", style: str | None = None, align: str | None = None, bold: bool = False, indent: bool = True) -> str:
    # 【初学者】收集段落属性的 XML 小片段；列表拼好后 join 合成一段字符串。
    ppr = []
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if style:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if align:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        ppr.append(f'<w:jc w:val="{align}"/>')
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if text and indent and not style and not align:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        ppr.append('<w:ind w:firstLineChars="200"/>')
    # 【初学者】有段落属性才包上 w:pPr 标签，否则使用空字符串。
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    # 【初学者】条件表达式：bold 为 True 时插入 w:b 加粗标签，否则不添加文字属性。
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f"<w:p>{ppr_xml}<w:r>{rpr}<w:t>{esc(text)}</w:t></w:r></w:p>"


# 【初学者】复用 p 函数，指定 Heading1 或 Heading2 样式，生成标题段落；这是封装，避免重复写 XML。
def h(text: str, level: int = 1) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return p(text, style=f"Heading{level}", indent=False)


# 【初学者】返回 Word 分页符，让之后的正文从新的一页开始；不是 Python 的换行字符。
def br() -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


# 【初学者】复用段落函数生成居中图表题注；题注编号由调用处提供，并非自动编号域。
def caption(text: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return p(text, style="Caption", align="center", indent=False)


# 【初学者】输入二维列表，外层每项是一行、内层每项是单元格；循环生成表格 XML，首行加底色，widths 控制列宽。
def table(rows: list[list[str]], widths: list[int] | None = None) -> str:
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if widths is None:
        # 【初学者】未指定列宽时，每列默认 2400 twip；列表乘法生成与列数相同的宽度项。
        widths = [2400] * len(rows[0])
    # 【初学者】先放入表格起始标签和样式属性，再逐行追加单元格。
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/><w:tblLook w:val="04A0"/></w:tblPr>']
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for r, row in enumerate(rows):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        xml.append("<w:tr>")
        # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
        for i, cell in enumerate(row):
            # 【初学者】表头行 r==0 添加浅色底纹，其他行使用空字符串。
            shade = '<w:shd w:fill="D9EAF7"/>' if r == 0 else ""
            # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[min(i, len(widths)-1)]}" w:type="dxa"/>{shade}</w:tcPr>{p(cell, indent=False)}</w:tc>')
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        xml.append("</w:tr>")
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    xml.append("</w:tbl>")
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return "".join(xml)


# 【初学者】读取图像宽高，按固定宽度等比例计算高度，生成图片引用与题注。图片二进制稍后由 main 放入 ZIP。
def img(rid: str, image_id: int, path: Path, cap: str, max_width_inch: float = 5.9) -> str:
    # 【初学者】元组解包取得 PNG 的像素宽高，后续只用比例确定文档显示尺寸。
    w, h0 = png_size(path)
    # 【初学者】将显示宽度从英寸换算为 Word 的 EMU 单位；1 英寸=914400 EMU。
    cx = int(max_width_inch * 914400)
    # 【初学者】高度按原图高宽比计算，避免拉伸变形。
    cy = int(cx * h0 / w)
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f'''
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:drawing>
<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{image_id}" name="Picture {image_id}" descr="{esc(cap)}"/><wp:cNvGraphicFramePr/>
<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{image_id}" name="{esc(path.name)}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>
</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>{caption(cap)}'''


# 【初学者】返回 Word 样式 XML，规定正文、标题、题注、表格的字体字号与间距；这些标签属于 XML，不是 Python 语法。
def styles() -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="SimSun" w:hAnsi="Times New Roman"/><w:sz w:val="24"/></w:rPr><w:pPr><w:spacing w:line="400" w:lineRule="exact" w:after="120"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Times New Roman" w:eastAsia="SimHei"/><w:sz w:val="32"/></w:rPr><w:pPr><w:jc w:val="center"/><w:spacing w:line="400" w:lineRule="exact" w:after="240"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Times New Roman" w:eastAsia="SimHei"/><w:sz w:val="28"/></w:rPr><w:pPr><w:spacing w:before="240" w:after="120" w:line="400" w:lineRule="exact"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Times New Roman" w:eastAsia="SimHei"/><w:sz w:val="24"/></w:rPr><w:pPr><w:spacing w:before="180" w:after="80" w:line="400" w:lineRule="exact"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="Caption"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="SimSun"/><w:sz w:val="21"/></w:rPr><w:pPr><w:jc w:val="center"/><w:spacing w:line="240" w:lineRule="auto" w:after="120"/></w:pPr></w:style>
<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4"/><w:left w:val="single" w:sz="4"/><w:bottom w:val="single" w:sz="4"/><w:right w:val="single" w:sz="4"/><w:insideH w:val="single" w:sz="4"/><w:insideV w:val="single" w:sz="4"/></w:tblBorders></w:tblPr></w:style>
</w:styles>'''


# 【初学者】把拼好的正文放进 Word 文档根标签，并添加 A4 页面大小、页边距等节属性。
def document(body: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="851" w:footer="992" w:gutter="0"/></w:sectPr></w:body></w:document>'''


# 【初学者】生成关系表，将 rIdImg1 等编号映射到 media/image1.png，并登记样式文件位置。
def rels(image_files: list[Path]) -> str:
    # 【初学者】先写入关系表 XML 根标签，稍后追加每张图片的路径映射。
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    out.append('<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>')
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for i, _ in enumerate(image_files, 1):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        out.append(f'<Relationship Id="rIdImg{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image{i}.png"/>')
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    out.append('</Relationships>')
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return ''.join(out)


# 【初学者】ZIP 根关系文件指向 word/document.xml，让 Word 找到正文入口。
ROOT_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
# 【初学者】声明压缩包内 XML、PNG、关系文件的类型，供 Word 正确识别。
CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'''


# 【初学者】按章节顺序拼接现成文字、表格和图片 XML。报告数值大多是写死的文字，不会读取 CSV 自动更新，也不会运行分析。
def build_body(image_files: list[Path]) -> str:
    # 【初学者】创建空列表 b: list[str]，稍后用 append 逐项收集结果。
    b: list[str] = []
    # 封面
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("杭州电子科技大学", align="center", bold=True, indent=False), p("Hangzhou Dianzi University", align="center", bold=True, indent=False)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("", indent=False), p("《软件开发实践1》", align="center", bold=True, indent=False), p("大作业报告", align="center", bold=True, indent=False), p("", indent=False)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("项目名称：全球城市碳排放数据分析及可视化", align="center", indent=False)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("团队成员：学号 姓名（组长）", align="center", indent=False), p("          学号 姓名", align="center", indent=False), p("          学号 姓名", align="center", indent=False)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("完成时间：2026年9月", align="center", indent=False), br()]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("全球城市碳排放数据分析及可视化", style="Title", indent=False)]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("1 团队成员组成及分工")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表1 团队成员组成及任务分工"), table([
        ["学号", "姓名", "详细任务分工", "工作量占比"],
        ["学号", "姓名（组长）", "总体方案设计；项目框架搭建；Carbon Monitor Cities 数据接口与本地缓存逻辑设计；统筹报告与答辩材料。", "40%"],
        ["学号", "姓名", "数据清洗与描述性统计实现；城市、国家、大洲字段补全；年度汇总表和统计文本输出。", "30%"],
        ["学号", "姓名", "可视化图表、KMeans聚类、PCA降维、SARIMA预测实验；结果分析与文档整理。", "30%"],
    ], [1600, 1600, 5600, 1400])]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("说明：因当前未提供真实团队成员信息，表1中“学号、姓名”位置保留为可替换内容，正式提交前需替换为实际成员信息，且组长放在第一行。")]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("2 项目开发环境")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表2 项目开发及运行环境"), table([
        ["类别", "内容"],
        ["开发工具", "Visual Studio Code；Windows PowerShell；Python 命令行环境"],
        ["开发语言", "Python 3.13.5"],
        ["主要开发库", "pandas 2.3.3、numpy 2.3.5、matplotlib 3.10.7、scikit-learn 1.9.0、statsmodels 0.15.0"],
        ["Coding Agent工具", "Cline（AI编码辅助工具，用于辅助代码检查、报告生成与文档整理）"],
        ["运行方式", "在项目根目录执行：py analysis.py"],
    ], [2600, 6800])]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("本项目采用Python数据分析技术栈实现。程序启动后首先检查本地 data/carbon_cities_raw.csv 是否存在，若不存在则通过 Carbon Monitor Cities 官方接口自动下载数据；若已存在则直接复用本地数据，以减少网络请求和重复计算。")]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("3 数据说明")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("本项目使用 Carbon Monitor Cities 全球城市碳排放数据集，数据来源为 https://cities.carbonmonitor.org/，论文来源为 Huo D. 等人在 Scientific Data 发表的 Carbon Monitor Cities 研究。当前项目实际处理的数据规模为45个城市、5个排放部门、约2769天逐日记录，总计623025条样本。时间范围为2019-01-01至2026-07-31。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表3 数据字段说明"), table([
        ["字段", "含义", "处理方式"],
        ["date", "日期，原始格式为DD/MM/YYYY", "解析为datetime，并衍生year、month、year_month"],
        ["city", "城市名称", "映射补充国家和大洲"],
        ["sector", "排放部门", "包括Power、Industry、Residential、Ground Transport、Aviation"],
        ["value", "CO2排放量，单位KtCO2/day", "转换为数值型，删除负值异常记录"],
        ["country/continent", "国家/大洲", "根据城市映射表补充"],
    ], [1900, 3900, 3700])]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("4 需求分析")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("项目需求可以概括为“数据获取—数据处理—统计分析—可视化展示—数据挖掘—预测输出”的完整流程。系统需要支持自动化运行，用户只需在根目录执行 py analysis.py，即可完成全部分析并在 outputs 目录下获得图表、统计文本和CSV结果文件。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表4 功能需求模块"), table([
        ["模块", "功能需求", "输出结果"],
        ["数据获取模块", "检测本地数据并在需要时自动下载", "carbon_cities_raw.csv"],
        ["数据清洗模块", "删除冗余列、解析日期、去重、剔除负值、补充维度", "清洗后的DataFrame"],
        ["统计分析模块", "计算总体、部门、城市年度排放统计", "描述性统计.txt、年度汇总CSV"],
        ["可视化模块", "生成趋势、排名、结构、季节性、热力图等图表", "fig1至fig7等PNG图"],
        ["聚类分析模块", "构建9维城市特征，使用KMeans聚类并PCA展示", "聚类结果.csv、聚类评估指标.csv、聚类图"],
        ["预测模块", "使用SARIMA预测未来12个月排放", "未来12个月预测结果.csv、预测图"],
    ], [2100, 4800, 2800])]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("5 系统设计和实现")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("5.1 系统总体设计", 2)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("系统采用单脚本流水线式结构，核心脚本为 analysis.py。主函数 main() 按顺序调用 load_and_clean、descriptive_stats、多个可视化函数、cluster_analysis 和 time_series_forecast，实现从数据读取到最终结果输出的一键式处理。项目目录清晰，data目录存放原始数据，outputs目录存放所有分析结果，README.md提供安装说明和使用说明。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表5 核心函数与作用"), table([
        ["函数", "作用"],
        ["ensure_data_file()", "检查原始数据文件，必要时从官方接口下载"],
        ["load_and_clean()", "执行数据读取、日期解析、去重、异常值处理和维度补充"],
        ["descriptive_stats()", "计算总体、部门、城市维度统计并输出汇总文件"],
        ["viz_global_trend()等", "生成12张可视化图表"],
        ["build_features()", "构造用于聚类的9维城市排放特征"],
        ["cluster_analysis()", "KMeans聚类、PCA降维、轮廓系数评估"],
        ["time_series_forecast()", "季节分解和SARIMA未来12个月预测"],
    ], [3000, 6500])]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("5.2 数据处理过程", 2)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("数据处理首先删除原始数据中可能存在的 Unnamed: 4 冗余列；随后将 date 字段按 %d/%m/%Y 格式解析为日期类型；再将 value 字段转换为数值型并删除无法转换的记录；通过 drop_duplicates 删除重复行；将小于0的排放量视为异常值并剔除；最后根据城市名称映射国家和大洲，并衍生年份、月份和年月字段，为后续统计、绘图和建模提供基础。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("5.3 数据挖掘算法设计", 2)]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("聚类分析采用KMeans算法。项目为每个城市构造9维特征：累计排放总量、日均排放、日均标准差、五个部门排放占比以及2024年相对于2019年的排放增长率。由于不同特征量纲差异较大，先使用 StandardScaler 标准化，再对K=2至8分别计算簇内平方和和轮廓系数。最终选择K=4进行聚类，并使用PCA降维到二维空间进行可视化。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("时间序列预测采用 SARIMA(1,1,1)(1,1,1,12) 模型。该模型在ARIMA基础上引入季节项，适合处理具有年度周期波动的月度碳排放序列。程序先将逐日数据按year_month汇总为月度总排放，再进行季节分解，最后预测2026年8月至2027年7月未来12个月排放，并输出预测均值及95%置信区间。")]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("6 结果分析")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("项目运行后共生成描述性统计文本、城市年度汇总、部门年度汇总、聚类结果、聚类评估指标、未来12个月预测结果以及12张可视化图表。结果与需求分析中的各模块相互对应，能够从总量、结构、空间差异、时间变化、聚类类型和未来趋势等角度解释全球城市碳排放特征。")]
    # 【初学者】按图 1 至图 12 列出固定题注；顺序需要与图片列表一一对应。
    captions = [
        "图1 全球45城市月度碳排放趋势", "图2 城市累计排放TOP15排名", "图3 全球部门构成与各洲部门构成", "图4 各部门季节性排放特征",
        "图5 国家对比与中国城市趋势", "图6 2020年疫情冲击同比变化", "图7 城市年度排放热力图", "图8 KMeans聚类数选择评估",
        "图9 KMeans聚类PCA二维展示", "图10 各聚类簇部门排放结构剖面", "图11 全球月度排放时间序列分解", "图12 SARIMA未来12个月预测结果",
    ]
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for i, im in enumerate(image_files, 1):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        b += [img(f"rIdImg{i}", i, im, captions[i-1])]
        # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
        if i == 3:
            # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
            b += [p("如图1至图3所示，全球城市排放总量具有明显时间波动，工业和电力部门主导总体排放结构。描述性统计结果显示，工业部门占比约52.11%，电力占19.56%，居民占15.44%，地面交通占10.43%，航空占2.46%。城市排名中，上海累计排放约402.07万KtCO2，显著高于其他城市。")]
        # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
        if i == 8:
            # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
            b += [p("如图4至图8所示，居民部门存在冬季供暖高峰，航空在暑期相对活跃；2020年4—6月受疫情影响排放同比下降明显，交通和航空部门受冲击更大。聚类评估中，K值变化对应的簇内平方和持续降低，轮廓系数用于辅助判断聚类效果，最终选择K=4以兼顾解释性和可视化效果。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("聚类结果将45个城市划分为四类：簇0为工业主导型，包含北京、成都、重庆、杭州、济南、南京、青岛、奥斯陆等；簇1为综合型中等城市，包含阿姆斯特丹、曼谷、波哥大、墨尔本、悉尼等；簇2为超大规模城市，上海单独成簇；簇3为大型综合型，包含纽约、伦敦、东京、巴黎、首尔等。轮廓系数不是分类准确率，而是无监督聚类内部评价指标，项目输出的K=4轮廓系数约为0.2349，说明数据在高维结构上具有一定可分性，但仍存在城市特征连续过渡。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("预测结果显示，2026年8月至2027年7月月度排放预测值约在18.96万至24.66万KtCO2之间，2027年1月预测值最高，约24.66万KtCO2/月。SARIMA模型给出了95%置信区间，能够体现预测不确定性。该结果可作为城市碳排放趋势研判和后续模型优化的基础。")]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("7 AI辅助过程")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("本项目在文档整理和代码检查阶段使用了Cline作为AI辅助工具。AI主要用于帮助梳理项目结构、提取README和analysis.py中的关键信息、根据课程模板生成团队报告初稿、将已有统计结果和图表组织成规范文档。核心数据处理、可视化、聚类和预测流程仍依据项目代码与人工确认的运行结果进行整理。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [caption("表6 AI辅助过程示例"), table([
        ["阶段", "Prompt示例", "人工优化说明"],
        ["需求理解", "根据当前代码项目和课程模板生成团队大作业报告", "人工确认项目名称、课程名称、学校模板和章节结构"],
        ["内容生成", "结合README、analysis.py和outputs结果撰写开发环境、数据说明、需求分析", "核对实际库版本、样本量、输出文件和算法参数"],
        ["结果分析", "将图表和聚类预测结果写入报告并配说明", "人工判断图表顺序、补充无监督指标解释和项目不足"],
        ["文档生成", "生成docx版本报告", "人工可继续替换团队成员学号姓名并微调格式"],
    ], [1700, 4200, 3600])]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("AI生成内容与最终成果之间的差异主要体现在：最终报告以项目真实输出为准，保留了可替换的团队成员信息；对算法评价指标进行了人工化解释，避免将聚类轮廓系数误写为分类准确率；同时加入了课程模板要求的表序、图序、开发环境和AI辅助过程说明。")]

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [h("8 总结")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("本项目完成了全球城市碳排放数据的自动获取、清洗、统计、可视化、聚类和预测分析，形成了较完整的数据分析实践闭环。项目创新点主要包括：第一，将城市、国家、大洲和部门维度融合，能够多角度观察城市碳排放差异；第二，引入KMeans和PCA识别城市排放类型，使分析从简单统计提升到数据挖掘层面；第三，使用SARIMA模型进行未来12个月预测，使项目具有一定预测预警能力；第四，所有结果自动保存到outputs目录，便于报告撰写、答辩展示和后续复现实验。")]
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    b += [p("项目仍有改进空间：一是可以开发交互式Web界面或仪表盘，提高用户操作体验；二是可以增加人口、GDP、气候、能源结构等外部变量，提高聚类解释能力；三是可以尝试Prophet、XGBoost、LSTM或Transformer等模型，与SARIMA进行预测精度对比；四是可以加入单元测试和命令行参数，使项目更加工程化。总体来看，本项目较好地体现了软件开发实践中数据处理、算法实现、结果展示和文档整理的综合能力。")]
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return ''.join(b)


# 【初学者】程序入口：按既定顺序组织各函数调用，把输入转换为最终输出。
def main() -> None:
    # 【初学者】按预期顺序列出 12 张图片名；后续从 outputs 目录中寻找它们。
    names = [
        "fig1_全球排放趋势.png", "fig2_城市排放排名.png", "fig3_部门构成.png", "fig4_季节性分析.png",
        "fig5_国家对比.png", "fig6_疫情冲击.png", "fig7_城市热力图.png", "fig8_肘部法则.png",
        "fig9_聚类PCA.png", "fig10_聚类剖面.png", "fig11_序列分解.png", "fig12_时间序列预测.png",
    ]
    # 【初学者】只选择实际存在的图片；会静默跳过缺图，团队报告中间缺图还可能造成题注错位。
    image_files = [OUT_DIR / n for n in names if (OUT_DIR / n).exists()]
    # 【初学者】生成整篇报告正文 XML；只使用现成文字与已有图片，不调用分析模型。
    body = build_body(image_files)
    # 【初学者】以 w 模式新建或覆盖 DOCX 压缩包，ZIP_DEFLATED 启用压缩；with 结束时自动关闭。
    with zipfile.ZipFile(DOCX_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("_rels/.rels", ROOT_RELS)
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/document.xml", document(body))
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/styles.xml", styles())
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/_rels/document.xml.rels", rels(image_files))
        # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
        for i, f in enumerate(image_files, 1):
            # 【初学者】把现有 PNG 文件复制进 DOCX 的 word/media 目录，名称要与关系表一致。
            z.write(f, f"word/media/image{i}.png")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"已生成：{DOCX_PATH}")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"嵌入图片：{len(image_files)} 张")


# 【初学者】直接运行此文件时才执行 main；被 import 时只定义函数及执行顶部配置。
if __name__ == "__main__":
    # 【初学者】进入本脚本的主流程。
    main()
