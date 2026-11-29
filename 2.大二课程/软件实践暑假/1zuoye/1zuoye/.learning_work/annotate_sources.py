"""一次性维护工具：只插入中文注释，并比较语法树证明可执行代码未改变。"""
import ast
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
BACKUP = ROOT / '.learning_work' / 'original_sources'
BACKUP.mkdir(exist_ok=True)

FUNCTIONS = {
 'ensure_data_file': '输入是全局文件路径；输出是磁盘上的原始 CSV。非空缓存直接复用，否则分块下载到临时文件，成功后替换正式文件。',
 'load_and_clean': '把 CSV 读成 pandas 二维表 DataFrame，依次清洗并添加列，最后 return 给主流程；清洗结果只在内存中，不另存清洗 CSV。',
 'descriptive_stats': '输入清洗后的表；输出统计文本和两张年度 CSV，并返回城市累计总量、部门占比两个 Series，供后续绘图复用。',
 'viz_global_trend': '先按年月和部门求和，得到每月每部门排放；再画堆叠面积图。这里的全球指本数据集的城市合计。',
 'viz_city_ranking': '输入已算好的城市累计总量；选择最大 15 个城市，横向条形图的长度代表累计排放。',
 'viz_sector_composition': '左图是全样本部门占比，右图把每个大洲的部门排放除以该洲合计；后者各行相加为 100%。',
 'viz_seasonality': '按月份数字和部门求均值，所有年份的一月合在一起。注意是城市部门逐日记录的均值，不是所有城市月总量。',
 'viz_country_compare': '按国家汇总样本城市，再单独筛选中国城市画月度趋势；不代表整个国家排放，图中中国城市数量为写死文字。',
 'viz_covid_impact': '把 2019 和 2020 同月总量对齐，计算（本期－上期）/上期×100%；同比图本身不能证明疫情是唯一原因。',
 'viz_heatmap': '每行一个城市、每列一年、颜色代表 log(1+累计排放)。2026 只有部分月份，不能直接与完整年份比较。',
 'build_features': '将几十万条记录压缩为每城一行的 9 列特征；不是将每条原始记录都拿去聚类。',
 'growth': '内层函数读取外层 df，计算一个城市 2024 相对 2019 的增长比例；0.1 代表增长 10%，不是年均增长率。',
 'cluster_analysis': '城市特征→标准化→比较 K→固定 K=4 聚类→PCA 二维展示→雷达图与结果 CSV。PCA 不参与前面的聚类。',
 'time_series_forecast': '先合计成按月排序的序列，再做季节分解和 SARIMA 拟合，输出未来 12 个月及区间；代码没有留出测试集评价预测误差。',
 'esc': '将正文中的 &、<、> 转成 XML 转义形式，避免文字被 Word 当成标签。quote=False 不转义引号，不能通用于任意属性内容。',
 'png_size': '只读 PNG 前 24 字节得到宽高，不解码整张图。非 PNG 返回默认尺寸，属于回退值，并非真正检测到的尺寸。',
 'p': '把一段文字包装成 Word 段落 XML；style 为样式，align 为对齐方式，bold 为加粗，indent 控制首行缩进。返回字符串，不立即写文件。',
 'paragraph': '把文本转换为 Word 段落 XML；先拼段落属性，再拼文字属性，最后组合正文。所有段落最后才写入 DOCX。',
 'h': '复用 p 函数，指定 Heading1 或 Heading2 样式，生成标题段落；这是封装，避免重复写 XML。',
 'heading': '复用 paragraph 生成指定级别的标题；level=1 是一级标题，level=2 是二级标题。',
 'br': '返回 Word 分页符，让之后的正文从新的一页开始；不是 Python 的换行字符。',
 'caption': '复用段落函数生成居中图表题注；题注编号由调用处提供，并非自动编号域。',
 'table': '输入二维列表，外层每项是一行、内层每项是单元格；循环生成表格 XML，首行加底色，widths 控制列宽。',
 'make_table': '把二维文字列表变成 Word 表格 XML；依次拼接表、行、单元格标签。这里只排版，不计算表内数据。',
 'img': '读取图像宽高，按固定宽度等比例计算高度，生成图片引用与题注。图片二进制稍后由 main 放入 ZIP。',
 'image_paragraph': '使用关系编号 rid 引用图片；按原图比例计算 Word 显示尺寸，再拼接题注。',
 'bullet': '生成带圆点文字和悬挂缩进的段落；当前正文没有调用此辅助函数。',
 'styles': '返回 Word 样式 XML，规定正文、标题、题注、表格的字体字号与间距；这些标签属于 XML，不是 Python 语法。',
 'styles_xml': '集中定义 Word 正文、标题和表格外观，正文通过样式名引用它；不用逐个段落重复设置字体。',
 'document': '把拼好的正文放进 Word 文档根标签，并添加 A4 页面大小、页边距等节属性。',
 'document_xml': '将正文 XML 包装为完整 word/document.xml，设置页面大小和页边距。',
 'rels': '生成关系表，将 rIdImg1 等编号映射到 media/image1.png，并登记样式文件位置。',
 'rels_xml': '连接正文图片引用和 ZIP 中的图片文件；编号与 main 写图片时的编号必须一致。',
 'content_types_xml': '声明 ZIP 中 XML、关系文件、PNG 的格式类型；image_count 参数当前未被使用。',
 'root_rels_xml': '告诉 Word 整个压缩包的主文档位于 word/document.xml。',
 'build_body': '按章节顺序拼接现成文字、表格和图片 XML。报告数值大多是写死的文字，不会读取 CSV 自动更新，也不会运行分析。',
}
IMPORTS = {
 'os': '标准库 os 管理目录、文件路径与文件替换；不需要 pip 安装。',
 'tempfile': '标准库 tempfile 安全创建不重名的下载临时文件。',
 'urllib.request': '标准库 urllib.request 发送 HTTP 请求并读取下载内容。',
 'typing': 'Any 是类型提示，表示此处不限制对象类型；不会自动转换数据。',
 'numpy': 'NumPy 提供数组和数学运算；np 是简写，用于对数变换、缺失值、雷达图角度。',
 'pandas': 'pandas 负责读 CSV、清洗和分组汇总；pd 是别名，DataFrame 类似有行列标签的 Excel 表。',
 'matplotlib': 'matplotlib 是绘图库；先选后台再导入 pyplot，适合批量保存图像。',
 'matplotlib.pyplot': 'pyplot 简写 plt，用于创建画布、坐标轴、设置外观和关闭图像。',
 'matplotlib.dates': 'dates 简写 mdates，将日期转成绘图坐标并控制年份刻度。',
 'sklearn.preprocessing': 'StandardScaler 按列做标准化，使数量级不同的特征可以比较距离。',
 'sklearn.cluster': 'KMeans 把相似城市分成若干簇；训练时没有预先标好的类别。',
 'sklearn.decomposition': 'PCA 把 9 维特征压缩成 2 维便于画图，会丢失部分信息。',
 'sklearn.metrics': 'silhouette_score 计算轮廓系数，评价簇内紧密和簇间分离程度，不是准确率。',
 'statsmodels.tsa.seasonal': 'seasonal_decompose 将时间序列拆成趋势、季节项、残差供观察。',
 'statsmodels.tsa.statespace.sarimax': 'SARIMAX 提供季节时间序列模型；本项目不传外部变量，所以按 SARIMA 使用。',
 '__future__': '推迟类型注解求值；str | None 表示字符串或 None，不是实际的数据转换。',
 'html': '标准库 html 用于转义 XML 中的特殊文字字符。',
 'struct': '标准库 struct 按给定二进制格式从 PNG 文件头解出宽和高。',
 'zipfile': '标准库 zipfile 创建压缩包；DOCX 本质上就是包含 XML 与图片的 ZIP 包。',
 'pathlib': '标准库 Path 将路径当对象处理；路径对象之间的 / 表示拼接目录，不是数值除法。',
 'datetime': '标准库 datetime 用于生成报告的当前日期；不是数据集的时间范围。',
}

