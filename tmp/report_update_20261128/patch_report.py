from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from copy import deepcopy
from PIL import Image
from io import BytesIO
import json,re,hashlib

base=Path(__file__).parent
source=base/'source_snapshot.docx'
bibliography=Path('D:/GreenFarm/output/report/GreenFarm_TaiLieuThamKhao_DeXuat_20261128.docx')
output=Path('D:/GreenFarm/output/report/GreenFarm_BaoCao_Chuong_1_6_DaCapNhat.docx')
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'w':W,'r':R,'a':'http://schemas.openxmlformats.org/drawingml/2006/main','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
def tag(x):return '{'+W+'}'+x
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces=NS))
def element(parent,name,**attrs):
    n=parent.find('w:'+name,NS)
    if n is None:n=E.SubElement(parent,tag(name))
    for k,v in attrs.items():n.set(tag(k),str(v))
    return n
def ppr(p):
    n=p.find('w:pPr',NS)
    if n is None:n=E.Element(tag('pPr'));p.insert(0,n)
    return n
def set_text(p,value):
    nodes=p.xpath('.//w:t',namespaces=NS);assert nodes
    nodes[0].text=value
    for n in nodes[1:]:n.text=''
def formatted_run(value,italic=False,size=24,bold=False):
    run=E.Element(tag('r'));rp=E.SubElement(run,tag('rPr'))
    element(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='Times New Roman',cs='Times New Roman')
    element(rp,'color',val='000000');element(rp,'sz',val=size);element(rp,'szCs',val=size)
    if italic:element(rp,'i');element(rp,'iCs')
    if bold:element(rp,'b');element(rp,'bCs')
    t=E.SubElement(run,tag('t'));t.text=value
    return run

