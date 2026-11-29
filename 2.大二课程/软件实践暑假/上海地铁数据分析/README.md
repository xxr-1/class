# 上海地铁数据分析及可视化（Python）

本项目面向 MetroFlow 数据集，完成数据清洗、描述性统计、客流时序规律、站点地图、K-Means 站点聚类及随机森林客流预测。主客流文件按块读取，因此可以处理远大于内存的 CSV。

## 数据与字段

官方数据集：[Figshare（DOI: 10.6084/m9.figshare.28844942）](https://doi.org/10.6084/m9.figshare.28844942)，参考代码：[Ariza-Sun/MetroFlow](https://github.com/Ariza-Sun/MetroFlow)。

将解压后的文件放到 `data/raw/`：

- `stationInfo.csv`：站点编号、名称、经纬度（项目已包含）
- `metroData_InOutFlow.csv`：`date,timeslot,startTime,endTime,station,inFlow,outFlow,...`
- `shanghai_weatherDaily.csv`：逐日天气（项目已包含）
- `workday_calendar.csv`：工作日标签（项目已包含）
- `metroData_ODFlow.csv`：可用于进一步 OD 网络分析，本基础流程不强制需要

由于官方压缩包约 1.2 GB，本仓库不复制完整客流数据。若未找到 `metroData_InOutFlow.csv`，程序会自动生成 35 天、302 站、30 分钟粒度的可复现模拟数据，只用于验证代码和展示方法，不能替代论文结论。

## 运行

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_analysis.py
```

使用官方数据：

```powershell
.\.venv\Scripts\python.exe run_analysis.py --flow data/raw/metroData_InOutFlow.csv --clusters 4
```

运行测试：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## 输出结果

`outputs/` 中会生成：

- `analysis_report.json`：数据质量、描述性指标、聚类轮廓系数、预测 MAE/RMSE/R²
- `descriptive_statistics.csv`、`daily_flow.csv`、`station_ranking.csv`
- `station_clusters.csv`、`flow_predictions.csv`
- `01_daily_flow.png`：日客流趋势
- `02_hourly_pattern.png`：工作日/非工作日小时曲线
- `03_cluster_profiles.png`：不同站点簇的客流形态
- `04_prediction.png`：测试集真实值与预测值
- `05_station_flow_map.html`：可缩放站点客流热力图与聚类地图

## 方法说明

1. 清洗日期、时段、站点和流量字段，剔除缺失、负流量及非法时段记录。
2. 分块计算“日期—小时”和“站点—小时”聚合，减少完整数据的内存占用。
3. 合并工作日和天气信息，对总客流、日均客流、高峰时段及站点排名进行统计。
4. 将每个站点的 24 小时进出站曲线归一化后做 K-Means，以识别居住型、就业型、综合型等时间模式；语义需结合曲线人工解释。
5. 按日期顺序进行 80%/20% 切分，使用小时、星期、工作日、周期编码及天气变量预测系统小时客流，避免随机切分造成时间泄漏。

引用：Sun P, Yang J, Huang Z, et al. *Human mobility datasets in the complex metro system of Shanghai*. Scientific Data, 2025, 12.
