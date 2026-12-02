from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("# Insert after acknowledgements, before original Chapter 1.\nchildren=list(body); thanksidx=children.index(thanks)\n# Insert the new front-matter paragraphs after the acknowledgements paragraph.\nfor offset,el in enumerate(insert,1): body.insert(thanksidx+offset,el)", "# Insert after the acknowledgements content and before the original Chapter 1.\nchapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))\ninsert_at=list(body).index(chapter1)\nfor offset,el in enumerate(insert): body.insert(insert_at+offset,el)")
p.write_text(s,encoding='utf-8')
