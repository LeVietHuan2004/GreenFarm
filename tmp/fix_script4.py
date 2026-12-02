from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("chapter1=next(p for p in paras() if text_of(p).startswith('CHƯƠNG 1'))", "chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))")
s=s.replace("chapter1=next(p for p in paras() if text_of(p).startswith('CHƯƠNG 1'))", "chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))")
p.write_text(s,encoding='utf-8')
