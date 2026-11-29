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

import os
import tempfile
import urllib.request
from typing import Any

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.statespace.sarimax import SARIMAX

# ----------------------------------------------------------------------
# 全局配置
# ----------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
RAW_CSV = os.path.join(DATA_DIR, "carbon_cities_raw.csv")
DATA_URL = "https://datas.carbonmonitor.org/API/downloadFullDataset.php?source=carbon_cities"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110

# 部门名称映射
SECTOR_ZH = {
    "Power": "电力",
    "Industry": "工业",
    "Residential": "居民",
    "Ground Transport": "地面交通",
    "Aviation": "航空",
}
SECTOR_COLORS = {
    "Power": "#d62728",
    "Industry": "#7f7f7f",
    "Residential": "#1f77b4",
    "Ground Transport": "#2ca02c",
    "Aviation": "#ff7f0e",
}

# 城市 -> (国家, 洲) 映射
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
def ensure_data_file() -> None:
    """确保原始数据文件存在；如不存在则从 Carbon Monitor Cities 官方接口自动下载。"""
    if os.path.exists(RAW_CSV) and os.path.getsize(RAW_CSV) > 0:
        print(f"[数据] 已检测到本地数据文件：{RAW_CSV}")
        return

    print("[数据] 未检测到本地数据文件，开始自动下载 Carbon Monitor Cities 数据集...")
    print(f"[数据] 下载地址：{DATA_URL}")

    fd, tmp_path = tempfile.mkstemp(prefix="carbon_cities_", suffix=".csv", dir=DATA_DIR)
    os.close(fd)
    try:
        with urllib.request.urlopen(DATA_URL, timeout=120) as response, open(tmp_path, "wb") as f:
            total = int(response.headers.get("Content-Length", "0") or 0)
            downloaded = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    percent = downloaded / total * 100
                    print(f"\r[数据] 下载进度：{percent:5.1f}%", end="")
        if total:
            print()

        if os.path.getsize(tmp_path) == 0:
            raise RuntimeError("下载得到的文件为空，请检查网络或数据接口是否可用。")

        os.replace(tmp_path, RAW_CSV)
        print(f"[数据] 下载完成，已保存至：{RAW_CSV}")
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def load_and_clean():
    """加载原始数据并清洗，返回干净的 DataFrame。"""
    ensure_data_file()
    df = pd.read_csv(RAW_CSV)

    # (1) 删除完全为空的冗余列
    df = df.drop(columns=["Unnamed: 4"], errors="ignore")

    # (2) 日期解析（原格式 DD/MM/YYYY）
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    df = df.dropna(subset=["date"])

    # (3) 数值清洗
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    # (4) 去除重复行
    n_before = len(df)
    df = df.drop_duplicates()
    n_after = len(df)

    # (5) 异常值检查：负值视为异常（排放量不应为负），0 值保留（可能为数据缺失的真实下限）
    neg_mask = df["value"] < 0
    n_neg = int(neg_mask.sum())
    df = df[~neg_mask]

    # (6) 补充国家与洲信息
    country_map: dict[str, str] = {c: info[0] for c, info in CITY_INFO.items()}
    continent_map: dict[str, str] = {c: info[1] for c, info in CITY_INFO.items()}
    df["country"] = df["city"].map(country_map).fillna("未知")
    df["continent"] = df["city"].map(continent_map).fillna("未知")

    # (7) 衍生时间字段
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["year_month"] = df["date"].dt.to_period("M")

    print(f"[清洗] 原始 {n_before} 行 -> 去重后 {n_after} 行，剔除负值 {n_neg} 行 -> 最终 {len(df)} 行")
    return df


