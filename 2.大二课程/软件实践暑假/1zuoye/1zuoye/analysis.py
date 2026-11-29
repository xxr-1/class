# -*- coding: utf-8 -*-
"""
全球城市碳排放数据分析及可视化
================================
数据集：Carbon Monitor Cities（全球 45 个主要城市逐日 CO2 排放）
数据来源：https://cities.carbonmonitor.org/
时间范围：2019-01-01 ~ 2026-07-31
部门：Power(电力) / Industry(工业) / Residential(居民) / Ground Transport(地面交通) / Aviation(航空)

分析流程：
1. 数据清洗与预处理
2. 描述性统计特征
3. 可视化呈现与分析
4. 聚类分析（KMeans + PCA）
5. 时间序列预测（SARIMA）
"""

# 【初学者】标准库 os 管理目录、文件路径与文件替换；不需要 pip 安装。
import os
# 【初学者】标准库 tempfile 安全创建不重名的下载临时文件。
import tempfile
# 【初学者】标准库 urllib.request 发送 HTTP 请求并读取下载内容。
import urllib.request
# 【初学者】Any 是类型提示，表示此处不限制对象类型；不会自动转换数据。
from typing import Any

# 【初学者】NumPy 提供数组和数学运算；np 是简写，用于对数变换、缺失值、雷达图角度。
import numpy as np
# 【初学者】pandas 负责读 CSV、清洗和分组汇总；pd 是别名，DataFrame 类似有行列标签的 Excel 表。
import pandas as pd
# 【初学者】matplotlib 是绘图库；先选后台再导入 pyplot，适合批量保存图像。
import matplotlib
# 【初学者】Agg 是不弹出窗口的绘图后台；图片通过 savefig 保存。
matplotlib.use("Agg")
# 【初学者】pyplot 简写 plt，用于创建画布、坐标轴、设置外观和关闭图像。
import matplotlib.pyplot as plt
# 【初学者】dates 简写 mdates，将日期转成绘图坐标并控制年份刻度。
import matplotlib.dates as mdates

# 【初学者】StandardScaler 按列做标准化，使数量级不同的特征可以比较距离。
from sklearn.preprocessing import StandardScaler
# 【初学者】KMeans 把相似城市分成若干簇；训练时没有预先标好的类别。
from sklearn.cluster import KMeans
# 【初学者】PCA 把 9 维特征压缩成 2 维便于画图，会丢失部分信息。
from sklearn.decomposition import PCA
# 【初学者】silhouette_score 计算轮廓系数，评价簇内紧密和簇间分离程度，不是准确率。
from sklearn.metrics import silhouette_score
# 【初学者】seasonal_decompose 将时间序列拆成趋势、季节项、残差供观察。
from statsmodels.tsa.seasonal import seasonal_decompose
# 【初学者】SARIMAX 提供季节时间序列模型；本项目不传外部变量，所以按 SARIMA 使用。
from statsmodels.tsa.statespace.sarimax import SARIMAX

# ----------------------------------------------------------------------
# 全局配置
# ----------------------------------------------------------------------
# 【初学者】以脚本所在目录为根目录，因此从别的工作目录启动也能找到数据。
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 【初学者】拼出原始数据目录的绝对路径。
DATA_DIR = os.path.join(BASE_DIR, "data")
# 【初学者】拼出分析产出目录；图像、CSV 和统计文本都放在这里。
OUT_DIR = os.path.join(BASE_DIR, "outputs")
# 【初学者】原始 CSV 的完整路径；CSV 是逗号分隔的纯文本表格。
RAW_CSV = os.path.join(DATA_DIR, "carbon_cities_raw.csv")
# 【初学者】仅本地原始文件不存在或为空时使用该下载地址。
DATA_URL = "https://datas.carbonmonitor.org/API/downloadFullDataset.php?source=carbon_cities"

# 【初学者】创建所需目录；exist_ok=True 表示目录已存在时正常继续。
os.makedirs(DATA_DIR, exist_ok=True)
# 【初学者】创建所需目录；exist_ok=True 表示目录已存在时正常继续。
os.makedirs(OUT_DIR, exist_ok=True)

# 【初学者】修改后续图像的全局默认设置；字体候选按可用情况选择。
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans SC", "DejaVu Sans"]
# 【初学者】修改后续图像的全局默认设置；字体候选按可用情况选择。
plt.rcParams["axes.unicode_minus"] = False
# 【初学者】修改后续图像的全局默认设置；字体候选按可用情况选择。
plt.rcParams["figure.dpi"] = 110

# 部门名称映射
# 【初学者】字典把原始英文部门名映射成中文；键用于查找，值用于展示。
SECTOR_ZH = {
    "Power": "电力",
    "Industry": "工业",
    "Residential": "居民",
    "Ground Transport": "地面交通",
    "Aviation": "航空",
}
# 【初学者】为每种部门固定十六进制颜色，保证不同图中同一部门颜色一致。
SECTOR_COLORS = {
    "Power": "#d62728",
    "Industry": "#7f7f7f",
    "Residential": "#1f77b4",
    "Ground Transport": "#2ca02c",
    "Aviation": "#ff7f0e",
}

# 城市 -> (国家, 洲) 映射
# 【初学者】手工维护城市→国家和大洲的映射；不是自动地理识别服务。
CITY_INFO = {
    "Amsterdam": ("荷兰", "欧洲"), "Bangkok": ("泰国", "亚洲"),
    "Barcelona": ("西班牙", "欧洲"), "Beijing": ("中国", "亚洲"),
    "Berlin": ("德国", "欧洲"), "Bogota": ("哥伦比亚", "南美洲"),
    "Cape Town": ("南非", "非洲"), "Chengdu": ("中国", "亚洲"),
    "Chicago": ("美国", "北美洲"), "Chongqing": ("中国", "亚洲"),
    "Copenhagen": ("丹麦", "欧洲"), "Hangzhou": ("中国", "亚洲"),
    "Helsinki": ("芬兰", "欧洲"), "Houston": ("美国", "北美洲"),
    "Istanbul": ("土耳其", "亚洲"), "Jinan": ("中国", "亚洲"),
    "London": ("英国", "欧洲"), "Los Angeles": ("美国", "北美洲"),
    "Lyon": ("法国", "欧洲"), "Madrid": ("西班牙", "欧洲"),
    "Marseille": ("法国", "欧洲"), "Melbourne": ("澳大利亚", "大洋洲"),
    "Mexico City": ("墨西哥", "北美洲"), "Miami": ("美国", "北美洲"),
    "Milan": ("意大利", "欧洲"), "Moscow": ("俄罗斯", "欧洲"),
    "Munich": ("德国", "欧洲"), "Nanjing": ("中国", "亚洲"),
    "New Delhi": ("印度", "亚洲"), "New York": ("美国", "北美洲"),
    "Nice": ("法国", "欧洲"), "Osaka": ("日本", "亚洲"),
    "Oslo": ("挪威", "欧洲"), "Paris": ("法国", "欧洲"),
    "Qingdao": ("中国", "亚洲"), "Rome": ("意大利", "欧洲"),
    "San Francisco": ("美国", "北美洲"), "Santiago": ("智利", "南美洲"),
    "Seattle": ("美国", "北美洲"), "Seoul": ("韩国", "亚洲"),
    "Shanghai": ("中国", "亚洲"), "Stockholm": ("瑞典", "欧洲"),
    "Sydney": ("澳大利亚", "大洋洲"), "Tokyo": ("日本", "亚洲"),
    "Washington": ("美国", "北美洲"),
}


