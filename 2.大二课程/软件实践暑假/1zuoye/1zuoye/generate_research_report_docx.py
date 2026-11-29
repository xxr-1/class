# -*- coding: utf-8 -*-
"""生成《全球城市碳排放监测与智能分析技术发展趋势及产业应用现状调研实践报告》docx。

说明：本脚本不依赖 python-docx，使用 Python 标准库直接生成 Office Open XML 格式文档。
"""

# 【初学者】推迟类型注解求值；str | None 表示字符串或 None，不是实际的数据转换。
from __future__ import annotations

# 【初学者】标准库 html 用于转义 XML 中的特殊文字字符。
import html
# 【初学者】标准库 os 管理目录、文件路径与文件替换；不需要 pip 安装。
import os
# 【初学者】标准库 struct 按给定二进制格式从 PNG 文件头解出宽和高。
import struct
# 【初学者】标准库 zipfile 创建压缩包；DOCX 本质上就是包含 XML 与图片的 ZIP 包。
import zipfile
# 【初学者】标准库 datetime 用于生成报告的当前日期；不是数据集的时间范围。
from datetime import datetime
# 【初学者】标准库 Path 将路径当对象处理；路径对象之间的 / 表示拼接目录，不是数值除法。
from pathlib import Path

# 【阅读路线】main 选择已有图像→build_body 拼写好的正文→各助手生成 XML→zipfile 打包。
# DOCX 内的 document.xml 管正文、styles.xml 管样式、rels 管图片编号到文件的映射。
# <w:p>/<w:r>/<w:t> 分别表示段落/同格式文字片段/实际文本；不是 Python 的比较表达式。
# <w:tbl>/<w:tr>/<w:tc> 是表格/行/单元格；xmlns 声明标签所属的 XML 命名空间。
# 三引号中的 XML 模板整体是字符串，不要在字符串内部插入 Python 的 # 注释。
# 此脚本不进行网络调研，也不读取统计 CSV 自动填数字；调研文字和数值均来自代码中的固定内容。


# 【初学者】以脚本所在目录为根目录，因此从别的工作目录启动也能找到数据。
BASE_DIR = Path(__file__).resolve().parent
# 【初学者】拼出分析产出目录；图像、CSV 和统计文本都放在这里。
OUT_DIR = BASE_DIR / "outputs"
# 【初学者】指定生成的 Word 文件位置；以写入模式生成会覆盖同名文件。
DOCX_PATH = BASE_DIR / "全球城市碳排放监测与智能分析技术调研实践报告.docx"


