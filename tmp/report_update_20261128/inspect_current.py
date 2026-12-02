from zipfile import ZipFile
from pathlib import Path
from lxml import etree as E
import json,hashlib
base=Path(__file__).parent;out=base/'images';out.mkdir(exist_ok=True)
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
with ZipFile(base/'source_snapshot.docx') as z:
 root=E.fromstring(z.read('word/document.xml'))
 rr=E.fromstring(z.read('word/_rels/document.xml.rels'))
 rels={r.get('Id'):r.get('Target') for r in rr}
 rows=[]
 for i,p in enumerate(root.findall('.//w:p',ns)):
  if 2000<i<2130:
   txt=''.join(p.xpath('.//w:t/text()',namespaces=ns));pics=p.xpath('.//a:blip/@r:embed',namespaces=ns)
   for k,rid in enumerate(pics):
    target=rels[rid];filename=f'p{i}-{k}-'+Path(target).name
    (out/filename).write_bytes(z.read('word/'+target))
    extent=p.xpath('.//*[local-name()="extent"]/@cx|.//*[local-name()="extent"]/@cy')
    rows.append({'p':i,'text':txt,'rid':rid,'path':str(out/filename),'extent':extent})
   if pics or txt.startswith('Hình 4.'):
    print(i,repr(txt),'pics',pics,'style',p.xpath('w:pPr/w:pStyle/@w:val',namespaces=ns),'pPr',E.tostring(p.find('w:pPr',ns),encoding='unicode')[-850:])
 (base/'images.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
print('IMAGE COUNT',len(rows))
