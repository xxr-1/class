"""执行原工程的特征构造，保存教学用中间结果；不重跑聚类、不覆盖旧产出。"""
import ast
import json
import os
from pathlib import Path
import tempfile
import urllib.request
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent.parent
tree=ast.parse((root/'analysis.py').read_text(encoding='utf-8'))
city_info=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CITY_INFO' for t in n.targets))
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['ensure_data_file','load_and_clean','build_features']]
# 执行原函数本身；省去仅用于绘图与建模的模块导入，已存在的原始数据会被复用。
ns=dict(os=os,tempfile=tempfile,urllib=urllib,np=np,pd=pd,CITY_INFO=city_info,
        RAW_CSV=str(root/'data/carbon_cities_raw.csv'),DATA_DIR=str(root/'data'),DATA_URL='')
exec(compile(ast.Module(body=functions,type_ignores=[]),'analysis.py','exec'),ns)
df=ns['load_and_clean']()
feat=ns['build_features'](df)
std=feat.std(ddof=0)
scaled=(feat-feat.mean())/std.replace(0,1)
saved=pd.read_csv(root/'outputs/聚类结果.csv',index_col='city')
joined=df.merge(saved[['cluster']],left_on='city',right_index=True)
prof=joined.groupby(['cluster','sector']).value.sum().unstack()
prof=prof.div(prof.sum(axis=1),axis=0)
result={
 'provenance':'特征由当前 analysis.py 原函数计算；簇编号来自现有 outputs/聚类结果.csv，并非本次重新拟合。',
 'shape':list(feat.shape),'columns':feat.columns.tolist(),
 'means':feat.mean().to_dict(),'population_std':std.to_dict(),
 'examples':{c:dict(raw=feat.loc[c].to_dict(),standardized=scaled.loc[c].to_dict(),saved_cluster=int(saved.loc[c,'cluster'])) for c in ['Amsterdam','Beijing','Shanghai','Oslo']},
 'clusters':{str(c):g.index.tolist() for c,g in saved.groupby('cluster')},
 'cluster_shares':{str(c):row.to_dict() for c,row in prof.iterrows()},
}
(root/'.learning_work/cluster_trace.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