# 【初学者】将正文中的 &、<、> 转成 XML 转义形式，避免文字被 Word 当成标签。quote=False 不转义引号，不能通用于任意属性内容。
def esc(text: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return html.escape(text, quote=False)


# 【初学者】只读 PNG 前 24 字节得到宽高，不解码整张图。非 PNG 返回默认尺寸，属于回退值，并非真正检测到的尺寸。
def png_size(path: Path) -> tuple[int, int]:
    # 【初学者】使用上下文管理器操作文件；无论正常结束或报错，都会关闭文件。
    with path.open("rb") as f:
        # 【初学者】以字节形式读 PNG 文件头的前 24 字节，包含签名和宽高字段。
        sig = f.read(24)
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if sig[:8] != b"\x89PNG\r\n\x1a\n":
        # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
        return 1200, 700
    # 【初学者】>II 表示按大端顺序读取两个无符号 32 位整数；PNG 第 16—23 字节存宽高。
    width, height = struct.unpack(">II", sig[16:24])
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return width, height


# 【初学者】把文本转换为 Word 段落 XML；先拼段落属性，再拼文字属性，最后组合正文。所有段落最后才写入 DOCX。
def paragraph(text: str = "", style: str | None = None, align: str | None = None, bold: bool = False) -> str:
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
    # 【初学者】条件表达式：bold 为 True 时插入 w:b 加粗标签，否则不添加文字属性。
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    # 保留中文段落缩进：标题/居中段落不缩进，正文首行缩进两字符。
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if not style and align is None and text:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        ppr.append('<w:ind w:firstLineChars="200"/>')
    # 【初学者】有段落属性才包上 w:pPr 标签，否则使用空字符串。
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f"<w:p>{ppr_xml}<w:r>{rpr}<w:t>{esc(text)}</w:t></w:r></w:p>"


# 【初学者】复用 paragraph 生成指定级别的标题；level=1 是一级标题，level=2 是二级标题。
def heading(text: str, level: int = 1) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return paragraph(text, style=f"Heading{level}")


# 【初学者】使用关系编号 rid 引用图片；按原图比例计算 Word 显示尺寸，再拼接题注。
def image_paragraph(rid: str, image_id: int, path: Path, caption: str, max_width_inch: float = 5.8) -> str:
    # 【初学者】读取 PNG 像素宽高；与文档中的英寸显示宽度不是同一单位。
    width, height = png_size(path)
    # 【初学者】将显示宽度从英寸换算为 Word 的 EMU 单位；1 英寸=914400 EMU。
    cx = int(max_width_inch * 914400)
    # 【初学者】高度按原图高宽比计算，避免拉伸变形。
    cy = int(cx * height / width)
    # 【初学者】三引号保存一整段图片 XML 模板，f 字符串把关系编号和显示尺寸填进去。
    drawing = f'''
<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing>
<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>
<wp:docPr id="{image_id}" name="Picture {image_id}" descr="{esc(caption)}"/><wp:cNvGraphicFramePr/>
<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:nvPicPr><pic:cNvPr id="{image_id}" name="{esc(path.name)}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic>
</wp:inline></w:drawing></w:r></w:p>
'''
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return drawing + paragraph(caption, align="center")


# 【初学者】生成带圆点文字和悬挂缩进的段落；当前正文没有调用此辅助函数。
def bullet(text: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f'<w:p><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:r><w:t>{esc("• " + text)}</w:t></w:r></w:p>'


# 【初学者】把二维文字列表变成 Word 表格 XML；依次拼接表、行、单元格标签。这里只排版，不计算表内数据。
def make_table(rows: list[list[str]]) -> str:
    # 【初学者】先放入表格起始标签和样式属性，再逐行追加单元格。
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/><w:tblLook w:val="04A0"/></w:tblPr>']
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for row in rows:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        xml.append("<w:tr>")
        # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
        for cell in row:
            # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="2400" w:type="dxa"/></w:tcPr>{paragraph(cell)}</w:tc>')
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        xml.append("</w:tr>")
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    xml.append("</w:tbl>")
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return "".join(xml)


# 【初学者】集中定义 Word 正文、标题和表格外观，正文通过样式名引用它；不用逐个段落重复设置字体。
def styles_xml() -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:eastAsia="Microsoft YaHei" w:hAnsi="Microsoft YaHei"/><w:sz w:val="24"/></w:rPr><w:pPr><w:spacing w:line="360" w:lineRule="auto" w:after="120"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="36"/></w:rPr><w:pPr><w:jc w:val="center"/><w:spacing w:after="240"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="32"/></w:rPr><w:pPr><w:spacing w:before="360" w:after="180"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:qFormat/><w:rPr><w:b/><w:rFonts w:ascii="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="28"/></w:rPr><w:pPr><w:spacing w:before="240" w:after="120"/></w:pPr></w:style>
<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4"/><w:left w:val="single" w:sz="4"/><w:bottom w:val="single" w:sz="4"/><w:right w:val="single" w:sz="4"/><w:insideH w:val="single" w:sz="4"/><w:insideV w:val="single" w:sz="4"/></w:tblBorders></w:tblPr></w:style>
</w:styles>'''


# 【初学者】将正文 XML 包装为完整 word/document.xml，设置页面大小和页边距。
def document_xml(body: str) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="851" w:footer="992" w:gutter="0"/></w:sectPr></w:body>
</w:document>'''


# 【初学者】连接正文图片引用和 ZIP 中的图片文件；编号与 main 写图片时的编号必须一致。
def rels_xml(image_files: list[Path]) -> str:
    # 【初学者】建立关系表字符串列表，将样式文件和图片文件接到正文引用上。
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    rels.append('<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>')
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for i, _ in enumerate(image_files, start=1):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        rels.append(f'<Relationship Id="rIdImg{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image{i}.png"/>')
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    rels.append('</Relationships>')
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return "".join(rels)


# 【初学者】声明 ZIP 中 XML、关系文件、PNG 的格式类型；image_count 参数当前未被使用。
def content_types_xml(image_count: int) -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''


# 【初学者】告诉 Word 整个压缩包的主文档位于 word/document.xml。
def root_rels_xml() -> str:
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''


# 【初学者】按章节顺序拼接现成文字、表格和图片 XML。报告数值大多是写死的文字，不会读取 CSV 自动更新，也不会运行分析。
def build_body(image_files: list[Path]) -> str:
    # 【初学者】创建空列表 parts: list[str]，稍后用 append 逐项收集结果。
    parts: list[str] = []
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("全球城市碳排放监测与智能分析技术发展趋势及产业应用现状调研实践报告", style="Title"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("——结合 Carbon Monitor Cities 数据分析与可视化项目实践", align="center"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph(f"生成日期：{datetime.now().strftime('%Y年%m月%d日')}", align="center"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("课程/项目实践课题：全球城市碳排放数据分析及可视化", align="center"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("摘  要", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("在全球气候治理和我国“双碳”战略持续推进的背景下，城市已成为能源消费、产业活动与交通出行最集中的空间单元，也是碳减排治理的关键场景。本报告结合本人项目实践课题“全球城市碳排放数据分析及可视化”，基于 Carbon Monitor Cities 全球城市近实时碳排放数据，围绕城市碳排放监测、数据清洗、统计分析、可视化展示、机器学习聚类与时间序列预测等技术路线，调研相关领域的前沿技术发展趋势与产业应用现状。项目覆盖全球45个主要城市、5类排放部门和2019—2026年逐日记录，共约62.3万条数据。实践结果表明，工业、电力、居民生活和交通出行共同构成城市碳排放的主体，其中工业部门占比最高，上海、东京、北京、重庆、洛杉矶等城市累计排放位居前列；2020年疫情期间，交通与航空部门受到显著冲击；KMeans聚类能够识别工业主导型、综合型中等城市、超大规模城市和大型综合型城市等不同排放结构；SARIMA模型可对未来12个月全球城市月度排放进行趋势预测。通过本次调研与实践，我更加深刻认识到数字技术服务国家绿色低碳转型的重要价值，也进一步增强了投身生态文明建设、服务中国式现代化的使命感、责任心和民族自豪感。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("关键词：城市碳排放；双碳战略；Carbon Monitor Cities；数据可视化；机器学习；时间序列预测"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("一、调研背景与实践意义", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("气候变化是当今世界面临的重大挑战之一。随着城市化和工业化发展，城市在创造经济价值、提升居民生活水平的同时，也承载了大量能源消耗和温室气体排放。国际能源署和相关研究普遍指出，城市地区与能源活动、建筑运行、交通运输和产业生产密切相关，是实现碳达峰、碳中和目标必须重点关注的治理单元。我国明确提出2030年前实现碳达峰、2060年前实现碳中和，这不仅是对国际社会的庄严承诺，也是推动经济结构优化、能源体系变革和高质量发展的重要战略选择。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("传统碳核算往往依赖年度统计报表和行业排放因子，具有时效性不足、空间粒度较粗、难以及时反映突发事件影响等问题。近年来，卫星遥感、物联网传感器、能源大数据、人工智能和统计建模技术不断发展，使城市碳排放监测从“事后核算”逐步走向“近实时感知、智能分析和预测预警”。本项目选择 Carbon Monitor Cities 数据作为实践对象，目的在于通过真实开放数据完成从数据获取、清洗、统计、可视化到建模预测的完整流程，理解数字化技术如何支撑城市低碳治理。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("二、项目数据来源与技术路线", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("本项目数据来源于 Carbon Monitor Cities 平台。该数据集提供全球多个城市逐日二氧化碳排放估计，覆盖电力、工业、居民、地面交通和航空五个部门。当前项目代码实际处理45个城市、约2769天、总计623025条记录，时间范围为2019年1月1日至2026年7月31日。项目采用 Python 技术栈，主要依赖 pandas、numpy、matplotlib、scikit-learn 与 statsmodels。整体流程包括：自动检查并下载原始CSV数据；删除冗余字段、解析日期、去除负值和重复记录；补充国家、大洲、年份、月份等维度；生成描述性统计、年度汇总和多张可视化图表；构建城市排放特征进行KMeans聚类；最后使用SARIMA模型预测未来12个月全球城市月度排放。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(make_table([
        ["环节", "采用技术", "实践作用"],
        ["数据获取", "Carbon Monitor Cities API、本地CSV缓存", "保障数据来源明确，避免重复下载"],
        ["数据清洗", "pandas日期解析、去重、异常值检查", "提升数据质量与可分析性"],
        ["可视化", "matplotlib折线图、堆叠图、热力图、雷达图", "直观展示趋势、结构和城市差异"],
        ["聚类分析", "StandardScaler、KMeans、PCA、轮廓系数", "识别不同排放类型城市"],
        ["趋势预测", "SARIMA季节时间序列模型", "预测未来排放并给出不确定区间"],
    ]))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("三、相关领域前沿技术发展趋势", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("（一）近实时碳排放监测成为重要方向", 2))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("碳排放监测正从静态、低频、年度化统计向动态、高频、精细化监测演进。以 Carbon Monitor 为代表的研究框架将能源活动数据、交通强度、工业生产指数、航空航班数据和统计模型结合起来，可以较快估计不同国家、城市和行业的碳排放变化。这类近实时监测技术能够及时反映疫情、能源危机、极端天气和政策调整对排放的影响，为政府部门制定动态减排政策提供依据。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("（二）多源数据融合提升碳核算精度", 2))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("未来碳监测不再依赖单一数据源，而是综合使用遥感卫星、地面监测站、企业能耗台账、电网负荷、交通轨迹、建筑能耗和产业链数据。多源数据融合能够缓解单一统计口径滞后或缺失的问题，并通过交叉验证提升可信度。对于城市管理者而言，只有获得更细空间尺度和更高时间分辨率的数据，才能识别重点区域、重点行业和重点时段，从而实现精准治理。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("（三）人工智能推动碳排放识别、预测与决策优化", 2))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("人工智能在碳排放领域的应用主要体现在模式识别、异常检测、预测预警和决策优化等方面。机器学习聚类可将城市划分为不同排放类型，帮助政策制定者避免“一刀切”；时间序列模型、深度学习模型和因果推断方法可以预测未来排放趋势并评估政策效果；强化学习和优化算法则可用于能源调度、交通组织和工业生产优化。随着大模型技术发展，碳管理平台还可能具备自动生成碳盘查报告、解释排放变化原因、辅助制定减排路线图等能力。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("（四）碳数据产品向平台化、标准化和可信化发展", 2))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("产业应用中，企业和政府不仅需要一次性碳核算报告，更需要持续运行的碳管理平台。未来的发展趋势包括：统一数据标准和核算边界，建设城市级碳排放数字底座；引入区块链、可信计算等技术提升碳数据不可篡改性和可追溯性；将碳核算结果与碳交易、绿色金融、ESG披露和节能改造项目连接，形成数据驱动的低碳产业生态。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("四、产业应用现状分析", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("从产业层面看，碳排放监测与管理已经从科研探索进入规模化应用阶段。政府部门正在建设城市碳排放监测平台、生态环境智慧监管平台和能源大数据中心，用于支撑碳达峰方案编制、重点行业监管和区域协同减排。电力、钢铁、水泥、化工、交通、建筑等高排放行业对碳核算、节能诊断和碳资产管理需求快速增长。金融机构也越来越关注企业碳排放数据，将其作为绿色信贷、绿色债券和ESG评价的重要依据。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("我国在新能源装机、特高压输电、数字电网、智能制造和新能源汽车等领域具有明显产业优势，为城市低碳转型提供了坚实基础。以新能源汽车、轨道交通、光伏和储能产业为例，中国企业已在全球产业链中占据重要位置。将这些产业优势与碳排放智能监测平台结合，可以形成从数据感知、减排诊断到技术改造和碳资产运营的闭环。作为新时代大学生，在项目实践中学习数据分析和人工智能技术，不仅是完成课程任务，更是在为国家绿色低碳发展积累能力。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("五、项目实践结果与分析", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("项目输出的描述性统计显示，数据集共有623025条记录，覆盖45个城市、23个国家和6个大洲，日均排放均值为30.754 KtCO2/day，最大单日部门排放达到1668.120 KtCO2/day。五类部门中，工业累计排放约998.49万 KtCO2，占全球部门排放的52.11%；电力占19.56%；居民占15.44%；地面交通占10.43%；航空占2.46%。这说明工业和能源系统仍是城市减排的主战场，但居民生活、交通出行和航空恢复也不可忽视。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("城市差异十分显著。2019—2026年累计排放最高的城市为上海，达到约402.07万 KtCO2；东京、北京、重庆、洛杉矶、纽约、南京、芝加哥、首尔和成都也位居前列。低排放城市包括尼斯、斯德哥尔摩、马赛、里昂、奥斯陆等。城市间排放规模差异与人口规模、产业结构、能源结构、交通方式和城市功能密切相关。"))
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for idx, img in enumerate(image_files[:4], start=1):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        parts.append(image_paragraph(f"rIdImg{idx}", idx, img, f"图{idx}  {img.stem}"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("从可视化结果看，全球45城月度排放具有较明显季节性特征，居民部门在冬季供暖期上升，航空部门在暑期高峰更明显。2020年疫情冲击期间，全球城市排放在4—6月出现显著同比下降，交通和航空受到的影响尤为突出。这一现象说明城市碳排放与社会经济活动强度高度相关，也说明高频碳监测能够捕捉传统年度统计难以及时呈现的短期冲击。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("聚类分析方面，项目构建了总排放、日均排放、日均标准差、五个部门占比、2024年相对2019年增长率等9维特征，并使用KMeans对45个城市进行聚类。结果识别出四类城市：第一类为工业主导型，包括北京、成都、重庆、杭州、济南、南京、青岛、奥斯陆等；第二类为综合型中等城市，包括阿姆斯特丹、曼谷、波哥大、墨尔本、悉尼等；第三类为超大规模城市，上海单独成簇，体现其排放规模和工业占比的特殊性；第四类为大型综合型，包括纽约、伦敦、东京、巴黎、首尔等城市，整体规模较大且居民、交通占比相对更高。"))
    # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
    for j, img in enumerate(image_files[4:], start=5):
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        parts.append(image_paragraph(f"rIdImg{j}", j, img, f"图{j}  {img.stem}"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("时间序列预测方面，项目对2019年1月至2026年7月的全球城市月度总排放建立SARIMA(1,1,1)(1,1,1,12)模型，并预测2026年8月至2027年7月的排放。预测均值大致处于18.96万至24.66万 KtCO2/月之间，2027年1月预测值最高，约24.66万 KtCO2/月；2027年5月预测值较低，约18.96万 KtCO2/月。预测结果与历史季节波动相一致，95%置信区间随预测期延长而扩大，体现了模型对未来不确定性的表达。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("六、存在问题与改进方向", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("虽然本项目完成了完整的数据分析闭环，但仍存在改进空间。第一，数据来源主要依赖公开估计数据，未来可结合各城市官方统计、能源消费数据和遥感观测进行交叉验证。第二，当前聚类特征较为基础，可进一步引入人口、GDP、产业结构、能源结构、气候条件和政策变量，提高解释能力。第三，预测模型采用传统SARIMA，适合解释季节性，但对突发政策、能源价格波动和极端天气响应有限，后续可尝试 Prophet、XGBoost、LSTM、Transformer 等模型，并进行模型对比。第四，项目可进一步开发交互式仪表盘，使结果更适合政府、企业和公众使用。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("七、实践体会、使命担当与民族自豪感", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("通过本次调研与项目实践，我认识到数据分析不是孤立的编程训练，而是能够服务国家战略和社会发展的重要工具。我国提出“双碳”目标，体现了负责任大国主动参与全球气候治理的担当，也为青年学生提供了广阔的学习和奋斗方向。面对复杂的气候变化问题，我们既要看到我国仍处于发展转型阶段、产业和能源结构调整任务艰巨，也要看到中国在新能源、数字经济、智能制造和绿色基础设施建设方面取得的巨大成就。"))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("作为学生，我在项目中使用Python完成数据清洗、可视化、聚类和预测，虽然技术上还比较基础，但已经能够体会到数字技术在绿色治理中的现实价值。未来无论从事软件开发、数据分析还是行业应用工作，都应当把个人专业学习与国家需求结合起来，在真实问题中锻炼能力，在服务社会中实现价值。我为祖国在生态文明建设和绿色产业发展中取得的成就感到自豪，也更加明确了继续学习人工智能、大数据和低碳技术的责任。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("八、结论", 1))
    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(paragraph("城市碳排放监测与智能分析是应对气候变化、推动绿色低碳发展的重要技术方向。本报告结合项目实践，对全球城市碳排放数据进行了分析，并调研了近实时监测、多源数据融合、人工智能预测和碳管理平台化等前沿趋势。实践结果证明，开放数据与机器学习方法能够有效揭示城市排放的总量差异、结构特征、季节波动、疫情冲击和未来趋势。面向未来，应进一步提升数据质量、模型精度和应用场景融合度，推动碳监测技术服务政府治理、产业升级和公众低碳行动。"))

    # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
    parts.append(heading("参考文献", 1))
    # 【初学者】保存写死的参考文献文字；程序只排版，不会上网检索或验证文献。
    refs = [
        "[1] Huo D., Huang X., Dou X., et al. Carbon Monitor Cities: near-real-time daily estimates of CO2 emissions from 1500 cities worldwide[J]. Scientific Data, 2022, 9: 533.",
        "[2] Carbon Monitor Cities. Global city-level near-real-time CO2 emissions dataset[EB/OL]. https://cities.carbonmonitor.org/.",
        "[3] IPCC. Climate Change 2023: Synthesis Report[R]. Intergovernmental Panel on Climate Change, 2023.",
        "[4] International Energy Agency. CO2 Emissions in 2023[R]. IEA, 2024.",
        "[5] 国家发展改革委等. 关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的意见[Z]. 2021.",
        "[6] 国务院. 2030年前碳达峰行动方案[Z]. 2021.",
        "[7] Friedlingstein P., O'Sullivan M., Jones M. W., et al. Global Carbon Budget 2023[J]. Earth System Science Data, 2023.",
    ]
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for ref in refs:
        # 【初学者】把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。
        parts.append(paragraph(ref))
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return "".join(parts)


# 【初学者】程序入口：按既定顺序组织各函数调用，把输入转换为最终输出。
def main() -> None:
    # 【初学者】选择 8 张已有分析图片用于调研报告，这里的顺序就是插图顺序。
    image_names = [
        "fig1_全球排放趋势.png",
        "fig2_城市排放排名.png",
        "fig3_部门构成.png",
        "fig6_疫情冲击.png",
        "fig9_聚类PCA.png",
        "fig10_聚类剖面.png",
        "fig11_序列分解.png",
        "fig12_时间序列预测.png",
    ]
    # 【初学者】只选择实际存在的图片；会静默跳过缺图，团队报告中间缺图还可能造成题注错位。
    image_files = [OUT_DIR / name for name in image_names if (OUT_DIR / name).exists()]
    # 【初学者】生成整篇报告正文 XML；只使用现成文字与已有图片，不调用分析模型。
    body = build_body(image_files)

    # 【初学者】以 w 模式新建或覆盖 DOCX 压缩包，ZIP_DEFLATED 启用压缩；with 结束时自动关闭。
    with zipfile.ZipFile(DOCX_PATH, "w", compression=zipfile.ZIP_DEFLATED) as z:
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("[Content_Types].xml", content_types_xml(len(image_files)))
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("_rels/.rels", root_rels_xml())
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/document.xml", document_xml(body))
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/styles.xml", styles_xml())
        # 【初学者】把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。
        z.writestr("word/_rels/document.xml.rels", rels_xml(image_files))
        # 【初学者】依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。
        for i, img in enumerate(image_files, start=1):
            # 【初学者】把现有 PNG 文件复制进 DOCX 的 word/media 目录，名称要与关系表一致。
            z.write(img, f"word/media/image{i}.png")

    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"已生成：{DOCX_PATH}")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"嵌入图片：{len(image_files)} 张")


# 【初学者】直接运行此文件时才执行 main；被 import 时只定义函数及执行顶部配置。
if __name__ == "__main__":
    # 【初学者】进入本脚本的主流程。
    main()
