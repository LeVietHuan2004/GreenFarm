from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image,ImageDraw,ImageChops
import json,re,collections,sys
base=Path(__file__).parent;out=base/(sys.argv[1] if len(sys.argv)>1 else 'updated_render_v2')
pages=json.loads((out/'pages.json').read_text(encoding='utf8'))
baseline=json.loads((base/'baseline_render/pages.json').read_text(encoding='utf8'))
with ZipFile('D:/GreenFarm/output/report/GreenFarm_BaoCao_Chuong_1_6_DaCapNhat.docx') as z:
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    root=E.fromstring(z.read('word/document.xml'))
    allp=root.findall('.//w:p',ns);texts=[''.join(p.xpath('.//w:t/text()',namespaces=ns)) for p in allp]
    captexts=[t for t in texts if re.match(r'^Hình 4\.\d+\.',t)]
    capnums=[int(re.match(r'^Hình 4\.(\d+)\.',t)[1]) for t in captexts]
    assert capnums==list(range(1,26)),capnums
    refindex=texts.index('TÀI LIỆU THAM KHẢO')
    cites=set(int(x) for t in texts[:refindex] for x in re.findall(r'\[(\d+)\]',t))
    refs=set(int(re.match(r'\[(\d+)\]',t)[1]) for t in texts[refindex+1:] if re.match(r'\[(\d+)\]',t))
    assert cites==refs==set(range(1,18)),(cites,refs)
    for p in allp:
        if re.match(r'^Hình 4\.\d+\.', ''.join(p.xpath('.//w:t/text()',namespaces=ns))):
            assert p.getprevious().xpath('.//w:drawing',namespaces=ns)
    rels=E.fromstring(z.read('word/_rels/document.xml.rels'));rmap={r.get('Id'):r for r in rels}
    for h in root.xpath('//w:hyperlink[@r:id]',namespaces=ns):assert h.get('{'+ns['r']+'}id') in rmap
    print('PASS: captions 4.1-4.25, 17 cited references, each caption follows image, hyperlink relationships resolve')
    # Ensure no source image is removed or replaced.
    with ZipFile(base/'source_snapshot.docx') as src:
        for n in src.namelist():
            if n.startswith('word/media/'):assert src.read(n)==z.read(n),n
    for p in pages:
        labels=re.findall(r'(?:CHƯƠNG[^\n]*|Hình\s+4\.\d+[^\n]*|TÀI LIỆU THAM KHẢO)',p['text'])
        if labels:print('PAGE',p['page'],' | '.join(labels))
    differences=[]
    for i in range(min(len(pages),len(baseline))):
        a=Image.open(base/f'baseline_render/page-{i+1}.png').convert('RGB')
        b=Image.open(out/f'page-{i+1}.png').convert('RGB')
        if a.size!=b.size or ImageChops.difference(a,b).getbbox():differences.append(i+1)
    print('Same-index changed pages:',differences)
    print('Baseline pages',len(baseline),'Final pages',len(pages))
    # Sheets are an overview; full pages are retained for detailed inspection.
    files=sorted(out.glob('page-*.png'),key=lambda x:int(x.stem.split('-')[-1]))
    for start in range(0,len(files),12):
        sheet=Image.new('RGB',(1320,1800),'#dddddd');d=ImageDraw.Draw(sheet)
        for j,f in enumerate(files[start:start+12]):
            im=Image.open(f).convert('RGB');im.thumbnail((320,555));x=(j%4)*330+(330-im.width)//2;y=(j//4)*600+28
            sheet.paste(im,(x,y));d.text(((j%4)*330+10,(j//4)*600+6),f'Page {start+j+1}',fill='black')
        sheet.save(base/f'final-contact-{start//12+1:02d}.jpg')
    (base/'qa_summary.json').write_text(json.dumps({'pages':len(pages),'baseline_pages':len(baseline),'changed_same_index_pages':differences,'chapter4_caption_count':25,'references':17,'media_preserved':True},indent=2),encoding='utf8')
