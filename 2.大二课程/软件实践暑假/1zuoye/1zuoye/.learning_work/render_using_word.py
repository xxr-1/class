"""当前机器无 LibreOffice，复用技能渲染器的栅格化步骤处理 Word 导出的 PDF。"""
from pathlib import Path
import importlib.util
import os
ROOT=Path(__file__).resolve().parent.parent
pdf=ROOT/'.learning_work/guide_qa.pdf'
assert pdf.exists() and pdf.stat().st_size>0
os.environ['PATH']='C:/Users/17292/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin'+os.pathsep+os.environ['PATH']
skill=Path('C:/Users/17292/.codex/plugins/cache/openai-primary-runtime/documents/26.903.11726/skills/documents/render_docx.py')
spec=importlib.util.spec_from_file_location('skill_renderer',skill)
renderer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)
# 只替换转换步骤：实际分页来自本机 Word，PNG 输出仍由技能渲染器生成。
renderer.convert_to_pdf=lambda *args,**kwargs:(str(pdf),{})
paths=renderer.rasterize(str(ROOT/'工程理解与答辩指南.docx'),str(ROOT/'.learning_work/render'),110,False,False)
print('Pages rendered:',len(paths))