# ----------------------------------------------------------------------
# 2. 描述性统计
# ----------------------------------------------------------------------
def descriptive_stats(df):
    """计算并输出/保存描述性统计特征。"""
    stats_lines = []
    stats_lines.append("=" * 60)
    stats_lines.append("全球城市碳排放数据集 —— 描述性统计")
    stats_lines.append("=" * 60)
    stats_lines.append(f"记录总数：{len(df)}")
    stats_lines.append(f"城市数量：{df['city'].nunique()}（覆盖 {df['country'].nunique()} 个国家 / {df['continent'].nunique()} 个大洲）")
    stats_lines.append(f"排放部门：{df['sector'].nunique()} 个")
    stats_lines.append(f"时间范围：{df['date'].min().date()} ~ {df['date'].max().date()}")

    stats_lines.append("\n【总体排放量统计（KtCO2/天）】")
    stats_lines.append(df["value"].describe().round(3).to_string())

    stats_lines.append("\n【分部门排放量统计（KtCO2/天）】")
    sector_desc = df.groupby("sector")["value"].agg(["count", "mean", "std", "min", "median", "max", "sum"])
    sector_desc.columns = ["样本数", "均值", "标准差", "最小值", "中位数", "最大值", "总和"]
    stats_lines.append(sector_desc.round(3).to_string())

    stats_lines.append("\n【排放总量 TOP10 城市（2019-2026 累计，KtCO2）】")
    city_total = df.groupby("city")["value"].sum().sort_values(ascending=False)
    stats_lines.append(city_total.round(1).head(10).to_string())

    stats_lines.append("\n【排放总量 BOTTOM10 城市（2019-2026 累计，KtCO2）】")
    stats_lines.append(city_total.round(1).tail(10).to_string())

    # 部门占比
    stats_lines.append("\n【全球部门排放占比（%）】")
    sector_share = (df.groupby("sector")["value"].sum() / df["value"].sum() * 100).round(2)
    stats_lines.append(sector_share.to_string())

    text = "\n".join(stats_lines)
    print(text)
    with open(os.path.join(OUT_DIR, "描述性统计.txt"), "w", encoding="utf-8-sig") as f:
        f.write(text)

    # 保存各城市年度汇总表
    pivot = df.groupby(["city", "year"])["value"].sum().unstack()
    pivot.to_csv(os.path.join(OUT_DIR, "各城市年度排放汇总.csv"), encoding="utf-8-sig")

    # 保存分部门汇总表
    df.groupby(["sector", "year"])["value"].sum().unstack().to_csv(
        os.path.join(OUT_DIR, "各部门年度排放汇总.csv"), encoding="utf-8-sig")

    return city_total, sector_share


# ----------------------------------------------------------------------
# 3. 可视化
# ----------------------------------------------------------------------
def viz_global_trend(df):
    """图1：全球总排放的时间趋势（分部门堆叠面积图，月度）。"""
    monthly = df.groupby(["year_month", "sector"])["value"].sum().unstack().fillna(0)
    monthly.index = monthly.index.to_timestamp()
    monthly = monthly[[s for s in SECTOR_ZH if s in monthly.columns]]

    fig, ax = plt.subplots(figsize=(13, 6))
    ax.stackplot(monthly.index, *[monthly[s].values for s in monthly.columns],
                 labels=[SECTOR_ZH[s] for s in monthly.columns],
                 colors=[SECTOR_COLORS[s] for s in monthly.columns], alpha=0.9)
    ax.set_title("全球 45 城市碳排放总量月度趋势（分部门堆叠）", fontsize=15, fontweight="bold")
    ax.set_xlabel("时间")
    ax.set_ylabel("CO2 排放量（KtCO2/月）")
    ax.legend(loc="upper right", fontsize=9)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(alpha=0.3)
    # 标注疫情期（date2num 将日期转为 matplotlib 内部数值，与 datetime 轴一致）
    ax.axvspan(mdates.date2num(pd.Timestamp("2020-01-01")),
               mdates.date2num(pd.Timestamp("2020-12-31")),
               color="gray", alpha=0.15, label="COVID-19 疫情期")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig1_全球排放趋势.png"), bbox_inches="tight")
    plt.close(fig)


