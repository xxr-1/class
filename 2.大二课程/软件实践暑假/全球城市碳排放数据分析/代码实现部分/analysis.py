"""全球城市碳排放分析：按函数阅读即可，不需要数据库或 Web 框架。"""
from pathlib import Path
import argparse
import hashlib
import json
import html
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parent
SECTORS = ['Power', 'Industry', 'Residential', 'Ground Transport', 'Aviation']
NAMES = ['电力', '工业', '居民建筑', '地面交通', '航空']
COLORS = ['#d99c26', '#6459a8', '#399c83', '#4384bd', '#d56b6b']
plt.rcParams.update({'font.sans-serif': ['Microsoft YaHei', 'SimHei', 'DejaVu Sans'],
                     'axes.unicode_minus': False, 'figure.dpi': 130})


def clean_data(raw):
    """无效行删除并计数；冲突重复报错；不把缺失值或异常峰值改成零。"""
    required = ['city', 'date', 'sector', 'value']
    if not set(required).issubset(raw.columns):
        raise ValueError('CSV 必须含 city,date,sector,value 四列')
    d = raw[required].copy()
    quality = {'raw_rows': len(d), 'extra_columns_removed': list(set(raw.columns)-set(required))}
    for c in ['city', 'sector']:
        d[c] = d[c].astype('string').str.strip()
    # 官网使用 日/月/年，标准化后的 CSV 使用 年-月-日。
    dates = d.date.astype('string')
    d['date'] = pd.to_datetime(dates, format='%d/%m/%Y', errors='coerce').fillna(
        pd.to_datetime(dates, format='%Y-%m-%d', errors='coerce'))
    d['value'] = pd.to_numeric(d.value, errors='coerce')
    invalid = (d[required].isna().any(axis=1) | d.city.eq('') |
               ~d.sector.isin(SECTORS) | ~np.isfinite(d.value) | (d.value < 0))
    quality['invalid_rows_removed'] = int(invalid.sum())
    d = d.loc[~invalid].copy()
    quality['exact_duplicates_removed'] = int(d.duplicated().sum())
    d = d.drop_duplicates()
    if d.duplicated(['city', 'date', 'sector']).any():
        raise ValueError('同一城市、日期、部门出现不同排放值，请人工核对，不能直接求和。')
    d = d.sort_values(['city', 'date', 'sector']).reset_index(drop=True)
    quality.update(clean_rows=len(d), cities=d.city.nunique(), sectors=d.sector.nunique(),
                   date_start=str(d.date.min().date()), date_end=str(d.date.max().date()),
                   zero_values=int(d.value.eq(0).sum()))
    return d, quality


def daily_totals(d):
    """仅五部门齐全的城市日可合计；日历缺口保留 NaN。"""
    table = d.pivot(index=['city', 'date'], columns='sector', values='value').reindex(columns=SECTORS)
    totals = table.sum(axis=1, min_count=5).rename('value').reset_index()
    calendar = pd.MultiIndex.from_product([sorted(d.city.unique()),
        pd.date_range(d.date.min(), d.date.max())], names=['city', 'date'])
    return totals.set_index(['city', 'date']).reindex(calendar).reset_index()


def full_year(daily):
    """只使用所有城市每天完整的最近一个自然年，杜绝部分年度排名。"""
    for year in sorted(daily.date.dt.year.unique(), reverse=True):
        part = daily[daily.date.dt.year.eq(year)]
        expected = len(pd.date_range(f'{year}-01-01', f'{year}-12-31'))
        if part.groupby('city').value.count().eq(expected).all():
            return int(year)
    raise ValueError('没有覆盖所有城市的完整自然年，不能生成公平的年度比较。')


def cluster_cities(sector_year, daily, year, out):
    """用五部门占比聚类，避免排放量大的城市支配距离。"""
    shares = sector_year.div(sector_year.sum(axis=1), axis=0)
    scores, models = [], {}
    for k in range(2, min(7, len(shares))):
        model = KMeans(n_clusters=k, random_state=42, n_init=20).fit(shares)
        if len(set(model.labels_)) < k:
            continue
        scores.append({'k': k, 'silhouette': silhouette_score(shares, model.labels_)})
        models[k] = model
    score_df = pd.DataFrame(scores)
    if score_df.empty:
        raise ValueError('城市排放结构差异不足，无法聚类。')
    k = int(score_df.loc[score_df.silhouette.idxmax(), 'k'])
    result = shares.copy()
    result['cluster'] = models[k].labels_ + 1
    result['annual_ktCO2'] = sector_year.sum(axis=1)
    result.to_csv(out/'city_clusters.csv', encoding='utf-8-sig')
    score_df.to_csv(out/'cluster_scores.csv', index=False)
    centers = result.groupby('cluster')[SECTORS].mean()
    return result, centers, {'k': k, 'silhouette': float(score_df.silhouette.max()),
                            'features': 'five sector annual shares', 'year': year}