# ----------------------------------------------------------------------
# 1. 数据清洗与预处理
# ----------------------------------------------------------------------
# 【初学者】输入是全局文件路径；输出是磁盘上的原始 CSV。非空缓存直接复用，否则分块下载到临时文件，成功后替换正式文件。
def ensure_data_file() -> None:
    """确保原始数据文件存在；如不存在则从 Carbon Monitor Cities 官方接口自动下载。"""
    # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
    if os.path.exists(RAW_CSV) and os.path.getsize(RAW_CSV) > 0:
        # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
        print(f"[数据] 已检测到本地数据文件：{RAW_CSV}")
        # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
        return

    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("[数据] 未检测到本地数据文件，开始自动下载 Carbon Monitor Cities 数据集...")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"[数据] 下载地址：{DATA_URL}")

    # 【初学者】返回文件描述符 fd 和临时路径 tmp_path；先下载临时文件，避免半成品冒充完整缓存。
    fd, tmp_path = tempfile.mkstemp(prefix="carbon_cities_", suffix=".csv", dir=DATA_DIR)
    # 【初学者】关闭 mkstemp 已打开的文件描述符，后面通过 open 重新管理该文件。
    os.close(fd)
    # 【初学者】把可能失败的下载操作放在 try 中；失败时交给 except 清理并重新报错。
    try:
        # 【初学者】with 自动关闭网络响应和文件；wb 表示按二进制写，timeout 是请求超时秒数。
        with urllib.request.urlopen(DATA_URL, timeout=120) as response, open(tmp_path, "wb") as f:
            # 【初学者】尝试取得服务器声明的文件字节数；未提供时按 0 处理，跳过百分比显示。
            total = int(response.headers.get("Content-Length", "0") or 0)
            # 【初学者】已下载字节数从 0 开始累计。
            downloaded = 0
            # 【初学者】不断读取后续数据，直到读到空字节后由 break 退出循环。
            while True:
                # 【初学者】每次读取 1024×1024 字节即 1 MiB，循环分块写盘。
                chunk = response.read(1024 * 1024)
                # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
                if not chunk:
                    # 【初学者】结束当前循环，继续执行循环后面的语句。
                    break
                # 【初学者】将内容写入已打开的文件对象。
                f.write(chunk)
                # 【初学者】将本次收到的字节数加到累计下载量中；len(chunk) 是本块字节长度。
                downloaded += len(chunk)
                # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
                if total:
                    # 【初学者】用已下载字节数除以总字节数，再乘 100，得到进度百分比。
                    percent = downloaded / total * 100
                    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
                    print(f"\r[数据] 下载进度：{percent:5.1f}%", end="")
        # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
        if total:
            # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
            print()

        # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
        if os.path.getsize(tmp_path) == 0:
            # 【初学者】抛出错误通知调用者；单独 raise 会保留原异常，不会假装下载成功。
            raise RuntimeError("下载得到的文件为空，请检查网络或数据接口是否可用。")

        # 【初学者】下载结束后将临时文件替换为正式 CSV；原代码只检查非空，未验证内容格式或完整字节数。
        os.replace(tmp_path, RAW_CSV)
        # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
        print(f"[数据] 下载完成，已保存至：{RAW_CSV}")
    except Exception:
        # 【初学者】判断条件，只有为 True 时才执行下面缩进的代码。
        if os.path.exists(tmp_path):
            # 【初学者】发生异常时清理本次下载的临时文件。
            os.remove(tmp_path)
        # 【初学者】抛出错误通知调用者；单独 raise 会保留原异常，不会假装下载成功。
        raise


# 【初学者】把 CSV 读成 pandas 二维表 DataFrame，依次清洗并添加列，最后 return 给主流程；清洗结果只在内存中，不另存清洗 CSV。
def load_and_clean():
    """加载原始数据并清洗，返回干净的 DataFrame。"""
    # 【初学者】先检查并准备原始 CSV；已有非空本地文件时不会下载。
    ensure_data_file()
    # 【初学者】把磁盘 CSV 读成二维 DataFrame；此后 df 的修改发生在内存中。
    df = pd.read_csv(RAW_CSV)

    # (1) 删除完全为空的冗余列
    # 【初学者】删除指定冗余列；errors="ignore" 表示没有这列也不报错，并非遍历检测所有空列。
    df = df.drop(columns=["Unnamed: 4"], errors="ignore")

    # (2) 日期解析（原格式 DD/MM/YYYY）
    # 【初学者】按日/月/年解析日期；errors="coerce" 把无效日期变为 NaT，后面再删除这些行。
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    # 【初学者】删除指定列缺失的整行记录；未对其他列统一做缺失填补。
    df = df.dropna(subset=["date"])

    # (3) 数值清洗
    # 【初学者】把数字字符串转换为数值；无法转换的内容变为 NaN。
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    # 【初学者】删除指定列缺失的整行记录；未对其他列统一做缺失填补。
    df = df.dropna(subset=["value"])

    # (4) 去除重复行
    # 【初学者】这里已经做过日期和数值清洗，因此不是原始 CSV 刚读入时的行数。
    n_before = len(df)
    # 【初学者】只删除整行完全相同的记录；同城同日同部门但数值不同的冲突记录不会被删除。
    df = df.drop_duplicates()
    # 【初学者】记录整行去重后的行数，与去重前比较可知删了几行。
    n_after = len(df)

    # (5) 异常值检查：负值视为异常（排放量不应为负），0 值保留（可能为数据缺失的真实下限）
    # 【初学者】逐行比较产生布尔 Series：负排放对应 True，其他对应 False。
    neg_mask = df["value"] < 0
    # 【初学者】布尔值求和时 True 按 1、False 按 0 计算，因此得到负值记录条数。
    n_neg = int(neg_mask.sum())
    # 【初学者】~ 将 True/False 取反；用布尔条件筛选，只保留非负排放行。
    df = df[~neg_mask]

    # (6) 补充国家与洲信息
    # 【初学者】字典推导式逐城取元组第 0 项，形成城市→国家映射。
    country_map: dict[str, str] = {c: info[0] for c, info in CITY_INFO.items()}
    # 【初学者】字典推导式逐城取元组第 1 项，形成城市→大洲映射。
    continent_map: dict[str, str] = {c: info[1] for c, info in CITY_INFO.items()}
    # 【初学者】将每个城市替换成国家名；查不到的城市填为“未知”。
    df["country"] = df["city"].map(country_map).fillna("未知")
    # 【初学者】将城市映射为大洲名；新增城市需要更新 CITY_INFO。
    df["continent"] = df["city"].map(continent_map).fillna("未知")

    # (7) 衍生时间字段
    # 【初学者】dt 访问日期组件，提取整数年份作为新列。
    df["year"] = df["date"].dt.year
    # 【初学者】提取 1—12 的月份数字，不区分年份。
    df["month"] = df["date"].dt.month
    # 【初学者】生成保留年份的月份期间，例如 2019-01，供月度汇总。
    df["year_month"] = df["date"].dt.to_period("M")

    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(f"[清洗] 原始 {n_before} 行 -> 去重后 {n_after} 行，剔除负值 {n_neg} 行 -> 最终 {len(df)} 行")
    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return df