def viz_city_ranking(city_total):
    """图2：城市总排放排名（横向条形图）。"""
    top = city_total.sort_values(ascending=True).tail(15)
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ["#c0392b" if CITY_INFO.get(c, ("", ""))[0] == "中国" else "#3498db" for c in top.index]
    ax.barh(top.index, top.values, color=colors)
    ax.set_title("碳排放总量 TOP15 城市（2019-2026 累计）", fontsize=14, fontweight="bold")
    ax.set_xlabel("CO2 排放总量（KtCO2）")
    ax.grid(axis="x", alpha=0.3)
    handles = [plt.Rectangle((0, 0), 1, 1, color="#c0392b"), plt.Rectangle((0, 0), 1, 1, color="#3498db")]
    ax.legend(handles, ["中国城市", "其他国家城市"], loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig2_城市排放排名.png"), bbox_inches="tight")
    plt.close(fig)


def viz_sector_composition(df, sector_share):
    """图3：部门构成（环形图 + 各洲部门构成堆叠柱）。"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 环形图
    labels = [SECTOR_ZH.get(k, k) for k in sector_share.index]
    colors = [SECTOR_COLORS.get(k, "#999") for k in sector_share.index]
    axes[0].pie(sector_share.values, labels=labels, colors=colors, autopct="%.1f%%",
                startangle=90, wedgeprops=dict(width=0.45, edgecolor="w"))
    axes[0].set_title("全球部门排放构成", fontsize=14, fontweight="bold")

    # 各洲部门构成堆叠柱
    cont_sector = pd.crosstab(df["continent"], df["sector"], values=df["value"], aggfunc="sum")
    cont_sector = cont_sector.div(cont_sector.sum(axis=1), axis=0) * 100
    cont_sector = cont_sector[[s for s in SECTOR_ZH if s in cont_sector.columns]]
    cont_sector.plot(kind="bar", stacked=True, ax=axes[1],
                     color=[SECTOR_COLORS[s] for s in cont_sector.columns], width=0.6)
    axes[1].set_title("各大洲部门排放构成（%）", fontsize=14, fontweight="bold")
    axes[1].set_ylabel("占比（%）")
    axes[1].legend(title="部门", fontsize=8, labels=[SECTOR_ZH[s] for s in cont_sector.columns])
    axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=0)
    axes[1].grid(axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig3_部门构成.png"), bbox_inches="tight")
    plt.close(fig)


def viz_seasonality(df):
    """图4：季节性分析（分部门月度均值）。"""
    monthly_avg = df.groupby(["month", "sector"])["value"].mean().unstack()
    monthly_avg = monthly_avg[[s for s in SECTOR_ZH if s in monthly_avg.columns]]

    fig, ax = plt.subplots(figsize=(11, 6))
    for s in monthly_avg.columns:
        ax.plot(monthly_avg.index, monthly_avg[s], marker="o", label=SECTOR_ZH[s],
                color=SECTOR_COLORS[s], linewidth=2)
    ax.set_title("各部门排放的季节性特征（月度均值，KtCO2/天）", fontsize=14, fontweight="bold")
    ax.set_xlabel("月份")
    ax.set_ylabel("日均排放量（KtCO2/天）")
    ax.set_xticks(range(1, 13))
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig4_季节性分析.png"), bbox_inches="tight")
    plt.close(fig)


def viz_country_compare(df):
    """图5：国家对比（排放总量 TOP 国家 + 中国城市趋势）。"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    country_total = df.groupby("country")["value"].sum().sort_values(ascending=True)
    top_country = country_total.tail(10)
    axes[0].barh(top_country.index, top_country.values, color="#2c3e50")
    axes[0].set_title("国家排放总量 TOP10（2019-2026）", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("CO2 排放总量（KtCO2）")
    axes[0].grid(axis="x", alpha=0.3)

    # 中国城市月度趋势
    china = df[df["country"] == "中国"]
    china_month = china.groupby(["year_month"])["value"].sum()
    china_month.index = china_month.index.to_timestamp()
    axes[1].plot(china_month.index, china_month.values, color="#c0392b", linewidth=2)
    axes[1].set_title("中国 8 城市碳排放月度总量趋势", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("时间")
    axes[1].set_ylabel("CO2 排放量（KtCO2/月）")
    axes[1].grid(alpha=0.3)
    axes[1].xaxis.set_major_locator(mdates.YearLocator())
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig5_国家对比.png"), bbox_inches="tight")
    plt.close(fig)


def viz_covid_impact(df):
    """图6：疫情冲击分析（2020 各月相对 2019 同比变化）。"""
    pivot = df.groupby(["year", "month"])["value"].sum().reset_index()
    p2019 = pivot[pivot["year"] == 2019].set_index("month")["value"]
    p2020 = pivot[pivot["year"] == 2020].set_index("month")["value"]
    change = ((p2020 - p2019) / p2019 * 100).reindex(range(1, 13))

    fig, ax = plt.subplots(figsize=(11, 6))
    colors = ["#c0392b" if v < 0 else "#27ae60" for v in change.values]
    ax.bar(change.index, change.values, color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("COVID-19 疫情冲击：2020 年各月碳排放同比变化（%）", fontsize=14, fontweight="bold")
    ax.set_xlabel("月份")
    ax.set_ylabel("同比变化（%）")
    ax.set_xticks(range(1, 13))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig6_疫情冲击.png"), bbox_inches="tight")
    plt.close(fig)


def viz_heatmap(df):
    """图7：城市×年份排放热力图。"""
    pivot = df.groupby(["city", "year"])["value"].sum().unstack()
    pivot_log = np.log1p(pivot)  # 对数变换增强可读性

    fig, ax = plt.subplots(figsize=(12, 12))
    im = ax.imshow(pivot_log.values, aspect="auto", cmap="YlOrRd")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([str(int(c)) for c in pivot.columns], rotation=0)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=8)
    ax.set_title("各城市逐年碳排放热力图（对数变换）", fontsize=14, fontweight="bold")
    fig.colorbar(im, ax=ax, label="log(1 + 年排放量)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig7_城市热力图.png"), bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# 4. 聚类分析
# ----------------------------------------------------------------------
def build_features(df):
    """构造用于聚类的城市特征矩阵。"""
    feat = df.groupby("city").agg(
        total=("value", "sum"),
        daily_avg=("value", "mean"),
        daily_std=("value", "std"),
    )
    # 部门占比
    sect_pivot = df.pivot_table(index="city", columns="sector", values="value", aggfunc="sum")
    sect_pivot = sect_pivot.div(sect_pivot.sum(axis=1), axis=0)
    sect_pivot.columns = [f"share_{c}" for c in sect_pivot.columns]
    feat = feat.join(sect_pivot)

    # 排放趋势（用 2024 vs 2019 增长率衡量增长潜力）
    def growth(city):
        g = df[df["city"] == city]
        y19 = g[g["year"] == 2019]["value"].sum()
        y24 = g[g["year"] == 2024]["value"].sum()
        return (y24 - y19) / y19 if y19 > 0 else np.nan
    feat["growth"] = feat.index.map(growth)

    feat = feat.fillna(0)
    return feat


def cluster_analysis(df):
    """KMeans 聚类 + PCA 可视化。"""
    feat = build_features(df)
    X = feat.values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 肘部法则 + 轮廓系数确定最优 K
    inertias = []
    silhouettes = []
    K_range = range(2, 9)
    for k in K_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)  # pyright: ignore[reportArgumentType]
        labels_k = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, labels_k))

    cluster_metrics = pd.DataFrame({
        "K": list(K_range),
        "inertia": inertias,
        "silhouette_score": silhouettes,
    })
    cluster_metrics.to_csv(os.path.join(OUT_DIR, "聚类评估指标.csv"), index=False, encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(list(K_range), inertias, marker="o", color="#2c3e50", label="Inertia（越低越好）")
    ax2 = ax.twinx()
    ax2.plot(list(K_range), silhouettes, marker="s", color="#e74c3c", label="轮廓系数（越高越好）")
    ax.set_title("KMeans 聚类数选择：肘部法则与轮廓系数", fontsize=13, fontweight="bold")
    ax.set_xlabel("聚类数 K")
    ax.set_ylabel("簇内平方和（Inertia）")
    ax2.set_ylabel("轮廓系数（Silhouette Score）")
    ax.grid(alpha=0.3)
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="best")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig8_肘部法则.png"), bbox_inches="tight")
    plt.close(fig)

    # 选取 K=4（依据肘部 + 业务解释）
    K = 4
    km = KMeans(n_clusters=K, random_state=42, n_init=10)  # pyright: ignore[reportArgumentType]
    labels = km.fit_predict(X_scaled)
    feat["cluster"] = labels

    # PCA 降维可视化
    pca = PCA(n_components=2, random_state=42)
    X_pca = pca.fit_transform(X_scaled)
    feat["pc1"], feat["pc2"] = X_pca[:, 0], X_pca[:, 1]

    fig, ax = plt.subplots(figsize=(11, 8))
    palette = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12"]
    for cl in range(K):
        sub = feat[feat["cluster"] == cl]
        ax.scatter(sub["pc1"], sub["pc2"], s=90, c=palette[cl], label=f"簇 {cl}（{len(sub)} 城市）",
                   edgecolors="white", linewidth=0.6)
        for name, row in sub.iterrows():
            ax.annotate(name, (row["pc1"], row["pc2"]), fontsize=7,
                        xytext=(4, 4), textcoords="offset points")
    ax.set_title(f"城市碳排放特征 KMeans 聚类结果（K={K}，PCA 降维）", fontsize=14, fontweight="bold")
    ax.set_xlabel(f"主成分 1（解释方差 {pca.explained_variance_ratio_[0]*100:.1f}%）")
    ax.set_ylabel(f"主成分 2（解释方差 {pca.explained_variance_ratio_[1]*100:.1f}%）")
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig9_聚类PCA.png"), bbox_inches="tight")
    plt.close(fig)

    # 各簇部门构成剖面（雷达图）
    cluster_sector = df.merge(feat[["cluster"]], left_on="city", right_index=True)
    prof = cluster_sector.groupby(["cluster", "sector"])["value"].sum().unstack().fillna(0)
    prof = prof.div(prof.sum(axis=1), axis=0)
    prof = prof[[s for s in SECTOR_ZH if s in prof.columns]]

    fig, axes = plt.subplots(1, K, figsize=(4 * K, 4), subplot_kw=dict(polar=True))
    angles = np.linspace(0, 2 * np.pi, len(prof.columns), endpoint=False).tolist()
    angles += angles[:1]
    for i, cl in enumerate(sorted(prof.index)):
        values = prof.loc[cl].values.tolist()
        values += values[:1]
        ax = axes[i]
        ax.plot(angles, values, color=palette[cl], linewidth=2)
        ax.fill(angles, values, color=palette[cl], alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([SECTOR_ZH[s] for s in prof.columns], fontsize=8)
        ax.set_title(f"簇 {cl} 部门构成", fontsize=12, fontweight="bold")
        ax.set_ylim(0, 0.6)
    fig.suptitle("各聚类簇的部门排放结构剖面", fontsize=15, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig10_聚类剖面.png"), bbox_inches="tight")
    plt.close(fig)

    # 输出聚类结果
    cluster_out = feat[["cluster", "total", "daily_avg", "growth"]].sort_values("cluster")
    cluster_out.to_csv(os.path.join(OUT_DIR, "聚类结果.csv"), encoding="utf-8-sig")
    print("\n[聚类] 各簇成员：")
    for cl in sorted(feat["cluster"].unique()):
        members = feat[feat["cluster"] == cl].index.tolist()
        print(f"  簇 {cl}: {', '.join(members)}")
    return feat


# ----------------------------------------------------------------------
# 5. 时间序列预测
# ----------------------------------------------------------------------
def time_series_forecast(df):
    """对全球月度总排放做 SARIMA 预测。"""
    ts = df.groupby("year_month")["value"].sum()
    ts.index = ts.index.to_timestamp()
    ts = ts.asfreq("MS")

    # 分解趋势/季节/残差
    decomp = seasonal_decompose(ts, model="additive", period=12)
    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    decomp.observed.plot(ax=axes[0], color="black", linewidth=1.2)
    axes[0].set_title("观测序列")
    decomp.trend.plot(ax=axes[1], color="#e74c3c", linewidth=1.2)
    axes[1].set_title("趋势分量")
    decomp.seasonal.plot(ax=axes[2], color="#2ca02c", linewidth=1.2)
    axes[2].set_title("季节分量")
    decomp.resid.plot(ax=axes[3], color="#7f7f7f", linewidth=1)
    axes[3].set_title("残差分量")
    for ax in axes:
        ax.set_ylabel("KtCO2/月")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig11_序列分解.png"), bbox_inches="tight")
    plt.close(fig)

    # SARIMA 拟合（简化参数，保证稳定收敛）
    model = SARIMAX(ts, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                    enforce_stationarity=False, enforce_invertibility=False)
    result: Any = model.fit(disp=False)

    # 预测未来 12 个月
    forecast = result.get_forecast(steps=12)
    forecast_mean = forecast.predicted_mean
    conf_int = forecast.conf_int()

    forecast_out = pd.DataFrame({
        "date": forecast_mean.index,
        "forecast_ktco2": forecast_mean.values,
        "lower_95": conf_int.iloc[:, 0].values,
        "upper_95": conf_int.iloc[:, 1].values,
    })
    forecast_out.to_csv(os.path.join(OUT_DIR, "未来12个月预测结果.csv"), index=False, encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(13, 6))
    ax.plot(ts.index, ts.values, label="历史观测", color="black", linewidth=1.4)
    ax.plot(forecast_mean.index, forecast_mean.values, label="SARIMA 预测", color="#e74c3c", linewidth=2)
    ax.fill_between(conf_int.index, conf_int.iloc[:, 0], conf_int.iloc[:, 1],
                    color="#e74c3c", alpha=0.2, label="95% 置信区间")
    ax.axvline(ts.index[-1], color="gray", linestyle="--", linewidth=0.8)
    ax.set_title("全球城市碳排放总量 SARIMA 预测（未来 12 个月）", fontsize=14, fontweight="bold")
    ax.set_xlabel("时间")
    ax.set_ylabel("CO2 排放量（KtCO2/月）")
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig12_时间序列预测.png"), bbox_inches="tight")
    plt.close(fig)

    print("\n[预测] 未来 12 个月排放量预测（KtCO2/月）：")
    print(forecast_mean.round(1).to_string())


# ----------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------
def main():
    print("=" * 60)
    print("全球城市碳排放数据分析及可视化")
    print("=" * 60)

    # 1. 清洗
    global df_global
    df_global = load_and_clean()

    # 2. 描述性统计
    city_total, sector_share = descriptive_stats(df_global)

    # 3. 可视化
    print("\n[可视化] 正在生成图表...")
    viz_global_trend(df_global)
    viz_city_ranking(city_total)
    viz_sector_composition(df_global, sector_share)
    viz_seasonality(df_global)
    viz_country_compare(df_global)
    viz_covid_impact(df_global)
    viz_heatmap(df_global)

    # 4. 聚类
    print("\n[聚类] 正在进行 KMeans 聚类分析...")
    cluster_analysis(df_global)

    # 5. 预测
    print("\n[预测] 正在进行时间序列预测...")
    time_series_forecast(df_global)

    print("\n完成！所有图表已保存至 outputs/ 目录。")


if __name__ == "__main__":
    main()