# 从具体方法到通用方法依次匹配，注释说明输入如何转为输出。
RULES = [
 ('daily_avg=', '这里 mean 的对象是该城市的所有部门逐日记录，并未先按日期合并部门；变量名 daily_avg 容易被误解。'),
 ('daily_std=', 'std 也是城市部门逐日记录的标准差，同时混合了部门间与日期间的差异。'),
 ('matplotlib.use', 'Agg 是不弹出窗口的绘图后台；图片通过 savefig 保存。'),
 ('BASE_DIR =', '以脚本所在目录为根目录，因此从别的工作目录启动也能找到数据。'),
 ('DATA_DIR =', '拼出原始数据目录的绝对路径。'), ('OUT_DIR =', '拼出分析产出目录；图像、CSV 和统计文本都放在这里。'),
 ('RAW_CSV =', '原始 CSV 的完整路径；CSV 是逗号分隔的纯文本表格。'), ('DATA_URL =', '仅本地原始文件不存在或为空时使用该下载地址。'),
 ('DOCX_PATH =', '指定生成的 Word 文件位置；以写入模式生成会覆盖同名文件。'),
 ('SECTOR_ZH =', '字典把原始英文部门名映射成中文；键用于查找，值用于展示。'),
 ('SECTOR_COLORS =', '为每种部门固定十六进制颜色，保证不同图中同一部门颜色一致。'),
 ('CITY_INFO =', '手工维护城市→国家和大洲的映射；不是自动地理识别服务。'),
 ('mkstemp', '返回文件描述符 fd 和临时路径 tmp_path；先下载临时文件，避免半成品冒充完整缓存。'),
 ('os.close(fd)', '关闭 mkstemp 已打开的文件描述符，后面通过 open 重新管理该文件。'),
 ('urlopen', 'with 自动关闭网络响应和文件；wb 表示按二进制写，timeout 是请求超时秒数。'),
 ('Content-Length', '尝试取得服务器声明的文件字节数；未提供时按 0 处理，跳过百分比显示。'),
 ('response.read', '每次读取 1024×1024 字节即 1 MiB，循环分块写盘。'),
 ('os.replace', '下载结束后将临时文件替换为正式 CSV；原代码只检查非空，未验证内容格式或完整字节数。'),
 ('os.remove', '发生异常时清理本次下载的临时文件。'),
 ('pd.read_csv', '把磁盘 CSV 读成二维 DataFrame；此后 df 的修改发生在内存中。'),
 ('drop(columns=', '删除指定冗余列；errors="ignore" 表示没有这列也不报错，并非遍历检测所有空列。'),
 ('pd.to_datetime', '按日/月/年解析日期；errors="coerce" 把无效日期变为 NaT，后面再删除这些行。'),
 ('pd.to_numeric', '把数字字符串转换为数值；无法转换的内容变为 NaN。'),
 ('.dropna', '删除指定列缺失的整行记录；未对其他列统一做缺失填补。'),
 ('n_before =', '这里已经做过日期和数值清洗，因此不是原始 CSV 刚读入时的行数。'),
 ('.drop_duplicates', '只删除整行完全相同的记录；同城同日同部门但数值不同的冲突记录不会被删除。'),
 ('neg_mask =', '逐行比较产生布尔 Series：负排放对应 True，其他对应 False。'),
 ('df[~neg_mask]', '~ 将 True/False 取反；用布尔条件筛选，只保留非负排放行。'),
 ('country_map:', '字典推导式逐城取元组第 0 项，形成城市→国家映射。'),
 ('continent_map:', '字典推导式逐城取元组第 1 项，形成城市→大洲映射。'),
 ('.map(country_map)', '将每个城市替换成国家名；查不到的城市填为“未知”。'),
 ('.map(continent_map)', '将城市映射为大洲名；新增城市需要更新 CITY_INFO。'),
 ('.dt.year', 'dt 访问日期组件，提取整数年份作为新列。'), ('.dt.month', '提取 1—12 的月份数字，不区分年份。'),
 ('.dt.to_period', '生成保留年份的月份期间，例如 2019-01，供月度汇总。'),
 ('.describe()', '一次计算 count、mean、std、最小值、四分位数、最大值；这里每个样本是一条城市部门日记录。'),
 ('.to_csv', '将表格保存为 CSV；utf-8-sig 带编码标记，方便 Excel 识别中文；index=False 表示不额外写行索引。'),
 ('.savefig', '保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。'),
 ('plt.close', '关闭当前画布释放内存，批量画图时避免积累。'),
 ('.tight_layout', '自动调整子图边距，减少标题与坐标标签互相遮挡。'),
 ('pd.crosstab', '按大洲和部门形成交叉表，单元格填排放量总和，不是记录条数。'),
 ('.pivot_table', '将长表变为每城一行、每部门一列的排放总量表。'),
 ('.div(', '按行标签对齐后除以该行总量，得到部门占比；axis=0 指除数按行索引对齐。'),
 ('.unstack()', 'groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。'),
 ('.groupby', '先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。'),
 ('np.log1p', '计算 ln(1+x)，压缩大城市与小城市的量级差；0 也能处理。'),
 ('StandardScaler()', '建立标准化对象，后续为每一列计算均值和标准差。'),
 ('scaler.fit_transform', 'fit 学习各列均值与标准差，transform 做 (x－均值)/标准差；结果为同形状数组。'),
 ('KMeans(', 'n_clusters 是簇数；random_state 固定随机种子；n_init=10 多次初始化后选择簇内平方和较小的结果。'),
 ('.fit_predict', '同时训练聚类模型并返回每座城市的簇编号；编号 0、1、2、3 不代表好坏次序。'),
 ('km.inertia_', '训练后的属性 inertia_ 是各样本到所属中心的平方距离总和；K 越大一般越小。'),
 ('silhouette_score(', '计算当前聚类的平均轮廓系数，范围约 -1 到 1；越大通常表示分组更清楚。'),
 ('K = 4', '最终 K 在这里手动固定为 4，没有自动挑轮廓系数最大的 K；现有指标文件中 K=2 反而更高。'),
 ('PCA(', '只保留 2 个主成分用于画散点图；聚类已经在完整标准化特征上完成。'),
 ('pca.fit_transform', '把每城 9 维标准化向量投影到 2 维，结果每行对应一座城市。'),
 ('X_pca[:,', '[:, 0] 取所有行第 1 列，[:, 1] 取第 2 列；写回特征表作为绘图坐标。'),
 ('.merge(', '按城市名将簇编号接回原始逐日记录，方便按簇重新汇总部门排放。'),
 ('np.linspace', '在一圈 0 到 2π 之间均匀安排部门角度；endpoint=False 避免起点重复。'),
 ('angles +=', '把第一个角度再放到结尾，雷达折线才能闭合。'),
 ('values +=', '同步重复第一个占比，与闭合后的角度数组保持相同长度。'),
 ('.set_ylim(0, 0.6)', '原图半径上限固定 60%；大于 60% 的部门占比会被裁切，答辩解读应以真实数值为准。'),
 ('.asfreq("MS")', '设置为每月月初一个点；缺月会产生 NaN，不会自动插值。'),
 ('seasonal_decompose', '加法分解满足观测≈趋势+季节+残差，period=12 指一年 12 个月；分解仅用于展示。'),
 ('model = SARIMAX', 'order=(p,d,q)，seasonal_order=(P,D,Q,s)；本项目普通和季节阶数均为 1，周期 s=12。'),
 ('model.fit', '根据历史月序列估计模型参数；disp=False 不显示迭代日志，不等于保证收敛或预测准确。'),
 ('.get_forecast', '从最后一个历史月份之后向前预测 12 步；一步对应一个月。'),
 ('.predicted_mean', '取得未来各月的点预测序列，带有未来月份索引。'),
 ('.conf_int()', '取得默认 95% 模型区间的上下界；这里针对未来预测，不保证实际一定落入区间。'),
 ('.iloc[:,', 'iloc 按位置取列：第 0 列为下界，第 1 列为上界；values 转成数组用于组装输出。'),
 ('struct.unpack', '>II 表示按大端顺序读取两个无符号 32 位整数；PNG 第 16—23 字节存宽高。'),
 ('.read(24)', '以字节形式读 PNG 文件头的前 24 字节，包含签名和宽高字段。'),
 ('cx =', '将显示宽度从英寸换算为 Word 的 EMU 单位；1 英寸=914400 EMU。'),
 ('cy =', '高度按原图高宽比计算，避免拉伸变形。'),
 ('ppr =', '收集段落属性的 XML 小片段；列表拼好后 join 合成一段字符串。'),
 ('ppr_xml =', '有段落属性才包上 w:pPr 标签，否则使用空字符串。'),
 ('rpr =', '条件表达式：bold 为 True 时插入 w:b 加粗标签，否则不添加文字属性。'),
 ('shade =', '表头行 r==0 添加浅色底纹，其他行使用空字符串。'),
 ('image_files =', '只选择实际存在的图片；会静默跳过缺图，团队报告中间缺图还可能造成题注错位。'),
 ('zipfile.ZipFile', '以 w 模式新建或覆盖 DOCX 压缩包，ZIP_DEFLATED 启用压缩；with 结束时自动关闭。'),
 ('.writestr', '把内存里的 XML 字符串写入 ZIP 的指定内部路径；不是在磁盘建立同名目录。'),
 ('z.write', '把现有 PNG 文件复制进 DOCX 的 word/media 目录，名称要与关系表一致。'),
 ('build_body(image_files)', '生成整篇报告正文 XML；只使用现成文字与已有图片，不调用分析模型。'),
 ('global df_global', '声明后面的赋值写到模块全局变量；当前流程其实也可以传局部变量。'),
 ('__name__ ==', '直接运行此文件时才执行 main；被 import 时只定义函数及执行顶部配置。'),
 ('plt.subplots', '创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。'),
 ('.twinx()', '创建共享横轴的第二个纵轴，给轮廓系数使用不同刻度。'),
 ('.stackplot', '按部门把面积叠起来，总高度等于当月所有部门排放合计；* 将列表展开为多个参数。'),
 ('.fill_between', '在预测下界和上界之间填充半透明阴影，表达预测不确定性。'),
 ('.barh(', '画水平条形图；类别在纵轴，数值决定横向长度。'),
 ('.pie(', '画饼图；wedgeprops 的 width 把中间挖空形成环形，autopct 控制百分比文字。'),
 ('.imshow', '将二维数值矩阵显示为颜色网格，cmap 选择配色。'),
 ('.scatter', '每座城市画一个点，位置由两列主成分坐标决定，颜色区分所属簇。'),
 ('.annotate', '在散点旁添加城市名字；xytext 设置文字相对点的偏移。'),
 ('.set_title', '设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。'),
 ('.set_xlabel', '设置横轴含义与单位。'), ('.set_ylabel', '设置纵轴含义与单位。'),
 ('.set_xticklabels', '设置各横轴刻度显示的文字，rotation 控制旋转角度。'),
 ('.set_yticklabels', '设置各纵轴刻度显示的城市名字。'),
 ('.set_xticks', '指定横轴刻度位置；标签必须与这些位置对应。'), ('.set_yticks', '指定纵轴类别刻度位置。'),
 ('.legend', '展示颜色或线条与数据类别之间的对应关系。'), ('.grid', '添加辅助网格；alpha 越小越透明。'),
 ('.axvspan', '给一段日期范围添加底色作为时间段提示，不参与数据计算。'),
 ('.axvline', '画竖直参考线，区分历史数据与未来预测。'), ('.axhline', '画水平参考线，帮助区分正负变化。'),
 ('.plot(', '把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。'),
 ('.bar(', '画竖直柱形图；柱高表示相应月份的同比百分比。'),
 ('.fill(', '给雷达图闭合区域填色，alpha 控制透明程度。'),
 ('rcParams', '修改后续图像的全局默认设置；字体候选按可用情况选择。'),
 ('pd.DataFrame(', '用字典创建二维表：字典键是列名，值是该列数据，各列长度需一致。'),
 ('.to_timestamp()', '把月份期间索引转成月初时间戳，方便日期坐标和时间序列处理。'),
 ('.fillna(0)', '将缺失值替换为 0，这是简化策略；未知或缺测不一定真的表示零排放。'),
 ('.sort_values', '按数值排序；ascending=True 从小到大，False 从大到小。'),
 ('.join(sect_pivot)', '按共同的城市行索引把部门占比列接到城市统计特征右侧。'),
 ('return', 'return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。'),
]

