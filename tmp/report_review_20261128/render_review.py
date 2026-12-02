from pathlib import Path
import importlib.util,sys,os,shutil,json
from pypdf import PdfReader
base=Path(__file__).parent
rt=Path(r'C:/Users/LEGION/.cache/codex-runtimes/codex-primary-runtime/dependencies')
os.environ['PATH']=str(rt/'python')+os.pathsep+str(rt/'native/poppler/Library/bin')+os.pathsep+os.environ['PATH']
skill=Path(r'C:/Users/LEGION/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents')
spec=importlib.util.spec_from_file_location('packaged_render',skill/'render_docx.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def word_pdf(input_docx,lo_profile_dir,convert_tmp_dir,*args,**kwargs):
    dest=Path(convert_tmp_dir)/(Path(input_docx).stem+'.pdf')
    shutil.copy2(base/'source_snapshot.pdf',dest)
    return str(dest),'Read-only snapshot rendered through native Microsoft Word PDF export.'
mod.convert_to_pdf=word_pdf
sys.argv=['render_docx.py',str(base/'source_snapshot.docx'),'--output_dir',str(base/'render'),'--emit_pdf','--dpi','100']
mod.main()
reader=PdfReader(base/'source_snapshot.pdf')
pages=[{'page':i+1,'text':p.extract_text()} for i,p in enumerate(reader.pages)]
(base/'pdf_pages.json').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf8')
(base/'pdf_text.txt').write_text('\n'.join(f'=== PAGE {p["page"]} ===\n{p["text"]}' for p in pages),encoding='utf8')
print('Pages',len(pages))
