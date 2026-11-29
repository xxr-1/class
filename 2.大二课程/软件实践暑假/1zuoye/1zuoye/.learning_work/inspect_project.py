"""读取本地数据核对讲解中使用的事实，不修改原始数据或旧输出。"""
from pathlib import Path
import json
import pandas as pd
import zipfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent.parent
df = pd.read_csv(root / 'data/carbon_cities_raw.csv')
dates = pd.to_datetime(df['date'], format='%d/%m/%Y', errors='coerce')
v = pd.to_numeric(df['value'], errors='coerce')
result = {'rows':len(df), 'cities':df.city.nunique(), 'sectors':df.sector.nunique(),
          'dates':dates.nunique(), 'min_date':str(dates.min()),'max_date':str(dates.max()),
          'invalid_dates':int(dates.isna().sum()),'invalid_values':int(v.isna().sum()),
          'negative':int((v<0).sum()),'duplicates':int(df.drop(columns=['Unnamed: 4'],errors='ignore').duplicated().sum()),
          'city_department_date_duplicates':int(df.duplicated(['city','date','sector']).sum()),
          'record_mean':float(v.mean()),'sample_total':float(v.sum()),
          'china_cities':sorted(set(df.city)&{'Beijing','Chengdu','Chongqing','Hangzhou','Jinan','Nanjing','Qingdao','Shanghai'}),
          'sector_share':(df.groupby('sector').value.sum()/v.sum()*100).to_dict(),
          'months':dates.dt.to_period('M').nunique()}
city = df.groupby('city').value.agg(['sum','mean','count'])
result['city_record_counts'] = sorted(city['count'].unique().tolist())
result['top_city'] = city['sum'].nlargest(3).to_dict()
result['china_count_actual'] = len(result['china_cities'])
print(json.dumps(result, ensure_ascii=False, indent=2))
(root/'.learning_work/data_facts.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for doc in root.glob('*.docx'):
    if doc.name.startswith('~$'): continue
    with zipfile.ZipFile(doc) as z:
        tree=ET.fromstring(z.read('word/document.xml'))
        text='\n'.join(''.join(p.itertext()) for p in tree.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
    (root/'.learning_work'/f'{doc.stem}.txt').write_text(text,encoding='utf-8')
    print('已读取报告',doc.name,'文字长度',len(text))
