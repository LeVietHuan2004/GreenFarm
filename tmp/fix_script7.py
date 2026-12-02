from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
old="""chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))
insert_at=list(body).index(chapter1)
for offset,el in enumerate(insert): body.insert(insert_at+offset,el)"""
new="""chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))
# Remove only trailing empty paragraphs left between the acknowledgements and the new front matter.
children=list(body); insert_at=children.index(chapter1)
while insert_at>0 and children[insert_at-1].tag==q('p') and not text_of(children[insert_at-1]):
 body.remove(children[insert_at-1]); insert_at-=1
for offset,el in enumerate(insert): body.insert(insert_at+offset,el)"""
assert old in s
p.write_text(s.replace(old,new),encoding='utf-8')
