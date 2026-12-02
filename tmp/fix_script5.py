from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
old="""two_col=None
for tbl in body.findall(q('tbl')):
 row=tbl.find(q('tr'))
 if row is not None and len(row.findall(q('tc')))==2 and text_of(tbl):
  two_col=tbl; break
if two_col is None: raise RuntimeError('No two-column source table found to preserve table styling')

def build_table(title,bookmark_name,headers,rows):
 original=deepcopy(two_col)
 # keep tblPr/tblGrid, replace all rows with clones of first existing row
 trs=original.findall(q('tr'))
 for tr in trs: original.remove(tr)
 template=two_col.find(q('tr'))
 for vals in [headers]+rows:
  tr=deepcopy(template)
  cells=tr.findall(q('tc'))
  if len(cells)!=2: raise RuntimeError('Unexpected source table row shape')
  for cell,val in zip(cells,vals):
   # retain cell properties and one paragraph's formatting, clear all other content
   for ch in list(cell):
    if ch.tag!=q('tcPr'): cell.remove(ch)
   para=ET.SubElement(cell,q('p'))
   run=ET.SubElement(para,q('r')); t=ET.SubElement(run,q('t')); t.text=val
  original.append(tr)
 return original"""
new="""two_col=None
for tbl in body.findall(q('tbl')):
 rows0=tbl.findall(q('tr'))
 if not rows0: continue
 cells=rows0[0].findall(q('tc'))
 heads=[''.join(x.text or '' for x in c.iter(q('t'))).strip() for c in cells]
 if heads==['Mã','Quy tắc'] and len(rows0)>1:
  two_col=tbl; break
if two_col is None: raise RuntimeError('No compact two-column source table found')

def set_cell_text(cell,val):
 oldp=cell.find(q('p'))
 para=deepcopy(oldp) if oldp is not None else ET.Element(q('p'))
 for ch in list(para):
  if ch.tag!=q('pPr'): para.remove(ch)
 oldrun=oldp.find(q('r')) if oldp is not None else None
 run=ET.Element(q('r'))
 if oldrun is not None and oldrun.find(q('rPr')) is not None: run.append(deepcopy(oldrun.find(q('rPr'))))
 t=ET.SubElement(run,q('t')); t.text=val; para.append(run)
 for ch in list(cell):
  if ch.tag!=q('tcPr'): cell.remove(ch)
 cell.append(para)

def build_table(title,bookmark_name,headers,rows):
 original=deepcopy(two_col)
 templates=original.findall(q('tr'))
 head_template=deepcopy(templates[0]); body_template=deepcopy(templates[1])
 # keep the existing table width, borders and grid; use compact report header/body rows.
 for tr in templates: original.remove(tr)
 for ridx,vals in enumerate([headers]+rows):
  tr=deepcopy(head_template if ridx==0 else body_template)
  cells=tr.findall(q('tc'))
  if len(cells)!=2: raise RuntimeError('Unexpected source table row shape')
  for cell,val in zip(cells,vals): set_cell_text(cell,val)
  original.append(tr)
 return original"""
assert old in s
p.write_text(s.replace(old,new),encoding='utf-8')