def predict_city(daily, city, out):
    """最后 60 日滚动单步回测：预测当天仅使用前一天及以前的真实值。"""
    s = daily.loc[daily.city.eq(city)].set_index('date').value.sort_index()
    if len(s) < 180 or s.isna().any():
        raise ValueError('预测城市须至少有 180 天且日总量连续完整。')
    x = pd.DataFrame({'target': s, 'lag1': s.shift(1), 'lag7': s.shift(7),
                      'lag14': s.shift(14), 'mean7': s.shift(1).rolling(7).mean()})
    x['weekday'] = x.index.dayofweek
    x['month'] = x.index.month
    x = x.dropna()
    train, test = x.iloc[:-60], x.iloc[-60:]
    features = list(x.columns[1:])
    model = RandomForestRegressor(n_estimators=100, max_depth=10,
                                  min_samples_leaf=3, random_state=42, n_jobs=-1)
    model.fit(train[features], train.target)
    result = pd.DataFrame({'actual': test.target, 'last_week': test.lag7,
                           'random_forest': model.predict(test[features])})
    scores = []
    for name in ['last_week', 'random_forest']:
        scores.append({'model': name, 'MAE': mean_absolute_error(result.actual,result[name]),
                       'RMSE': np.sqrt(mean_squared_error(result.actual,result[name])),
                       'R2': r2_score(result.actual,result[name])})
    metrics = pd.DataFrame(scores)
    result.to_csv(out/'prediction.csv', encoding='utf-8-sig')
    metrics.to_csv(out/'prediction_metrics.csv', index=False)
    pd.Series(model.feature_importances_, index=features, name='importance').to_csv(out/'feature_importance.csv')
    return result, metrics, {'city': city, 'train_end': str(train.index.max().date()),
            'test_start': str(test.index.min().date()), 'test_end': str(test.index.max().date()),
            'mode': 'rolling one-day-ahead; historical actual observations available each day'}


def save_chart(fig, out, name):
    fig.tight_layout()
    fig.savefig(out/f'{name}.png', bbox_inches='tight')
    plt.close(fig)


def make_charts(d, daily, year, sector_year, clusters, centers, pred, metrics, city, out):
    annual = sector_year.sum(axis=1).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    (annual.head(15).sort_values()/1000).plot.barh(ax=ax, color='#399c83')
    ax.set(title=f'{year} 年样本城市排放前 15 名', xlabel='年排放量（MtCO2）', ylabel='')
    save_chart(fig,out,'01_city_ranking')

    fig, ax = plt.subplots(figsize=(10, 5))
    monthly = daily.pivot(index='date',columns='city',values='value').resample('MS').mean()
    monthly[annual.head(5).index].plot(ax=ax)
    ax.set(title='高排放样本城市月均日排放趋势', xlabel='日期', ylabel='月均日排放（ktCO2/日）')
    save_chart(fig,out,'02_monthly_trend')

    fig, ax = plt.subplots(figsize=(10, 5))
    shares = sector_year.div(sector_year.sum(axis=1),axis=0)
    shares.loc[annual.head(12).index].rename(columns=dict(zip(SECTORS,NAMES))).plot.bar(
        stacked=True,ax=ax,color=COLORS)
    ax.set(title=f'{year} 年前 12 个样本城市部门结构', xlabel='', ylabel='排放占比')
    ax.tick_params(axis='x',rotation=35)
    ax.legend(loc='upper left',bbox_to_anchor=(1,1))
    save_chart(fig,out,'03_sector_structure')

    fig, ax = plt.subplots(figsize=(10, 4))
    h = daily[daily.city.eq(city)].pivot_table(index=daily.date.dt.year,
          columns=daily.date.dt.month, values='value',aggfunc='mean')
    im=ax.imshow(h,aspect='auto',cmap='YlOrRd')
    ax.set(xticks=range(len(h.columns)),xticklabels=h.columns,yticks=range(len(h.index)),
           yticklabels=h.index,title=f'{city} 月均日排放热力图',xlabel='月份',ylabel='年份')
    fig.colorbar(im,ax=ax,label='ktCO2/日（空白为无数据）')
    save_chart(fig,out,'04_month_heatmap')

    fig, ax = plt.subplots(figsize=(9, 4))
    chosen=daily[daily.date.dt.year.eq(year) & daily.city.isin(annual.head(5).index)].copy()
    chosen['weekday']=chosen.date.dt.dayofweek
    chosen.pivot_table(index='weekday',columns='city',values='value',aggfunc='mean').plot(ax=ax,marker='o')
    ax.set(xticks=range(7),xticklabels=['一','二','三','四','五','六','日'],
           title=f'{year} 年星期模式（未区分法定节假日）',xlabel='星期',ylabel='平均日排放（ktCO2/日）')
    save_chart(fig,out,'05_weekday_pattern')

    fig, ax = plt.subplots(figsize=(9, 4))
    centers.rename(columns=dict(zip(SECTORS,NAMES))).plot.bar(stacked=True,ax=ax,color=COLORS)
    ax.set(title=f'{year} 年 K-Means 各类平均部门占比',xlabel='类别编号（无高低含义）',ylabel='占比')
    ax.legend(loc='upper left',bbox_to_anchor=(1,1))
    save_chart(fig,out,'06_cluster_profiles')

    fig, ax = plt.subplots(figsize=(10, 4))
    pred.rename(columns={'actual':'真实值','last_week':'上周同日基线','random_forest':'随机森林'}).plot(ax=ax)
    ax.set(title=f'{city} 最后 60 日滚动单步回测',xlabel='日期',ylabel='日排放（ktCO2/日）')
    save_chart(fig,out,'07_prediction')

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.hist(annual/1000,bins=12,color='#4384bd',edgecolor='white')
    ax.axvline(annual.median()/1000,color='#c55',label='中位数',linestyle='--')
    ax.set(title=f'{year} 年城市年排放分布',xlabel='年排放量（MtCO2）',ylabel='城市数量')
    ax.legend()
    save_chart(fig,out,'08_distribution')


