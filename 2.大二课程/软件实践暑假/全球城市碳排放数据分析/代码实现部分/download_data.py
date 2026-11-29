"""可选更新：默认另存文件，保护随作业附带的原始快照。"""
from pathlib import Path
from datetime import datetime
import hashlib
import json
import requests
import pandas as pd
from io import BytesIO

URL = 'https://datas.carbonmonitor.org/API/downloadFullDataset.php?source=carbon_cities'

if __name__ == '__main__':
    folder = Path(__file__).resolve().parent / 'data'
    folder.mkdir(exist_ok=True)
    response = requests.get(URL, timeout=120)
    response.raise_for_status()
    data = pd.read_csv(BytesIO(response.content))
    if not {'city', 'date', 'sector', 'value'}.issubset(data.columns):
        raise ValueError('返回内容不是预期数据，未保存。请到官网检查下载接口。')
    name = 'updated_' + datetime.now().strftime('%Y%m%d_%H%M%S')
    target = folder / (name + '.csv')
    target.write_bytes(response.content)
    metadata = {'url': URL, 'download_time': datetime.now().isoformat(),
                'sha256': hashlib.sha256(response.content).hexdigest(), 'rows': len(data)}
    target.with_suffix('.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print('已保存：', target)
    print('分析新文件：python analysis.py --input "' + str(target) + '" --output outputs_updated')
