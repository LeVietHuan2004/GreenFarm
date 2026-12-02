from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import json,re

base=Path(__file__).parent
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(base/'source_snapshot.docx') as z:
    root=E.fromstring(z.read('word/document.xml'))
    styles=E.fromstring(z.read('word/styles.xml'))
    lines=[]; records=[]
    for i,p in enumerate(root.findall('.//w:p',ns)):
        text=''.join(p.xpath('.//w:t/text()',namespaces=ns))
        style=p.xpath('w:pPr/w:pStyle/@w:val',namespaces=ns)
        images=len(p.xpath('.//w:drawing|.//w:pict',namespaces=ns))
        if text or images:
            lines.append(f'P{i:04d} [{style[0] if style else "normal"}] '+text+(f' [IMAGES:{images}]' if images else ''))
        records.append({'p':i,'text':text,'style':style,'images':images})
    (base/'extracted.txt').write_text('\n'.join(lines),encoding='utf8')
    (base/'paragraphs.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
    print('Paragraphs',len(records),'tables',len(root.findall('.//w:tbl',ns)),'media',len([n for n in z.namelist() if n.startswith('word/media/')]))
    print('Fields',root.xpath('//w:instrText/text()',namespaces=ns))
    print('Tracked changes',len(root.xpath('//w:ins|//w:del',namespaces=ns)))
    print('Sections',[E.tostring(x,encoding='unicode') for x in root.findall('.//w:sectPr',ns)])
    print('Headings and captions:')
    for r in records:
        if re.match(r'^(?:CHƯƠNG|Chương|\d+(?:\.\d+)+\.?\s|Hình\s|Bảng\s|TÀI LIỆU|Tài liệu|KẾT LUẬN|PHỤ LỤC)',r['text']):
            print(f"P{r['p']:04d} {r['style']} {r['text']}")