for name in ['analysis.py', 'generate_team_report_docx.py', 'generate_research_report_docx.py']:
    path = ROOT / name
    original = path.read_text(encoding='utf-8-sig')
    if (BACKUP / name).exists():
        raise RuntimeError('已存在原始备份，避免重复添加注释：' + name)
    shutil.copy2(path, BACKUP / name)
    tree = ast.parse(original)
    lines = original.splitlines(keepends=True)
    notes = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.stmt):
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        line = lines[node.lineno-1].strip()
        text = ast.get_source_segment(original, node) or line
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            module = node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
            note = IMPORTS.get(module, '导入后面需要使用的模块。')
        elif isinstance(node, ast.FunctionDef):
            note = FUNCTIONS.get(node.name, '程序入口：按既定顺序组织各函数调用，把输入转换为最终输出。')
        else:
            note = next((v for k, v in RULES if k in line), None)
            if note is None:
                if isinstance(node, ast.For): note = '依次取出序列中的元素处理；enumerate 可同时提供编号和元素，编号可能从 1 开始。' if 'enumerate' in line else '依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。'
                elif isinstance(node, ast.If): note = '判断条件，只有为 True 时才执行下面缩进的代码。'
                elif isinstance(node, ast.While): note = '不断读取后续数据，直到读到空字节后由 break 退出循环。'
                elif isinstance(node, ast.Break): note = '结束当前循环，继续执行循环后面的语句。'
                elif isinstance(node, ast.Try): note = '把可能失败的下载操作放在 try 中；失败时交给 except 清理并重新报错。'
                elif isinstance(node, ast.Raise): note = '抛出错误通知调用者；单独 raise 会保留原异常，不会假装下载成功。'
                elif isinstance(node, ast.With): note = '使用上下文管理器操作文件；无论正常结束或报错，都会关闭文件。'
                elif '.append(' in line or 'b +=' in line: note = '把这一段内容追加到列表末尾，保留顺序；报告长文字是固定内容，不会自动核对 CSV。' if name != 'analysis.py' else '将本条统计说明或结果追加到列表，最后统一拼接输出。'
                elif 'print(' in line: note = '向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。'
                elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    target = line.split('=')[0].strip()
                    note = f'准备或更新 {target}，供后续步骤使用。'
                    if '[]' in line: note = f'创建空列表 {target}，稍后用 append 逐项收集结果。'
                    elif 'join(' in line: note = 'join 按原顺序将字符串列表连接起来；空字符串连接不加分隔符，\\n 连接会换行。'
                    elif 'df[' in line: note = '按列名或布尔条件从表中选取数据；保留索引供后续对齐、汇总或绘图。'
                elif '.write(' in line: note = '将内容写入已打开的文件对象。'
                else: note = '调用该函数完成对应处理；传入括号中的数据或设置。'
        indent = lines[node.lineno-1][:len(lines[node.lineno-1])-len(lines[node.lineno-1].lstrip())]
        notes.setdefault(node.lineno, []).append(indent + '# 【初学者】' + note + '\n')
    result = ''.join(''.join(notes.get(i, [])) + line for i, line in enumerate(lines, 1))
    assert ast.dump(tree, include_attributes=False) == ast.dump(ast.parse(result), include_attributes=False), name
    path.write_text(result, encoding='utf-8')
    print(name, '新增注释', sum(map(len, notes.values())), '语法树一致')
