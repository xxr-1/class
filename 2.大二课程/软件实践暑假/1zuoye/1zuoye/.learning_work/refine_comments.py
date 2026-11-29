"""细化首轮注释中的变量含义。"""
from pathlib import Path
root=Path(__file__).resolve().parent.parent
meaning={
 'downloaded':'已下载字节数从 0 开始累计。', 'downloaded +':'将本次收到的字节数加到累计下载量中；len(chunk) 是本块字节长度。',
 'percent':'用已下载字节数除以总字节数，再乘 100，得到进度百分比。',
 'n_after':'记录整行去重后的行数，与去重前比较可知删了几行。', 'n_neg':'布尔值求和时 True 按 1、False 按 0 计算，因此得到负值记录条数。',
 'sector_desc.columns':'依次把统计表的列名改成中文；名称顺序必须与 agg 中统计函数顺序一致。',
 'monthly':'按部门字典顺序排列宽表各列，确保堆叠层、颜色和图例顺序一致。',
 'handles':'手工创建红色和蓝色矩形作为图例符号，说明中国城市与其他城市。',
 'labels':'逐部门查中文名称；字典 get(k,k) 表示没有译名时保留原英文。',
 'cont_sector':'按既定部门顺序选择交叉表列，供右侧堆叠柱图使用。',
 'monthly_avg':'按同样部门顺序排列月均值表，使所有图的顺序一致。',
 'top_country':'前面已从小到大排序，tail(10) 取末尾最大的十个国家样本合计。',
 'p2019':'筛选 2019 年，以月份作为索引，再取排放列形成 Series，便于同月对齐。',
 'p2020':'筛选 2020 年，同样用月份索引；与 2019 相减时 pandas 会按月份标签匹配。',
 'change':'同比=(2020同月－2019同月)/2019同月×100；reindex 补齐 1—12 月标签，缺月仍为缺失值。',
 'sect_pivot.columns':'为部门列加 share_ 前缀，表明这些列是比例，而不是排放绝对数值。',
 'y19':'筛选当前城市 2019 年的所有部门日记录并求和，作为增长率基期。',
 'y24':'同理求当前城市 2024 年累计排放，与基期比较。',
 'feat["growth"]':'对每一个城市索引调用 growth 函数，把得到的增长比例写成新特征列。',
 'feat':'调用 build_features，得到每城一行、9 项数值特征的 DataFrame。',
 'X':'values 提取纯数值二维数组，去掉行列标签后传给机器学习库；行顺序仍与 feat 相同。',
 'K_range':'range(2,9) 依次给出 2 至 8，不包含 9，表示待评估的聚类数。',
 'lines1, labels1':'获取左侧纵轴曲线对象和图例文字。', 'lines2, labels2':'获取右侧纵轴曲线对象和图例文字，随后与左侧合成一个图例。',
 'feat["cluster"]':'把每城的簇编号写回特征表；这是模型输出，不是输入特征。',
 'palette':'为 0—3 四个簇指定固定颜色，散点图与雷达图共用。',
 'sub':'用布尔条件选择当前簇的所有城市，只画这一组散点。',
 'prof':'按既定部门顺序排列簇级占比；该占比先汇总排放再相除，因此大排放城市权重更大。',
 'values':'loc[cl] 按簇标签取一行占比，再转成普通列表以便追加闭合点。',
 'ax':'取第 i 张极坐标子图，接下来在这张图上画当前簇。',
 'members':'筛选当前簇后将城市行索引转成 Python 列表，方便打印成员名。',
 'df_global':'执行下载检查和清洗，接收后续分析共同使用的 DataFrame。',
 'city_total, sector_share':'元组解包：接收统计函数返回的城市总量和部门百分比，避免绘图时重复计算。',
 'widths':'未指定列宽时，每列默认 2400 twip；列表乘法生成与列数相同的宽度项。',
 'xml':'先放入表格起始标签和样式属性，再逐行追加单元格。',
 'w, h0':'元组解包取得 PNG 的像素宽高，后续只用比例确定文档显示尺寸。',
 'width, height':'读取 PNG 像素宽高；与文档中的英寸显示宽度不是同一单位。',
 'out':'先写入关系表 XML 根标签，稍后追加每张图片的路径映射。',
 'rels':'建立关系表字符串列表，将样式文件和图片文件接到正文引用上。',
 'ROOT_RELS':'ZIP 根关系文件指向 word/document.xml，让 Word 找到正文入口。',
 'CONTENT_TYPES':'声明压缩包内 XML、PNG、关系文件的类型，供 Word 正确识别。',
 'captions':'按图 1 至图 12 列出固定题注；顺序需要与图片列表一一对应。',
 'names':'按预期顺序列出 12 张图片名；后续从 outputs 目录中寻找它们。',
 'image_names':'选择 8 张已有分析图片用于调研报告，这里的顺序就是插图顺序。',
 'drawing':'三引号保存一整段图片 XML 模板，f 字符串把关系编号和显示尺寸填进去。',
 'refs':'保存写死的参考文献文字；程序只排版，不会上网检索或验证文献。',
}
for filename in ['analysis.py','generate_team_report_docx.py','generate_research_report_docx.py']:
    p=root/filename
    s=p.read_text(encoding='utf-8')
    for key,value in meaning.items():
        s=s.replace(f'准备或更新 {key}，供后续步骤使用。',value)
    lines=s.splitlines(keepends=True)
    for i,line in enumerate(lines[:-1]):
        nxt=lines[i+1].strip()
        replacement=None
        if '准备或更新 colors' in line:
            replacement='列表推导式按数据顺序生成每个元素的颜色：条件选择红蓝或红绿，字典查找用于部门配色。'
        if '调用该函数完成对应处理' in line:
            if 'makedirs' in nxt: replacement='创建所需目录；exist_ok=True 表示目录已存在时正常继续。'
            elif 'set_major_locator' in nxt: replacement='将日期横轴主刻度设为每年一个刻度。'
            elif 'set_major_formatter' in nxt: replacement='将日期刻度显示成四位年份，例如 2020。'
            elif 'colorbar' in nxt: replacement='为热力图添加颜色刻度条，说明颜色对应的对数排放值。'
            elif 'suptitle' in nxt: replacement='为整组雷达子图添加总标题；y 调整标题高度。'
            else:
                func=nxt.split('(')[0]
                replacement={'main':'进入本脚本的主流程。','ensure_data_file':'先检查并准备原始 CSV；已有非空本地文件时不会下载。','cluster_analysis':'执行城市特征构造、KMeans 聚类和 PCA 展示，并保存聚类产出。','time_series_forecast':'执行月度分解与 SARIMA 预测，并保存预测表和图。'}.get(func)
                if func.startswith('viz_'): replacement=f'调用 {func}，使用前面准备的数据生成对应 PNG 图表。'
        if replacement:
            indent=line[:len(line)-len(line.lstrip())]
            lines[i]=indent+'# 【初学者】'+replacement+'\n'
    p.write_text(''.join(lines),encoding='utf-8')
