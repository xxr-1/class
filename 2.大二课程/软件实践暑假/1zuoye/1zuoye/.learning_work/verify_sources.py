"""验证注释未改变可执行代码，并在隔离路径核验两个原有报告的打包结果。"""
import ast
import importlib.util
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

root=Path(__file__).resolve().parent.parent
result=[]
for name in ['analysis.py','generate_team_report_docx.py','generate_research_report_docx.py']:
    before=(root/'.learning_work/original_sources'/name).read_text(encoding='utf-8-sig')
    after=(root/name).read_text(encoding='utf-8-sig')
    assert ast.dump(ast.parse(before),include_attributes=False)==ast.dump(ast.parse(after),include_attributes=False),name
    compile(after,str(root/name),'exec')
    result.append({'file':name,'ast_equal':True,'syntax_ok':True,'new_comment_lines':after.count('# 【')})
    if name!='analysis.py':
        spec=importlib.util.spec_from_file_location(name[:-3],root/name)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.DOCX_PATH=root/'.learning_work'/('check_'+name[:-3]+'.docx')
        module.main()
        with zipfile.ZipFile(module.DOCX_PATH) as z:
            assert z.testzip() is None
            members=z.namelist()
            for member in members:
                if member.endswith(('.xml','.rels')):ET.fromstring(z.read(member))
            images=[m for m in members if m.startswith('word/media/')]
            expected=12 if 'team' in name else 8
            assert len(images)==expected,(name,len(images))
            rels=ET.fromstring(z.read('word/_rels/document.xml.rels'))
            for rel in rels:
                assert 'word/'+rel.attrib['Target'] in members
        result[-1]['report_images']=len(images)
        result[-1]['report_xml_and_relationships_ok']=True
(root/'.learning_work/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
