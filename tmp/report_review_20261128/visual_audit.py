from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,re
base=Path(__file__).parent
pages=json.loads((base/'pdf_pages.json').read_text(encoding='utf8'))
for p in pages:
    text=p['text']
    labels=re.findall(r'(?:CHƯƠNG[^\n]*|(?:Hình|Bảng)\s+\d+\.\d+[^\n]*|\d+\.\d+(?:\.\d+)*\s+[^\n]*)',text)
    print(f"PAGE {p['page']:03d} len={len(text):4d}: "+' | '.join(labels))
files=sorted((base/'render').glob('page-*.png'),key=lambda x:int(x.stem.split('-')[-1]))
for start in range(0,len(files),12):
    sheet=Image.new('RGB',(1320,1800),'#dddddd');draw=ImageDraw.Draw(sheet)
    for j,f in enumerate(files[start:start+12]):
        im=Image.open(f).convert('RGB');im.thumbnail((320,555))
        x=(j%4)*330+(330-im.width)//2;y=(j//4)*600+28
        sheet.paste(im,(x,y));draw.text(((j%4)*330+10,(j//4)*600+6),f'Page {start+j+1}',fill='black')
    sheet.save(base/f'contact-{start//12+1:02d}.jpg')