# ----------------------------------------------------------------------
# 2. 描述性统计
# ----------------------------------------------------------------------
# 【初学者】输入清洗后的表；输出统计文本和两张年度 CSV，并返回城市累计总量、部门占比两个 Series，供后续绘图复用。
def descriptive_stats(df):
    """计算并输出/保存描述性统计特征。"""
    # 【初学者】创建空列表 stats_lines，稍后用 append 逐项收集结果。
    stats_lines = []
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("=" * 60)
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("全球城市碳排放数据集 —— 描述性统计")
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("=" * 60)
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(f"记录总数：{len(df)}")
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(f"城市数量：{df['city'].nunique()}（覆盖 {df['country'].nunique()} 个国家 / {df['continent'].nunique()} 个大洲）")
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(f"排放部门：{df['sector'].nunique()} 个")
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(f"时间范围：{df['date'].min().date()} ~ {df['date'].max().date()}")

    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("\n【总体排放量统计（KtCO2/天）】")
    # 【初学者】一次计算 count、mean、std、最小值、四分位数、最大值；这里每个样本是一条城市部门日记录。
    stats_lines.append(df["value"].describe().round(3).to_string())

    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("\n【分部门排放量统计（KtCO2/天）】")
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    sector_desc = df.groupby("sector")["value"].agg(["count", "mean", "std", "min", "median", "max", "sum"])
    # 【初学者】依次把统计表的列名改成中文；名称顺序必须与 agg 中统计函数顺序一致。
    sector_desc.columns = ["样本数", "均值", "标准差", "最小值", "中位数", "最大值", "总和"]
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(sector_desc.round(3).to_string())

    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("\n【排放总量 TOP10 城市（2019-2026 累计，KtCO2）】")
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    city_total = df.groupby("city")["value"].sum().sort_values(ascending=False)
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(city_total.round(1).head(10).to_string())

    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("\n【排放总量 BOTTOM10 城市（2019-2026 累计，KtCO2）】")
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(city_total.round(1).tail(10).to_string())

    # 部门占比
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append("\n【全球部门排放占比（%）】")
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    sector_share = (df.groupby("sector")["value"].sum() / df["value"].sum() * 100).round(2)
    # 【初学者】将本条统计说明或结果追加到列表，最后统一拼接输出。
    stats_lines.append(sector_share.to_string())

    # 【初学者】join 按原顺序将字符串列表连接起来；空字符串连接不加分隔符，\n 连接会换行。
    text = "\n".join(stats_lines)
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(text)
    # 【初学者】使用上下文管理器操作文件；无论正常结束或报错，都会关闭文件。
    with open(os.path.join(OUT_DIR, "描述性统计.txt"), "w", encoding="utf-8-sig") as f:
        # 【初学者】将内容写入已打开的文件对象。
        f.write(text)

    # 保存各城市年度汇总表
    # 【初学者】groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。
    pivot = df.groupby(["city", "year"])["value"].sum().unstack()
    # 【初学者】将表格保存为 CSV；utf-8-sig 带编码标记，方便 Excel 识别中文；index=False 表示不额外写行索引。
    pivot.to_csv(os.path.join(OUT_DIR, "各城市年度排放汇总.csv"), encoding="utf-8-sig")

    # 保存分部门汇总表
    # 【初学者】将表格保存为 CSV；utf-8-sig 带编码标记，方便 Excel 识别中文；index=False 表示不额外写行索引。
    df.groupby(["sector", "year"])["value"].sum().unstack().to_csv(
        os.path.join(OUT_DIR, "各部门年度排放汇总.csv"), encoding="utf-8-sig")

    # 【初学者】return 把结果交还调用方，并结束当前函数；返回 XML 时只是文字，还不是磁盘文件。
    return city_total, sector_share


