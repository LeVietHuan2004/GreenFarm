from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import json,re,collections
base=Path(__file__).parent
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'};W='{'+ns['w']+'}'
lock=json.loads(Path('D:/GreenFarm/frontend/package-lock.json').read_text(encoding='utf8'))
print('LOCK VERSIONS')
for p in ['next','react','typescript','tailwindcss','@tanstack/react-query','axios','zustand','react-hook-form','zod']:
    print(p,lock['packages'].get('node_modules/'+p,{}).get('version'))
with ZipFile(base/'source_snapshot.docx') as z:
    root=E.fromstring(z.read('word/document.xml'));styles=E.fromstring(z.read('word/styles.xml'))
    sm={s.get(W+'styleId'):s for s in styles.findall('w:style',ns)}
    def level_style(key,seen=None):
        seen=set() if seen is None else seen
        if key not in sm or key in seen:return None
        seen.add(key);s=sm[key]
        val=s.find('w:pPr/w:outlineLvl',ns)
        if val is not None:return val.get(W+'val')
        val=s.find('w:basedOn',ns)
        return level_style(val.get(W+'val'),seen) if val is not None else None
    allp=root.findall('.//w:p',ns)
    print('HEADINGS SAMPLES')
    for i,p in enumerate(allp):
        text=''.join(p.xpath('.//w:t/text()',namespaces=ns));m=re.match(r'^(\d+(?:\.\d+)+)\s',text)
        if m and (i<450 or i>2000):
            sid=p.xpath('w:pPr/w:pStyle/@w:val',namespaces=ns)
            direct=p.find('w:pPr/w:outlineLvl',ns)
            lvl=direct.get(W+'val') if direct is not None else level_style(sid[0] if sid else 'Normal')
            print(i,text,'style',sid,'outline',lvl)
    print('HEADER FOOTER MEMBERS',[n for n in z.namelist() if re.search(r'word/(header|footer)\d+\.xml',n)])
    for n in z.namelist():
        if re.search(r'word/(header|footer)\d+\.xml',n):print(n,z.read(n).decode('utf8')[:1600])
    for kind in ['Hình','Bảng']:
        labels=[]
        for p in allp:
            t=''.join(p.xpath('.//w:t/text()',namespaces=ns));m=re.match(kind+r'\s+(\d+)\.(\d+)\.?\s',t)
            if m:labels.append((int(m[1]),int(m[2])))
        print(kind,'count',len(labels),'duplicates',[x for x,n in collections.Counter(labels).items() if n>1])
        for ch in sorted(set(x[0] for x in labels)):
            nums=[x[1] for x in labels if x[0]==ch]
            print('chapter',ch,'min',min(nums),'max',max(nums),'missing',sorted(set(range(1,max(nums)+1))-set(nums)))
    print('CAPTION_STYLE_USAGE',collections.Counter((p.xpath('w:pPr/w:pStyle/@w:val',namespaces=ns) or ['normal'])[0] for p in allp if re.match(r'^(Hình|Bảng)\s+\d+\.\d+', ''.join(p.xpath('.//w:t/text()',namespaces=ns)))))
    print('SECTIONS',len(root.findall('.//w:sectPr',ns)))
