from pathlib import Path
import importlib.util,sys,os,shutil
base=Path(__file__).parent
rt=Path(r'C:/Users/LEGION/.cache/codex-runtimes/codex-primary-runtime/dependencies')
os.environ['PATH']=str(rt/'python')+os.pathsep+str(rt/'native/poppler/Library/bin')+os.pathsep+os.environ['PATH']
skill=Path(r'C:/Users/LEGION/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents')
spec=importlib.util.spec_from_file_location('packaged_render',skill/'render_docx.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
source=Path('D:/GreenFarm/output/report/GreenFarm_TaiLieuThamKhao_DeXuat_20261128.docx')
def word_pdf(input_docx,lo_profile_dir,convert_tmp_dir,*args,**kwargs):
    dest=Path(convert_tmp_dir)/(source.stem+'.pdf');shutil.copy2(base/'references_v2.pdf',dest)
    return str(dest),'Native Microsoft Word PDF export.'
mod.convert_to_pdf=word_pdf
sys.argv=['render_docx.py',str(source),'--output_dir',str(base/'references_render_v2'),'--emit_pdf','--dpi','110']
mod.main()