# ----------------------------------------------------------------------
# 3. 可视化
# ----------------------------------------------------------------------
# 【初学者】先按年月和部门求和，得到每月每部门排放；再画堆叠面积图。这里的全球指本数据集的城市合计。
def viz_global_trend(df):
    """图1：全球总排放的时间趋势（分部门堆叠面积图，月度）。"""
    # 【初学者】groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。
    monthly = df.groupby(["year_month", "sector"])["value"].sum().unstack().fillna(0)
    # 【初学者】把月份期间索引转成月初时间戳，方便日期坐标和时间序列处理。
    monthly.index = monthly.index.to_timestamp()
    # 【初学者】按部门字典顺序排列宽表各列，确保堆叠层、颜色和图例顺序一致。
    monthly = monthly[[s for s in SECTOR_ZH if s in monthly.columns]]

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(13, 6))
    # 【初学者】按部门把面积叠起来，总高度等于当月所有部门排放合计；* 将列表展开为多个参数。
    ax.stackplot(monthly.index, *[monthly[s].values for s in monthly.columns],
                 labels=[SECTOR_ZH[s] for s in monthly.columns],
                 colors=[SECTOR_COLORS[s] for s in monthly.columns], alpha=0.9)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("全球 45 城市碳排放总量月度趋势（分部门堆叠）", fontsize=15, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("时间")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel("CO2 排放量（KtCO2/月）")
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(loc="upper right", fontsize=9)
    # 【初学者】将日期横轴主刻度设为每年一个刻度。
    ax.xaxis.set_major_locator(mdates.YearLocator())
    # 【初学者】将日期刻度显示成四位年份，例如 2020。
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(alpha=0.3)
    # 标注疫情期（date2num 将日期转为 matplotlib 内部数值，与 datetime 轴一致）
    # 【初学者】给一段日期范围添加底色作为时间段提示，不参与数据计算。
    ax.axvspan(mdates.date2num(pd.Timestamp("2020-01-01")),
               mdates.date2num(pd.Timestamp("2020-12-31")),
               color="gray", alpha=0.15, label="COVID-19 疫情期")
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig1_全球排放趋势.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】输入已算好的城市累计总量；选择最大 15 个城市，横向条形图的长度代表累计排放。
def viz_city_ranking(city_total):
    """图2：城市总排放排名（横向条形图）。"""
    # 【初学者】按数值排序；ascending=True 从小到大，False 从大到小。
    top = city_total.sort_values(ascending=True).tail(15)
    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(10, 8))
    # 【初学者】列表推导式按数据顺序生成每个元素的颜色：条件选择红蓝或红绿，字典查找用于部门配色。
    colors = ["#c0392b" if CITY_INFO.get(c, ("", ""))[0] == "中国" else "#3498db" for c in top.index]
    # 【初学者】画水平条形图；类别在纵轴，数值决定横向长度。
    ax.barh(top.index, top.values, color=colors)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("碳排放总量 TOP15 城市（2019-2026 累计）", fontsize=14, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("CO2 排放总量（KtCO2）")
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(axis="x", alpha=0.3)
    # 【初学者】手工创建红色和蓝色矩形作为图例符号，说明中国城市与其他城市。
    handles = [plt.Rectangle((0, 0), 1, 1, color="#c0392b"), plt.Rectangle((0, 0), 1, 1, color="#3498db")]
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(handles, ["中国城市", "其他国家城市"], loc="lower right")
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig2_城市排放排名.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】左图是全样本部门占比，右图把每个大洲的部门排放除以该洲合计；后者各行相加为 100%。
def viz_sector_composition(df, sector_share):
    """图3：部门构成（环形图 + 各洲部门构成堆叠柱）。"""
    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 环形图
    # 【初学者】逐部门查中文名称；字典 get(k,k) 表示没有译名时保留原英文。
    labels = [SECTOR_ZH.get(k, k) for k in sector_share.index]
    # 【初学者】列表推导式按数据顺序生成每个元素的颜色：条件选择红蓝或红绿，字典查找用于部门配色。
    colors = [SECTOR_COLORS.get(k, "#999") for k in sector_share.index]
    # 【初学者】画饼图；wedgeprops 的 width 把中间挖空形成环形，autopct 控制百分比文字。
    axes[0].pie(sector_share.values, labels=labels, colors=colors, autopct="%.1f%%",
                startangle=90, wedgeprops=dict(width=0.45, edgecolor="w"))
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[0].set_title("全球部门排放构成", fontsize=14, fontweight="bold")

    # 各洲部门构成堆叠柱
    # 【初学者】按大洲和部门形成交叉表，单元格填排放量总和，不是记录条数。
    cont_sector = pd.crosstab(df["continent"], df["sector"], values=df["value"], aggfunc="sum")
    # 【初学者】按行标签对齐后除以该行总量，得到部门占比；axis=0 指除数按行索引对齐。
    cont_sector = cont_sector.div(cont_sector.sum(axis=1), axis=0) * 100
    # 【初学者】按既定部门顺序选择交叉表列，供右侧堆叠柱图使用。
    cont_sector = cont_sector[[s for s in SECTOR_ZH if s in cont_sector.columns]]
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    cont_sector.plot(kind="bar", stacked=True, ax=axes[1],
                     color=[SECTOR_COLORS[s] for s in cont_sector.columns], width=0.6)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[1].set_title("各大洲部门排放构成（%）", fontsize=14, fontweight="bold")
    # 【初学者】设置纵轴含义与单位。
    axes[1].set_ylabel("占比（%）")
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    axes[1].legend(title="部门", fontsize=8, labels=[SECTOR_ZH[s] for s in cont_sector.columns])
    # 【初学者】设置各横轴刻度显示的文字，rotation 控制旋转角度。
    axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=0)
    # 【初学者】添加辅助网格；alpha 越小越透明。
    axes[1].grid(axis="y", alpha=0.3)

    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig3_部门构成.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】按月份数字和部门求均值，所有年份的一月合在一起。注意是城市部门逐日记录的均值，不是所有城市月总量。