with ZipFile(source) as zin, ZipFile(bibliography) as zref:
    parts={i.filename:zin.read(i.filename) for i in zin.infolist()}
    root=E.fromstring(parts['word/document.xml']);body=root.find('w:body',NS)
    original_rels=E.fromstring(parts['word/_rels/document.xml.rels'])
    media_paths={r.get('Id'):'word/'+r.get('Target') for r in original_rels if '/image' in r.get('Type','')}
    original_ps=root.findall('.//w:p',NS)
    changes=[]
    caps=[p for p in original_ps if re.match(r'^Hình 4\.\d+\.',text(p))]
    captions=[
        'Giao diện trang chủ GreenFarm',
        'Giao diện danh sách sản phẩm và bộ lọc',
        'Giao diện chi tiết sản phẩm',
        'Giao diện đăng nhập khách hàng',
        'Giao diện giỏ hàng',
        'Giao diện danh sách sản phẩm yêu thích',
        'Giao diện quản lý địa chỉ nhận hàng',
        'Giao diện checkout và tổng tiền sau ưu đãi',
        'Giao diện hóa đơn mua hàng',
        'Giao diện chi tiết đơn hàng của khách hàng',
        'Giao diện đánh giá sản phẩm trong chi tiết đơn hàng',
        'Giao diện điểm tích lũy và lịch sử điểm thưởng',
        'Giao diện liên hệ và gửi yêu cầu hỗ trợ',
        'Giao diện trợ lý tư vấn GreenFarm',
        'Giao diện tổng quan và báo cáo kinh doanh',
        'Giao diện quản lý người dùng',
        'Giao diện quản lý danh mục',
        'Giao diện quản lý sản phẩm',
        'Giao diện quản lý voucher',
        'Giao diện tổng quan kho và cảnh báo tồn kho, hạn sử dụng',
        'Giao diện thêm nhà cung cấp',
        'Giao diện danh sách và bộ lọc đơn hàng của quản trị viên',
        'Giao diện quản lý vận đơn và lịch sử vận chuyển GHN',
        'Giao diện xử lý đơn hàng của nhân viên',
        'Giao diện đơn được phân công và thao tác giao hàng',
    ]
    assert len(caps)==len(captions)==25
    max_width=5943600
    for i,(p,label) in enumerate(zip(caps,captions),1):
        old=text(p);new=f'Hình 4.{i}. {label}'
        if p.xpath('.//w:drawing',namespaces=NS):
            cap=E.Element(tag('p'))
            # Keep image XML and all relationships, move only caption text into its own paragraph.
            for run in list(p):
                if run.tag!=tag('pPr') and run.xpath('.//w:t',namespaces=NS) and not run.xpath('.//w:drawing',namespaces=NS):
                    p.remove(run)
            p.addnext(cap)
        else:
            cap=p
            previous=cap.getprevious()
            while previous is not None and previous.tag==tag('p') and not text(previous).strip() and not previous.xpath('.//w:drawing|.//w:br[@w:type="page"]',namespaces=NS):
                candidate=previous.getprevious();previous.getparent().remove(previous);previous=candidate
        cp=ppr(cap)
        for child in list(cap):
            if child is not cp:cap.remove(child)
        element(cp,'pStyle',val='Caption');element(cp,'jc',val='center')
        element(cp,'ind',left=0,right=0,firstLine=0);element(cp,'keepNext',val=0);element(cp,'keepLines')
        element(cp,'outlineLvl',val=9);element(cp,'spacing',before=60,after=100,line=276,lineRule='auto')
        for x in cp.findall('w:pBdr',NS):cp.remove(x)
        cap.append(formatted_run(new,italic=True))
        imagep=cap.getprevious()
        assert imagep is not None and imagep.xpath('.//w:drawing',namespaces=NS),new
        ip=ppr(imagep);element(ip,'jc',val='center');element(ip,'ind',left=0,right=0,firstLine=0)
        element(ip,'keepNext');element(ip,'keepLines');element(ip,'spacing',before=60,after=0,line=240,lineRule='auto')
        rid=imagep.xpath('.//a:blip/@r:embed',namespaces=NS)[0]
        with Image.open(BytesIO(parts[media_paths[rid]])) as native:
            pixel_width,pixel_height=native.size
        for ext in imagep.xpath('.//wp:extent',namespaces=NS):
            cx,cy=int(ext.get('cx')),int(ext.get('cy'))
            new_cx=min(cx,max_width);new_cy=round(new_cx*pixel_height/pixel_width)
            if cx>max_width or abs((cx/cy)/(pixel_width/pixel_height)-1)>.01:
                ext.set('cx',str(new_cx));ext.set('cy',str(new_cy))
                for inner in imagep.xpath('.//a:xfrm/a:ext',namespaces=NS):
                    inner.set('cx',str(new_cx));inner.set('cy',str(new_cy))
                changes.append({'type':'restore_image_aspect_ratio_and_fit_width','figure':i,'old_size':[cx,cy],'new_size':[new_cx,new_cy]})
        for node in imagep.xpath('.//wp:docPr',namespaces=NS):node.set('descr',label)
        changes.append({'type':'caption','old':old,'new':new})

    def find_exact_prefix(prefix):
        matches=[p for p in original_ps if text(p).startswith(prefix)]
        assert len(matches)==1,(prefix,len(matches))
        return matches[0]
    def replace_prefix(prefix,old,new):
        p=find_exact_prefix(prefix);before=text(p);assert old in before
        after=before.replace(old,new,1);set_text(p,after)
        changes.append({'type':'citation','old':before,'new':after})
    replace_prefix('Frontend sử dụng thư mục gốc frontend,','Vercel [1].','Vercel [10].')
    replace_prefix('Backend được build từ Dockerfile tại gốc repository;','nghiệp vụ [2].','nghiệp vụ [11].')
    replace_prefix('GreenFarm dùng migration SQL có phiên bản do Flyway quản lý.','Migration đã chạy cần giữ ổn định; thay đổi tiếp theo được viết thành phiên bản mới.','Migration đã chạy cần giữ ổn định; thay đổi tiếp theo được viết thành phiên bản mới [12].')
    replace_prefix('Ảnh được lưu trên Cloudinary khi có cấu hình','database giữ đường dẫn.','database giữ đường dẫn [15].')
    replace_prefix('VNPAY hỗ trợ thanh toán trực tuyến, backend xác minh chữ ký callback;','sandbox phục vụ kiểm thử. GHN hỗ trợ giao nhận bên ngoài, tách với luồng phân công nhân viên giao nội bộ.','sandbox phục vụ kiểm thử [13]. GHN hỗ trợ giao nhận bên ngoài, tách với luồng phân công nhân viên giao nội bộ [14].')
    replace_prefix('Spring Boot Test và Testcontainers hỗ trợ kiểm thử backend,','gồm những tình huống cần MySQL thật.','gồm những tình huống cần MySQL thật [17].')
    # Cite the email provider where that implementation is already described; do not change report claims.
    replace_prefix('Thứ ba, gửi email phụ thuộc cấu hình dịch vụ.','Hóa đơn hỗ trợ Resend qua HTTPS,','Hóa đơn hỗ trợ Resend qua HTTPS [16],')

    # Append the verified reference paragraphs and carry over only their external hyperlink relationships.
    refroot=E.fromstring(zref.read('word/document.xml'))
    refrels=E.fromstring(zref.read('word/_rels/document.xml.rels'))
    relroot=E.fromstring(parts['word/_rels/document.xml.rels'])
    existing={x.get('Id') for x in relroot};nextid=1;relmap={}
    used=set(refroot.xpath('//w:hyperlink/@r:id',namespaces=NS))
    for rel in refrels:
        if rel.get('Id') not in used:continue
        while f'rId{nextid}' in existing:nextid+=1
        rid=f'rId{nextid}';existing.add(rid);newrel=deepcopy(rel);newrel.set('Id',rid);relroot.append(newrel);relmap[rel.get('Id')]=rid
    sect=body.find('w:sectPr',NS);assert sect is not None
    refparas=refroot.findall('w:body/w:p',NS);assert len(refparas)==18
    for i,paragraph in enumerate(refparas):
        p=deepcopy(paragraph);pp=ppr(p)
        for h in p.xpath('.//w:hyperlink[@r:id]',namespaces=NS):h.set('{'+R+'}id',relmap[h.get('{'+R+'}id')])
        if i==0:
            element(pp,'pStyle',val='Title');element(pp,'pageBreakBefore');element(pp,'keepNext');element(pp,'keepLines')
            element(pp,'outlineLvl',val=0);element(pp,'spacing',before=0,after=240,line=240,lineRule='auto')
        else:
            element(pp,'pStyle',val='Normal');element(pp,'keepNext',val=0);element(pp,'keepLines');element(pp,'outlineLvl',val=9)
            element(pp,'spacing',before=0,after=140,line=276,lineRule='auto')
        for br in pp.findall('w:pBdr',NS):pp.remove(br)
        for run in p.findall('.//w:r',NS):
            rp=run.find('w:rPr',NS)
            if rp is None:rp=E.Element(tag('rPr'));run.insert(0,rp)
            element(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='Times New Roman',cs='Times New Roman')
            element(rp,'color',val='000000');element(rp,'sz',val=28 if i==0 else 24);element(rp,'szCs',val=28 if i==0 else 24)
        body.insert(body.index(sect),p)
    parts['word/document.xml']=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    parts['word/_rels/document.xml.rels']=E.tostring(relroot,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(output,'w') as zout:
        for info in zin.infolist():zout.writestr(deepcopy(info),parts[info.filename])
    changes.append({'type':'append_references','entries':17})
    (base/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf8')
    (base/'updated_text.txt').write_text('\n'.join(text(p) for p in root.findall('.//w:p',NS)),encoding='utf8')
    with ZipFile(output) as zfinal:
        changed=[n for n in zin.namelist() if zin.read(n)!=zfinal.read(n)]
        assert changed==['word/document.xml','word/_rels/document.xml.rels'] or set(changed)=={'word/document.xml','word/_rels/document.xml.rels'},changed
        media=[n for n in zin.namelist() if n.startswith('word/media/')]
        assert all(zin.read(n)==zfinal.read(n) for n in media)
    report={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':str(output),'changed_parts':changed,'preserved_media':len(media),'chapter4_figures':25,'bibliography_entries':17,'changes':len(changes)}
    (base/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False))
