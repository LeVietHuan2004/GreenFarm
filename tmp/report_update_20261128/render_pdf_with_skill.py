from pathlib import Path
import importlib.util,sys,os,shutil,json
from pypdf import PdfReader
docx,pdf,out=map(lambda v:Path(v).resolve(),sys.argv[1:4])
rt=Path(r'C:/Users/LEGION/.cache/codex-runtimes/codex-primary-runtime/dependencies')
os.environ['PATH']=str(rt/'python')+os.pathsep+str(rt/'native/poppler/Library/bin')+os.pathsep+os.environ['PATH']
skill=Path(r'C:/Users/LEGION/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents')
spec=importlib.util.spec_from_file_location('packaged_render',skill/'render_docx.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def native_pdf(input_docx,lo_profile_dir,convert_tmp_dir,*args,**kwargs):
    dest=Path(convert_tmp_dir)/(docx.stem+'.pdf');shutil.copy2(pdf,dest)
    return str(dest),'Native Word PDF export for Windows, supplied to packaged renderer.'
mod.convert_to_pdf=native_pdf
sys.argv=['render_docx.py',str(docx),'--output_dir',str(out),'--emit_pdf','--dpi','100']
mod.main()
reader=PdfReader(pdf)
pages=[{'page':i+1,'text':p.extract_text()} for i,p in enumerate(reader.pages)]
(out/'pages.json').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf8')
print('Pages:',len(pages))