def viz_seasonality(df):
    """图4：季节性分析（分部门月度均值）。"""
    # 【初学者】groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。
    monthly_avg = df.groupby(["month", "sector"])["value"].mean().unstack()
    # 【初学者】按同样部门顺序排列月均值表，使所有图的顺序一致。
    monthly_avg = monthly_avg[[s for s in SECTOR_ZH if s in monthly_avg.columns]]

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(11, 6))
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for s in monthly_avg.columns:
        # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
        ax.plot(monthly_avg.index, monthly_avg[s], marker="o", label=SECTOR_ZH[s],
                color=SECTOR_COLORS[s], linewidth=2)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("各部门排放的季节性特征（月度均值，KtCO2/天）", fontsize=14, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("月份")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel("日均排放量（KtCO2/天）")
    # 【初学者】指定横轴刻度位置；标签必须与这些位置对应。
    ax.set_xticks(range(1, 13))
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(fontsize=9)
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(alpha=0.3)
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig4_季节性分析.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】按国家汇总样本城市，再单独筛选中国城市画月度趋势；不代表整个国家排放，图中中国城市数量为写死文字。
def viz_country_compare(df):
    """图5：国家对比（排放总量 TOP 国家 + 中国城市趋势）。"""
    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    country_total = df.groupby("country")["value"].sum().sort_values(ascending=True)
    # 【初学者】前面已从小到大排序，tail(10) 取末尾最大的十个国家样本合计。
    top_country = country_total.tail(10)
    # 【初学者】画水平条形图；类别在纵轴，数值决定横向长度。
    axes[0].barh(top_country.index, top_country.values, color="#2c3e50")
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[0].set_title("国家排放总量 TOP10（2019-2026）", fontsize=13, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    axes[0].set_xlabel("CO2 排放总量（KtCO2）")
    # 【初学者】添加辅助网格；alpha 越小越透明。
    axes[0].grid(axis="x", alpha=0.3)

    # 中国城市月度趋势
    # 【初学者】按列名或布尔条件从表中选取数据；保留索引供后续对齐、汇总或绘图。
    china = df[df["country"] == "中国"]
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    china_month = china.groupby(["year_month"])["value"].sum()
    # 【初学者】把月份期间索引转成月初时间戳，方便日期坐标和时间序列处理。
    china_month.index = china_month.index.to_timestamp()
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    axes[1].plot(china_month.index, china_month.values, color="#c0392b", linewidth=2)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[1].set_title("中国 8 城市碳排放月度总量趋势", fontsize=13, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    axes[1].set_xlabel("时间")
    # 【初学者】设置纵轴含义与单位。
    axes[1].set_ylabel("CO2 排放量（KtCO2/月）")
    # 【初学者】添加辅助网格；alpha 越小越透明。
    axes[1].grid(alpha=0.3)
    # 【初学者】将日期横轴主刻度设为每年一个刻度。
    axes[1].xaxis.set_major_locator(mdates.YearLocator())
    # 【初学者】将日期刻度显示成四位年份，例如 2020。
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig5_国家对比.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】把 2019 和 2020 同月总量对齐，计算（本期－上期）/上期×100%；同比图本身不能证明疫情是唯一原因。
def viz_covid_impact(df):
    """图6：疫情冲击分析（2020 各月相对 2019 同比变化）。"""
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    pivot = df.groupby(["year", "month"])["value"].sum().reset_index()
    # 【初学者】筛选 2019 年，以月份作为索引，再取排放列形成 Series，便于同月对齐。
    p2019 = pivot[pivot["year"] == 2019].set_index("month")["value"]
    # 【初学者】筛选 2020 年，同样用月份索引；与 2019 相减时 pandas 会按月份标签匹配。
    p2020 = pivot[pivot["year"] == 2020].set_index("month")["value"]
    # 【初学者】同比=(2020同月－2019同月)/2019同月×100；reindex 补齐 1—12 月标签，缺月仍为缺失值。
    change = ((p2020 - p2019) / p2019 * 100).reindex(range(1, 13))

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(11, 6))
    # 【初学者】列表推导式按数据顺序生成每个元素的颜色：条件选择红蓝或红绿，字典查找用于部门配色。
    colors = ["#c0392b" if v < 0 else "#27ae60" for v in change.values]
    # 【初学者】画竖直柱形图；柱高表示相应月份的同比百分比。
    ax.bar(change.index, change.values, color=colors)
    # 【初学者】画水平参考线，帮助区分正负变化。
    ax.axhline(0, color="black", linewidth=0.8)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("COVID-19 疫情冲击：2020 年各月碳排放同比变化（%）", fontsize=14, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("月份")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel("同比变化（%）")
    # 【初学者】指定横轴刻度位置；标签必须与这些位置对应。
    ax.set_xticks(range(1, 13))
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(axis="y", alpha=0.3)
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig6_疫情冲击.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# 【初学者】每行一个城市、每列一年、颜色代表 log(1+累计排放)。2026 只有部分月份，不能直接与完整年份比较。
def viz_heatmap(df):
    """图7：城市×年份排放热力图。"""
    # 【初学者】groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。
    pivot = df.groupby(["city", "year"])["value"].sum().unstack()
    # 【初学者】计算 ln(1+x)，压缩大城市与小城市的量级差；0 也能处理。
    pivot_log = np.log1p(pivot)  # 对数变换增强可读性

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(12, 12))
    # 【初学者】将二维数值矩阵显示为颜色网格，cmap 选择配色。
    im = ax.imshow(pivot_log.values, aspect="auto", cmap="YlOrRd")
    # 【初学者】指定横轴刻度位置；标签必须与这些位置对应。
    ax.set_xticks(range(len(pivot.columns)))
    # 【初学者】设置各横轴刻度显示的文字，rotation 控制旋转角度。
    ax.set_xticklabels([str(int(c)) for c in pivot.columns], rotation=0)
    # 【初学者】指定纵轴类别刻度位置。
    ax.set_yticks(range(len(pivot.index)))
    # 【初学者】设置各纵轴刻度显示的城市名字。
    ax.set_yticklabels(pivot.index, fontsize=8)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("各城市逐年碳排放热力图（对数变换）", fontsize=14, fontweight="bold")
    # 【初学者】为热力图添加颜色刻度条，说明颜色对应的对数排放值。
    fig.colorbar(im, ax=ax, label="log(1 + 年排放量)")
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig7_城市热力图.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)


# ----------------------------------------------------------------------
# 4. 聚类分析
# ----------------------------------------------------------------------
# 【聚类专讲】先读同目录《聚类从零到答辩.md》，或运行 py learn_kmeans.py 亲自观察两步迭代。
# 样本=一座城市；特征=描述它的一个数字；簇=一组城市；中心=该组城市特征的平均位置。
# 阅读时始终追踪形状：清洗表623025行→特征表45×9→标签45个→PCA坐标45×2。
# 【初学者】将几十万条记录压缩为每城一行的 9 列特征；不是将每条原始记录都拿去聚类。
def build_features(df):
    """构造用于聚类的城市特征矩阵。"""
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    # 【口径重点】一座城市有“天数×5 个部门”条记录，因此下面的 mean 不是城市每日合计的平均。
    # 若要真正的城市日均总排放，应先 groupby(["city", "date"])["value"].sum()，再按 city 求 mean。
    # 当前数据每城记录数相同，所以 total 与 daily_avg 成正比，两列会重复强调排放规模。
    feat = df.groupby("city").agg(
        total=("value", "sum"),
        # 对该城市所有部门日记录求均值。
        daily_avg=("value", "mean"),
        # 对同一批部门日记录求标准差；不能单独解释为城市日总量的时间波动。
        daily_std=("value", "std"),
    )
    # 部门占比
    # 【初学者】将长表变为每城一行、每部门一列的排放总量表。
    sect_pivot = df.pivot_table(index="city", columns="sector", values="value", aggfunc="sum")
    # 【初学者】按行标签对齐后除以该行总量，得到部门占比；axis=0 指除数按行索引对齐。
    sect_pivot = sect_pivot.div(sect_pivot.sum(axis=1), axis=0)
    # 【初学者】为部门列加 share_ 前缀，表明这些列是比例，而不是排放绝对数值。
    sect_pivot.columns = [f"share_{c}" for c in sect_pivot.columns]
    # 【初学者】按共同的城市行索引把部门占比列接到城市统计特征右侧。
    feat = feat.join(sect_pivot)

    # 排放趋势（用 2024 vs 2019 增长率衡量增长潜力）
    # 【初学者】内层函数读取外层 df，计算一个城市 2024 相对 2019 的增长比例；0.1 代表增长 10%，不是年均增长率。
    def growth(city):
        # 【初学者】按列名或布尔条件从表中选取数据；保留索引供后续对齐、汇总或绘图。
        g = df[df["city"] == city]
        # 【初学者】筛选当前城市 2019 年的所有部门日记录并求和，作为增长率基期。
        y19 = g[g["year"] == 2019]["value"].sum()
        # 【初学者】同理求当前城市 2024 年累计排放，与基期比较。
        y24 = g[g["year"] == 2024]["value"].sum()
        # 【聚类细节】返回增长比例；0.2表示增长20%。缺少2024记录时sum可能为0，不能自动识别为缺年。
        return (y24 - y19) / y19 if y19 > 0 else np.nan
    # 【初学者】对每一个城市索引调用 growth 函数，把得到的增长比例写成新特征列。
    feat["growth"] = feat.index.map(growth)

    # 【初学者】将缺失值替换为 0，这是简化策略；未知或缺测不一定真的表示零排放。
    feat = feat.fillna(0)
    # 【聚类细节】返回45行9列的城市特征表；城市名称在索引里，不作为数值特征参与距离计算。
    return feat


# 【初学者】城市特征→标准化→比较 K→固定 K=4 聚类→PCA 二维展示→雷达图与结果 CSV。PCA 不参与前面的聚类。
def cluster_analysis(df):
    """KMeans 聚类 + PCA 可视化。"""
    # 【初学者】调用 build_features，得到每城一行、9 项数值特征的 DataFrame。
    feat = build_features(df)
    # 【初学者】values 提取纯数值二维数组，去掉行列标签后传给机器学习库；行顺序仍与 feat 相同。
    X = feat.values
    # 【初学者】建立标准化对象，后续为每一列计算均值和标准差。
    scaler = StandardScaler()
    # 【初学者】fit 学习各列均值与标准差，transform 做 (x－均值)/标准差；结果为同形状数组。
    X_scaled = scaler.fit_transform(X)

    # 【聚类细节】标准化按“列”在45座城市之间计算，而非把一城9个不同特征混在一起平均。
    # fit学习每列均值和总体标准差，transform应用变换；负值只表示低于这一列城市均值。
    # 此时feat和X_scaled都是45×9，前者保留城市/列名，后者供模型做数值计算。

    # 肘部法则 + 轮廓系数确定最优 K
    # 【初学者】创建空列表 inertias，稍后用 append 逐项收集结果。
    inertias = []
    # 【初学者】创建空列表 silhouettes，稍后用 append 逐项收集结果。
    silhouettes = []
    # 【初学者】range(2,9) 依次给出 2 至 8，不包含 9，表示待评估的聚类数。
    K_range = range(2, 9)
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for k in K_range:
        # 【聚类细节】循环更换的是K=2到8，每次都对全部45座城市训练，不是在逐城训练。
        # n_init=10是尝试10套初始化；每套内部又会多轮“分给最近中心→按组均值移动中心”。
        # 【初学者】n_clusters 是簇数；random_state 固定随机种子；n_init=10 多次初始化后选择簇内平方和较小的结果。
        km = KMeans(n_clusters=k, random_state=42, n_init=10)  # pyright: ignore[reportArgumentType]
        # 【初学者】同时训练聚类模型并返回每座城市的簇编号；编号 0、1、2、3 不代表好坏次序。
        labels_k = km.fit_predict(X_scaled)
        # 【初学者】训练后的属性 inertia_ 是各样本到所属中心的平方距离总和；K 越大一般越小。
        inertias.append(km.inertia_)
        # 【聚类细节】a是与同簇其他城市的平均距离，b是到各其他簇平均距离中的最小值；s=(b-a)/max(a,b)。
        # b不是到最近单个城市或最近中心的距离；silhouette_score再将各城市的s求平均。
        # 【初学者】计算当前聚类的平均轮廓系数，范围约 -1 到 1；越大通常表示分组更清楚。
        silhouettes.append(silhouette_score(X_scaled, labels_k))

    # 【初学者】用字典创建二维表：字典键是列名，值是该列数据，各列长度需一致。
    cluster_metrics = pd.DataFrame({
        "K": list(K_range),
        "inertia": inertias,
        "silhouette_score": silhouettes,
    })
    # 【初学者】将表格保存为 CSV；utf-8-sig 带编码标记，方便 Excel 识别中文；index=False 表示不额外写行索引。
    cluster_metrics.to_csv(os.path.join(OUT_DIR, "聚类评估指标.csv"), index=False, encoding="utf-8-sig")

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(9, 5))
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    ax.plot(list(K_range), inertias, marker="o", color="#2c3e50", label="Inertia（越低越好）")
    # 【初学者】创建共享横轴的第二个纵轴，给轮廓系数使用不同刻度。
    ax2 = ax.twinx()
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    ax2.plot(list(K_range), silhouettes, marker="s", color="#e74c3c", label="轮廓系数（越高越好）")
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("KMeans 聚类数选择：肘部法则与轮廓系数", fontsize=13, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("聚类数 K")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel("簇内平方和（Inertia）")
    # 【初学者】设置纵轴含义与单位。
    ax2.set_ylabel("轮廓系数（Silhouette Score）")
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(alpha=0.3)
    # 【初学者】获取左侧纵轴曲线对象和图例文字。
    lines1, labels1 = ax.get_legend_handles_labels()
    # 【初学者】获取右侧纵轴曲线对象和图例文字，随后与左侧合成一个图例。
    lines2, labels2 = ax2.get_legend_handles_labels()
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(lines1 + lines2, labels1 + labels2, loc="best")
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig8_肘部法则.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)

    # 选取 K=4（依据肘部 + 业务解释）
    # 【初学者】最终 K 在这里手动固定为 4，没有自动挑轮廓系数最大的 K；现有指标文件中 K=2 反而更高。
    K = 4
    # 【初学者】n_clusters 是簇数；random_state 固定随机种子；n_init=10 多次初始化后选择簇内平方和较小的结果。
    km = KMeans(n_clusters=K, random_state=42, n_init=10)  # pyright: ignore[reportArgumentType]
    # 【初学者】同时训练聚类模型并返回每座城市的簇编号；编号 0、1、2、3 不代表好坏次序。
    labels = km.fit_predict(X_scaled)
    # 【初学者】把每城的簇编号写回特征表；这是模型输出，不是输入特征。
    feat["cluster"] = labels
    # 【聚类细节】labels长度为45，按原城市行顺序写回；0到3没有优劣顺序，也不保证每组人数相等。
    # 添加标签后feat成为45×10，但X_scaled仍是45×9；标签没有被偷偷加进训练输入。

    # PCA 降维可视化
    # 【初学者】只保留 2 个主成分用于画散点图；聚类已经在完整标准化特征上完成。
    pca = PCA(n_components=2, random_state=42)
    # 【初学者】把每城 9 维标准化向量投影到 2 维，结果每行对应一座城市。
    X_pca = pca.fit_transform(X_scaled)
    # 【聚类细节】K=4决定分4组，n_components=2决定用2个坐标展示，两者不需要相等。
    # PCA仅投影展示：前面的KMeans已经完成，实际四个聚类中心各有9个坐标，而不是2个。
    # 【初学者】[:, 0] 取所有行第 1 列，[:, 1] 取第 2 列；写回特征表作为绘图坐标。
    feat["pc1"], feat["pc2"] = X_pca[:, 0], X_pca[:, 1]
    # 【聚类细节】新增两个坐标后feat为45×12：9个特征+1个簇号+2个展示坐标。

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(11, 8))
    # 【初学者】为 0—3 四个簇指定固定颜色，散点图与雷达图共用。
    palette = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12"]
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for cl in range(K):
        # 【初学者】用布尔条件选择当前簇的所有城市，只画这一组散点。
        sub = feat[feat["cluster"] == cl]
        # 【初学者】每座城市画一个点，位置由两列主成分坐标决定，颜色区分所属簇。
        ax.scatter(sub["pc1"], sub["pc2"], s=90, c=palette[cl], label=f"簇 {cl}（{len(sub)} 城市）",
                   edgecolors="white", linewidth=0.6)
        # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
        for name, row in sub.iterrows():
            # 【初学者】在散点旁添加城市名字；xytext 设置文字相对点的偏移。
            ax.annotate(name, (row["pc1"], row["pc2"]), fontsize=7,
                        xytext=(4, 4), textcoords="offset points")
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title(f"城市碳排放特征 KMeans 聚类结果（K={K}，PCA 降维）", fontsize=14, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel(f"主成分 1（解释方差 {pca.explained_variance_ratio_[0]*100:.1f}%）")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel(f"主成分 2（解释方差 {pca.explained_variance_ratio_[1]*100:.1f}%）")
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(fontsize=10)
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(alpha=0.3)
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig9_聚类PCA.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)

    # 各簇部门构成剖面（雷达图）
    # 【初学者】按城市名将簇编号接回原始逐日记录，方便按簇重新汇总部门排放。
    cluster_sector = df.merge(feat[["cluster"]], left_on="city", right_index=True)
    # 【聚类细节】左表一城多条记录，右表一城一个标签；关联后每条记录都知道它属于哪个簇。
    # 当前城市索引唯一且全覆盖，所以行数不变。这里按原始排放重新统计，并未读取km.cluster_centers_。
    # 【初学者】groupby 先按键分组并求统计量；unstack 把最内层索引展开成列，形成宽表。
    prof = cluster_sector.groupby(["cluster", "sector"])["value"].sum().unstack().fillna(0)
    # 【初学者】按行标签对齐后除以该行总量，得到部门占比；axis=0 指除数按行索引对齐。
    prof = prof.div(prof.sum(axis=1), axis=0)
    # 【初学者】按既定部门顺序排列簇级占比；该占比先汇总排放再相除，因此大排放城市权重更大。
    prof = prof[[s for s in SECTOR_ZH if s in prof.columns]]

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, axes = plt.subplots(1, K, figsize=(4 * K, 4), subplot_kw=dict(polar=True))
    # 【初学者】在一圈 0 到 2π 之间均匀安排部门角度；endpoint=False 避免起点重复。
    angles = np.linspace(0, 2 * np.pi, len(prof.columns), endpoint=False).tolist()
    # 【初学者】把第一个角度再放到结尾，雷达折线才能闭合。
    angles += angles[:1]
    # 【聚类细节】enumerate默认从0给位置i；cl是实际簇标签。i用来取子图，cl用来取该簇数据。
    for i, cl in enumerate(sorted(prof.index)):
        # 【初学者】loc[cl] 按簇标签取一行占比，再转成普通列表以便追加闭合点。
        values = prof.loc[cl].values.tolist()
        # 【初学者】同步重复第一个占比，与闭合后的角度数组保持相同长度。
        values += values[:1]
        # 【初学者】取第 i 张极坐标子图，接下来在这张图上画当前簇。
        ax = axes[i]
        # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
        ax.plot(angles, values, color=palette[cl], linewidth=2)
        # 【初学者】给雷达图闭合区域填色，alpha 控制透明程度。
        ax.fill(angles, values, color=palette[cl], alpha=0.25)
        # 【初学者】指定横轴刻度位置；标签必须与这些位置对应。
        ax.set_xticks(angles[:-1])
        # 【初学者】设置各横轴刻度显示的文字，rotation 控制旋转角度。
        ax.set_xticklabels([SECTOR_ZH[s] for s in prof.columns], fontsize=8)
        # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
        ax.set_title(f"簇 {cl} 部门构成", fontsize=12, fontweight="bold")
        # 【初学者】原图半径上限固定 60%；大于 60% 的部门占比会被裁切，答辩解读应以真实数值为准。
        ax.set_ylim(0, 0.6)
    # 【初学者】为整组雷达子图添加总标题；y 调整标题高度。
    fig.suptitle("各聚类簇的部门排放结构剖面", fontsize=15, fontweight="bold", y=1.02)
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig10_聚类剖面.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)

    # 输出聚类结果
    # 【初学者】按数值排序；ascending=True 从小到大，False 从大到小。
    cluster_out = feat[["cluster", "total", "daily_avg", "growth"]].sort_values("cluster")
    # 【聚类细节】此处没有index=False，所以保留城市索引作为CSV第一列city；只导出选定四列，不是完整特征表。
    cluster_out.to_csv(os.path.join(OUT_DIR, "聚类结果.csv"), encoding="utf-8-sig")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n[聚类] 各簇成员：")
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for cl in sorted(feat["cluster"].unique()):
        # 【初学者】筛选当前簇后将城市行索引转成 Python 列表，方便打印成员名。
        members = feat[feat["cluster"] == cl].index.tolist()
        # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
        print(f"  簇 {cl}: {', '.join(members)}")
    # 【聚类细节】返回45×12完整表；main目前不接返回值，但文件已在本函数内保存。
    # 当前没有返回或持久化scaler/km/pca；若以后给新城市分组，需要保留它们并复用scaler.transform与km.predict。
    return feat