def dashboard(d, daily, quality, year, metrics, out):
    """单个离线 HTML，内嵌 Plotly；下拉选择城市、缩放时间、隐藏部门。"""
    fig=go.Figure()
    cities=sorted(d.city.unique())
    for i, city in enumerate(cities):
        part=d[d.city.eq(city)].pivot(index='date',columns='sector',values='value').resample('MS').mean()
        for sector,color,name in zip(SECTORS,COLORS,NAMES):
            fig.add_trace(go.Scatter(x=part.index,y=part[sector],name=name,
                          line={'color':color},visible=i==0))
    buttons=[dict(label=c,method='update',args=[{'visible':[j//5==i for j in range(len(cities)*5)]},
               {'title':{'text':c+' 各部门月均日排放'}}]) for i,c in enumerate(cities)]
    fig.update_layout(title=cities[0]+' 各部门月均日排放',height=480,
        updatemenus=[dict(buttons=buttons,x=1,y=1.2)],template='plotly_white',
        yaxis_title='ktCO2/日',xaxis=dict(rangeslider=dict(visible=True)),margin=dict(t=85))
    interactive=fig.to_html(full_html=False,include_plotlyjs=True)
    captions=['城市年度排名','月均日排放趋势','部门排放结构','月份热力图',
              '星期排放模式','城市聚类特征','预测与基线对比','城市排放分布']
    cards=''.join(f'<figure><img src="{p.name}" alt="{caption}"><figcaption>{caption}</figcaption></figure>'
                  for p,caption in zip(sorted(out.glob('0*.png')),captions))
    metric_view=metrics.copy()
    metric_view['model']=metric_view['model'].replace({'last_week':'上周同日基线','random_forest':'随机森林'})
    metric_view=metric_view.rename(columns={'model':'方法'})
    page=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>全球城市碳排放分析</title>
    <style>body{{font-family:Microsoft YaHei,sans-serif;background:#f2f6f5;color:#20332e;margin:0}}
    main{{max-width:1180px;margin:auto;padding:32px}}h1{{font-size:32px}}.note,section,figure{{background:white;padding:22px;border-radius:12px;margin:18px 0}}
    .grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}img{{width:100%}}table{{border-collapse:collapse}}td,th{{padding:9px;border-bottom:1px solid #ddd}}@media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}</style>
    <main><h1>全球城市碳排放数据分析</h1><p>{quality['cities']} 个样本城市 · 5 个部门 · {quality['clean_rows']:,} 条真实记录</p>
    <div class="note">数据日期：{quality['date_start']} 至 {quality['date_end']}。完整年度比较采用 {year} 年。
    官网下载的城市样本不等于所有全球城市，合计不能称为全球排放总量。数据来自 Carbon Monitor Cities，单位 ktCO2。
    <br>下拉选择城市；拖动下方时间条；点击图例开关部门。网页可离线使用。</div>
    <section>{interactive}</section><h2>分析图表</h2><div class="grid">{cards}</div>
    <section><h2>预测评估</h2>{metric_view.round(4).to_html(index=False)}
    <p>MAE、RMSE 单位 ktCO2/日，越小越好；R² 可为负。最后 60 日为按时间留出的测试集；每日允许使用前一日已观测值，属于滚动单步回测，不能解释为提前 60 日预测。</p></section>
    <p>来源：<a href="https://cities.carbonmonitor.org/">Carbon Monitor Cities</a>。方法论文 DOI: 10.1038/s41597-022-01657-z。</p></main></html>'''
    (out/'dashboard.html').write_text(page,encoding='utf-8')


def run(input_path, out, city='Shanghai'):
    out.mkdir(parents=True, exist_ok=True)
    d,quality=clean_data(pd.read_csv(input_path))
    if city not in set(d.city):
        raise ValueError(f'未找到城市 {city}，请使用 --city 指定 CSV 中的英文名称。')
    daily=daily_totals(d)
    quality['missing_city_days']=int(daily.value.isna().sum())
    quality['sha256']=hashlib.sha256(input_path.read_bytes()).hexdigest()
    year=full_year(daily)
    annual_data=d[d.date.dt.year.eq(year)]
    sector_year=annual_data.pivot_table(index='city',columns='sector',values='value',aggfunc='sum').reindex(columns=SECTORS)
    annual=sector_year.sum(axis=1).sort_values(ascending=False)
    annual.rename('annual_ktCO2').to_csv(out/'annual_city_ranking.csv',encoding='utf-8-sig')
    sector_year.to_csv(out/'annual_sector_totals.csv',encoding='utf-8-sig')
    d.to_csv(out/'clean_data.csv.gz',index=False,compression='gzip')
    daily.to_csv(out/'daily_city_total.csv.gz',index=False,compression='gzip')
    daily.groupby('city').value.describe().to_csv(out/'descriptive_statistics.csv',encoding='utf-8-sig')
    # 同期比较只比较两个年份都存在的月日，排除闰日差异。
    latest=int(d.date.dt.year.max())
    current=daily[daily.date.dt.year.eq(latest)].copy()
    previous=daily[daily.date.dt.year.eq(latest-1)].copy()
    for part in [current,previous]:
        part['month_day']=part.date.dt.strftime('%m-%d')
    paired=current.merge(previous,on=['city','month_day'],suffixes=('_now','_before')).dropna(subset=['value_now','value_before'])
    comparison=paired.groupby('city').agg(current_kt=('value_now','sum'),previous_kt=('value_before','sum'),matched_days=('month_day','size'))
    comparison['change_pct']=(comparison.current_kt/comparison.previous_kt.replace(0,np.nan)-1)*100
    comparison.to_csv(out/'same_period_comparison.csv',encoding='utf-8-sig')
    # IQR 标记只供复核，季节高值不自动删除。
    q1=d.groupby(['city','sector']).value.transform(lambda x:x.quantile(.25))
    q3=d.groupby(['city','sector']).value.transform(lambda x:x.quantile(.75))
    flags=d[(d.value<q1-1.5*(q3-q1)) | (d.value>q3+1.5*(q3-q1))]
    flags.to_csv(out/'outlier_review.csv',index=False,encoding='utf-8-sig')
    quality['iqr_flags_retained']=len(flags)
    clusters,centers,cluster_info=cluster_cities(sector_year,daily,year,out)
    pred,metrics,pred_info=predict_city(daily,city,out)
    make_charts(d,daily,year,sector_year,clusters,centers,pred,metrics,city,out)
    dashboard(d,daily,quality,year,metrics,out)
    summary={'quality':quality,'full_year':year,'annual_total_kt':float(annual.sum()),
        'annual_median_kt':float(annual.median()),'annual_top5':annual.head().to_dict(),
        'sector_shares':(sector_year.sum()/sector_year.sum().sum()).to_dict(),
        'cluster':cluster_info,'prediction':pred_info,'metrics':metrics.to_dict(orient='records')}
    (out/'analysis_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    print('完成，打开 outputs/dashboard.html 查看结果。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=ROOT/'data'/'carbonmonitor_cities.csv')
    parser.add_argument('--output',type=Path,default=ROOT/'outputs')
    parser.add_argument('--city',default='Shanghai',help='预测和热力图的城市英文名称')
    args=parser.parse_args()
    run(args.input,args.output,args.city)