# ----------------------------------------------------------------------
# 5. 时间序列预测
# ----------------------------------------------------------------------
# 【初学者】先合计成按月排序的序列，再做季节分解和 SARIMA 拟合，输出未来 12 个月及区间；代码没有留出测试集评价预测误差。
def time_series_forecast(df):
    """对全球月度总排放做 SARIMA 预测。"""
    # 【初学者】先按括号里的字段分组，再只对 value 求和、均值或指定统计量；注意 sum 与 mean 的口径不同。
    ts = df.groupby("year_month")["value"].sum()
    # 【初学者】把月份期间索引转成月初时间戳，方便日期坐标和时间序列处理。
    ts.index = ts.index.to_timestamp()
    # 【初学者】设置为每月月初一个点；缺月会产生 NaN，不会自动插值。
    ts = ts.asfreq("MS")

    # 分解趋势/季节/残差
    # 【初学者】加法分解满足观测≈趋势+季节+残差，period=12 指一年 12 个月；分解仅用于展示。
    decomp = seasonal_decompose(ts, model="additive", period=12)
    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    decomp.observed.plot(ax=axes[0], color="black", linewidth=1.2)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[0].set_title("观测序列")
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    decomp.trend.plot(ax=axes[1], color="#e74c3c", linewidth=1.2)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[1].set_title("趋势分量")
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    decomp.seasonal.plot(ax=axes[2], color="#2ca02c", linewidth=1.2)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[2].set_title("季节分量")
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    decomp.resid.plot(ax=axes[3], color="#7f7f7f", linewidth=1)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    axes[3].set_title("残差分量")
    # 【初学者】依次处理每个分组或列表元素；缩进内的语句在每次循环时执行。
    for ax in axes:
        # 【初学者】设置纵轴含义与单位。
        ax.set_ylabel("KtCO2/月")
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig11_序列分解.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)

    # SARIMA 拟合（简化参数，保证稳定收敛）
    # 【初学者】order=(p,d,q)，seasonal_order=(P,D,Q,s)；本项目普通和季节阶数均为 1，周期 s=12。
    # 【参数拆解】p=1 用前期关系，d=1 做一次普通差分，q=1 建模前期误差的影响。
    # P、D、Q 是对应的季节项阶数，s=12 表示相隔 12 个月；这些阶数由作者固定，并非程序搜索。
    # 下面两个 False 放宽平稳性和可逆性约束，不代表保证收敛；季节分解结果也未作为模型输入。
    model = SARIMAX(ts, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                    enforce_stationarity=False, enforce_invertibility=False)
    # 【初学者】根据历史月序列估计模型参数；disp=False 不显示迭代日志，不等于保证收敛或预测准确。
    result: Any = model.fit(disp=False)

    # 预测未来 12 个月
    # 【初学者】从最后一个历史月份之后向前预测 12 步；一步对应一个月。
    forecast = result.get_forecast(steps=12)
    # 【初学者】取得未来各月的点预测序列，带有未来月份索引。
    forecast_mean = forecast.predicted_mean
    # 【初学者】取得默认 95% 模型区间的上下界；这里针对未来预测，不保证实际一定落入区间。
    conf_int = forecast.conf_int()

    # 【初学者】用字典创建二维表：字典键是列名，值是该列数据，各列长度需一致。
    forecast_out = pd.DataFrame({
        "date": forecast_mean.index,
        "forecast_ktco2": forecast_mean.values,
        "lower_95": conf_int.iloc[:, 0].values,
        "upper_95": conf_int.iloc[:, 1].values,
    })
    # 【初学者】将表格保存为 CSV；utf-8-sig 带编码标记，方便 Excel 识别中文；index=False 表示不额外写行索引。
    forecast_out.to_csv(os.path.join(OUT_DIR, "未来12个月预测结果.csv"), index=False, encoding="utf-8-sig")

    # 【初学者】创建整张图 fig 和坐标轴 ax；多子图时返回 axes 数组，figsize 单位为英寸。
    fig, ax = plt.subplots(figsize=(13, 6))
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    ax.plot(ts.index, ts.values, label="历史观测", color="black", linewidth=1.4)
    # 【初学者】把横纵坐标画成线图或指定类型图；color、marker、linewidth 控制外观。
    ax.plot(forecast_mean.index, forecast_mean.values, label="SARIMA 预测", color="#e74c3c", linewidth=2)
    # 【初学者】iloc 按位置取列：第 0 列为下界，第 1 列为上界；values 转成数组用于组装输出。
    ax.fill_between(conf_int.index, conf_int.iloc[:, 0], conf_int.iloc[:, 1],
                    color="#e74c3c", alpha=0.2, label="95% 置信区间")
    # 【初学者】画竖直参考线，区分历史数据与未来预测。
    ax.axvline(ts.index[-1], color="gray", linestyle="--", linewidth=0.8)
    # 【初学者】设置当前子图标题；fontsize 是字号，fontweight="bold" 表示加粗。
    ax.set_title("全球城市碳排放总量 SARIMA 预测（未来 12 个月）", fontsize=14, fontweight="bold")
    # 【初学者】设置横轴含义与单位。
    ax.set_xlabel("时间")
    # 【初学者】设置纵轴含义与单位。
    ax.set_ylabel("CO2 排放量（KtCO2/月）")
    # 【初学者】展示颜色或线条与数据类别之间的对应关系。
    ax.legend(fontsize=10)
    # 【初学者】添加辅助网格；alpha 越小越透明。
    ax.grid(alpha=0.3)
    # 【初学者】自动调整子图边距，减少标题与坐标标签互相遮挡。
    fig.tight_layout()
    # 【初学者】保存 PNG 图像；bbox_inches="tight" 尽量包住标题、坐标和图例。
    fig.savefig(os.path.join(OUT_DIR, "fig12_时间序列预测.png"), bbox_inches="tight")
    # 【初学者】关闭当前画布释放内存，批量画图时避免积累。
    plt.close(fig)

    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n[预测] 未来 12 个月排放量预测（KtCO2/月）：")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print(forecast_mean.round(1).to_string())


# ----------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------
# 【初学者】程序入口：按既定顺序组织各函数调用，把输入转换为最终输出。
def main():
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("=" * 60)
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("全球城市碳排放数据分析及可视化")
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("=" * 60)

    # 1. 清洗
    # 【初学者】声明后面的赋值写到模块全局变量；当前流程其实也可以传局部变量。
    global df_global
    # 【初学者】执行下载检查和清洗，接收后续分析共同使用的 DataFrame。
    df_global = load_and_clean()

    # 2. 描述性统计
    # 【初学者】元组解包：接收统计函数返回的城市总量和部门百分比，避免绘图时重复计算。
    city_total, sector_share = descriptive_stats(df_global)

    # 3. 可视化
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n[可视化] 正在生成图表...")
    # 【初学者】调用 viz_global_trend，使用前面准备的数据生成对应 PNG 图表。
    viz_global_trend(df_global)
    # 【初学者】调用 viz_city_ranking，使用前面准备的数据生成对应 PNG 图表。
    viz_city_ranking(city_total)
    # 【初学者】调用 viz_sector_composition，使用前面准备的数据生成对应 PNG 图表。
    viz_sector_composition(df_global, sector_share)
    # 【初学者】调用 viz_seasonality，使用前面准备的数据生成对应 PNG 图表。
    viz_seasonality(df_global)
    # 【初学者】调用 viz_country_compare，使用前面准备的数据生成对应 PNG 图表。
    viz_country_compare(df_global)
    # 【初学者】调用 viz_covid_impact，使用前面准备的数据生成对应 PNG 图表。
    viz_covid_impact(df_global)
    # 【初学者】调用 viz_heatmap，使用前面准备的数据生成对应 PNG 图表。
    viz_heatmap(df_global)

    # 4. 聚类
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n[聚类] 正在进行 KMeans 聚类分析...")
    # 【初学者】执行城市特征构造、KMeans 聚类和 PCA 展示，并保存聚类产出。
    cluster_analysis(df_global)

    # 5. 预测
    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n[预测] 正在进行时间序列预测...")
    # 【初学者】执行月度分解与 SARIMA 预测，并保存预测表和图。
    time_series_forecast(df_global)

    # 【初学者】向终端显示进度或结果；f 字符串中的大括号会替换成变量的实际值。
    print("\n完成！所有图表已保存至 outputs/ 目录。")


# 【初学者】直接运行此文件时才执行 main；被 import 时只定义函数及执行顶部配置。
if __name__ == "__main__":
    # 【初学者】进入本脚本的主流程。
    main()
