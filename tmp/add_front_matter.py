from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from copy import deepcopy
import re, shutil

src=Path(r'D:\GreenFarm\output\report\GreenFarm_BaoCao_Chuong_1_6_DaCapNhat.docx')
out=src.with_name('GreenFarm_BaoCao_Chuong_1_6_DaCapNhat_MucLuc_DanhMuc.docx')
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ET.register_namespace('w',W); ET.register_namespace('r',R)
q=lambda t:f'{{{W}}}{t}'
with ZipFile(src) as zin:
 files={n:zin.read(n) for n in zin.namelist()}
root=ET.fromstring(files['word/document.xml']); body=root.find(q('body'))
paras=lambda: list(body.iter(q('p')))

def text_of(el): return ''.join(t.text or '' for t in el.iter(q('t'))).strip()
def style_of(p):
 x=p.find(f'{q("pPr")}/{q("pStyle")}')
 return x.get(q('val'),'') if x is not None else ''
def get_p(text): return next(p for p in paras() if text_of(p)==text)
def p_text(text, style='BodyText', page_before=False):
 p=ET.Element(q('p')); pp=ET.SubElement(p,q('pPr'))
 if style: ps=ET.SubElement(pp,q('pStyle')); ps.set(q('val'),style)
 if page_before: ET.SubElement(pp,q('pageBreakBefore'))
 r=ET.SubElement(p,q('r')); t=ET.SubElement(r,q('t')); t.text=text
 return p

def bookmark(p,name,bid):
 pp=p.find(q('pPr'))
 # unique bookmark names/ids; start before first content child
 start=ET.Element(q('bookmarkStart')); start.set(q('id'),str(bid)); start.set(q('name'),name)
 end=ET.Element(q('bookmarkEnd')); end.set(q('id'),str(bid))
 ix=1 if pp is not None else 0
 p.insert(ix,start); p.append(end)
 return bid+1

def pageref_runs(p,bmark):
 r=ET.SubElement(p,q('r')); b=ET.SubElement(r,q('fldChar')); b.set(q('fldCharType'),'begin')
 r=ET.SubElement(p,q('r')); ins=ET.SubElement(r,q('instrText')); ins.set('{http://www.w3.org/XML/1998/namespace}space','preserve'); ins.text=f' PAGEREF {bmark} \\h '
 r=ET.SubElement(p,q('r')); s=ET.SubElement(r,q('fldChar')); s.set(q('fldCharType'),'separate')
 r=ET.SubElement(p,q('r')); t=ET.SubElement(r,q('t')); t.text='1'
 r=ET.SubElement(p,q('r')); e=ET.SubElement(r,q('fldChar')); e.set(q('fldCharType'),'end')

def entry_para(label,bmark,level=0):
 p=ET.Element(q('p')); pp=ET.SubElement(p,q('pPr')); ps=ET.SubElement(pp,q('pStyle')); ps.set(q('val'),'BodyText')
 ind=ET.SubElement(pp,q('ind')); ind.set(q('left'),str(level*300)); ind.set(q('hanging'),'0')
 tabs=ET.SubElement(pp,q('tabs')); tab=ET.SubElement(tabs,q('tab')); tab.set(q('val'),'right'); tab.set(q('leader'),'dot'); tab.set(q('pos'),'9000')
 r=ET.SubElement(p,q('r')); t=ET.SubElement(r,q('t')); t.text=label
 r=ET.SubElement(p,q('r')); ET.SubElement(r,q('tab'))
 pageref_runs(p,bmark)
 return p

# Existing source paragraph anchors and caption records.
allp=paras(); title_records=[]; caption_fig=[]; caption_tbl=[]
for i,p in enumerate(allp):
 txt=text_of(p); st=style_of(p)
 if txt.startswith('Hình ') and re.match(r'Hình\s+\d+\.\d+',txt) and i>0 and allp[i-1].find('.//'+q('drawing')) is not None: caption_fig.append((p,txt))
 if txt.startswith('Bảng ') and re.match(r'Bảng\s+\d+\.\d+',txt): caption_tbl.append((p,txt))
 if st in ('Title','Heading1','Heading2','Heading3') and txt:
  title_records.append((p,txt,st))
print('existing figure captions',len(caption_fig),'table captions',len(caption_tbl),'heading paras',len(title_records))

# Find front matter boundaries and preserve all existing page styling.
summary=get_p('TÓM TẮT ĐỒ ÁN TỐT NGHIỆP')
chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))
thanks=get_p('LỜI CẢM ƠN')
decl=get_p('LỜI CAM ĐOAN')
# Bookmark all current navigable headings and all captions.
nextid=1; bm_for_para={}
for p,txt,st in title_records:
 name=f'_GF_H{len(bm_for_para)+1:03d}'; nextid=bookmark(p,name,nextid); bm_for_para[id(p)]=name
for j,(p,txt) in enumerate(caption_fig,1):
 name=f'_GF_F{j:03d}'; nextid=bookmark(p,name,nextid); bm_for_para[id(p)]=name
for j,(p,txt) in enumerate(caption_tbl,1):
 name=f'_GF_T{j:03d}'; nextid=bookmark(p,name,nextid); bm_for_para[id(p)]=name
# Declaration heading bookmark without changing its existing formatting.
bm_decl='_GF_DECL'; nextid=bookmark(decl,bm_decl,nextid); bm_for_para[id(decl)]=bm_decl

# Copy the existing document section settings for a local, minimally changed section layout.
sect=body.find(q('sectPr'))
base_sect=deepcopy(sect)
# First section ends after the cover. Place its section break in a body-level paragraph.
current=paras(); sidx=current.index(summary)
def set_section_end(p, sectpr):
 pp=p.find(q('pPr'))
 if pp is None: pp=ET.Element(q('pPr')); p.insert(0,pp)
 old=pp.find(q('sectPr'))
 if old is not None: pp.remove(old)
 pp.append(sectpr)

def page_num(sectpr,fmt,start):
 x=sectpr.find(q('pgNumType'))
 if x is None: x=ET.Element(q('pgNumType')); sectpr.insert(0,x)
 x.set(q('fmt'),fmt); x.set(q('start'),str(start))

def sect_type(sectpr):
 x=sectpr.find(q('type'))
 if x is None: x=ET.Element(q('type')); sectpr.insert(0,x)
 x.set(q('val'),'nextPage')
first_sect=deepcopy(base_sect); sect_type(first_sect)
# Hide cover folio by keeping its section footer empty; numeric setting is unnecessary.
cover_break=ET.Element(q('p')); set_section_end(cover_break,first_sect)
body.insert(list(body).index(summary),cover_break)

# Prepare inserted contents, styled from existing heading/body styles.
insert=[]
# Build static TOC, with live PAGEREF fields to actual section headings.
toc_heading=p_text('MỤC LỤC','Heading1',True)
tocmark='_GF_TOC'; nextid=bookmark(toc_heading,tocmark,nextid); insert.append(toc_heading)
# New headings for lists are bookmarks and appear in the TOC.
front_titles=[('DANH MỤC HÌNH VẼ','_GF_FIGLIST'),('DANH MỤC BẢNG','_GF_TABLIST'),('DANH MỤC TỪ VIẾT TẮT','_GF_ABBR'),('DANH MỤC THUẬT NGỮ','_GF_GLOSS')]
new_heading={}
for title,name in front_titles:
 p=p_text(title,'Heading1',True); nextid=bookmark(p,name,nextid); new_heading[title]=(p,name)
# ToC includes page itself, summary, declaration, thanks, list sections, then chapter/subheadings and references.
toc_items=[('MỤC LỤC',tocmark,0),('TÓM TẮT ĐỒ ÁN TỐT NGHIỆP',bm_for_para[id(summary)],0),('LỜI CAM ĐOAN',bm_decl,0),('LỜI CẢM ƠN',bm_for_para[id(thanks)],0)]
for title,name in front_titles: toc_items.append((title,name,0))
for p,txt,st in title_records:
 if txt in ('TÓM TẮT ĐỒ ÁN TỐT NGHIỆP','LỜI CẢM ƠN','ĐỒ ÁN TỐT NGHIỆP'): continue
 lvl=0 if st in ('Title','Heading1') else (1 if st=='Heading2' else 2)
 toc_items.append((txt,bm_for_para[id(p)],lvl))
# Paragraphs from TOC title until next section page; no forced break per line.
for label,name,lvl in toc_items: insert.append(entry_para(label,name,lvl))

# Create list of figures and tables, each using page references to the source captions.
fighead=new_heading['DANH MỤC HÌNH VẼ'][0]; insert.append(fighead)
for p,txt in caption_fig: insert.append(entry_para(txt,bm_for_para[id(p)],0))
tabhead=new_heading['DANH MỤC BẢNG'][0]; insert.append(tabhead)
for p,txt in caption_tbl: insert.append(entry_para(txt,bm_for_para[id(p)],0))

# Two-column abbreviation and terminology tables cloned from an existing two-column report table.
two_col=None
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
 rpr=run.find(q('rPr'))
 if rpr is None: rpr=ET.Element(q('rPr')); run.insert(0,rpr)
 sz=rpr.find(q('sz'))
 if sz is None: sz=ET.SubElement(rpr,q('sz'))
 sz.set(q('val'),'20')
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
 return original

abbreviations=[
 ('AI','Artificial Intelligence; trí tuệ nhân tạo'),('API','Application Programming Interface; giao diện lập trình ứng dụng'),('COD','Cash on Delivery; thanh toán khi nhận hàng'),('CORS','Cross-Origin Resource Sharing; cơ chế cho phép truy cập tài nguyên khác nguồn'),('CSV','Comma-Separated Values; định dạng dữ liệu phân tách bằng dấu phẩy'),('CSS','Cascading Style Sheets; ngôn ngữ định kiểu giao diện web'),('FEFO','First Expired, First Out; xuất lô có hạn dùng gần nhất trước'),('GHN','Giao Hàng Nhanh; đối tác dịch vụ vận chuyển'),('HTTP','Hypertext Transfer Protocol; giao thức truyền tải siêu văn bản'),('HTTPS','HTTP Secure; HTTP được bảo vệ bằng mã hóa TLS'),('JWT','JSON Web Token; định dạng token dùng cho xác thực và trao đổi thông tin'),('JSON','JavaScript Object Notation; định dạng trao đổi dữ liệu'),('REST','Representational State Transfer; phong cách kiến trúc dịch vụ web'),('SMTP','Simple Mail Transfer Protocol; giao thức gửi thư điện tử'),('SQL','Structured Query Language; ngôn ngữ truy vấn cơ sở dữ liệu quan hệ'),('UI','User Interface; giao diện người dùng'),('URL','Uniform Resource Locator; địa chỉ định vị tài nguyên'),('UX','User Experience; trải nghiệm người dùng'),('VNPAY','Cổng thanh toán điện tử VNPAY'),('XML','Extensible Markup Language; ngôn ngữ đánh dấu mở rộng'),('NFR','Non-Functional Requirement; yêu cầu phi chức năng'),('UC','Use Case; trường hợp sử dụng'),('FR','Functional Requirement; yêu cầu chức năng'),('ERD','Entity-Relationship Diagram; sơ đồ thực thể - liên kết'),('BCrypt','Thuật toán băm mật khẩu được sử dụng ở backend')]
abbreviations.sort(key=lambda item:item[0].casefold())
terms=[
 ('Backend','Thành phần phía máy chủ, xử lý nghiệp vụ, bảo mật, dữ liệu và cung cấp API.'),('Frontend','Thành phần giao diện phía người dùng, hiển thị nội dung và tiếp nhận thao tác.'),('Client','Ứng dụng hoặc thiết bị phía người dùng gửi yêu cầu đến máy chủ.'),('Server','Thành phần tiếp nhận yêu cầu từ client và thực hiện xử lý nghiệp vụ.'),('Database','Hệ quản trị và nơi lưu trữ dữ liệu của ứng dụng.'),('API','Điểm giao tiếp để frontend, backend hoặc dịch vụ ngoài trao đổi dữ liệu.'),('Catalog','Danh mục sản phẩm hiển thị để người mua tìm kiếm và lựa chọn.'),('Checkout','Bước xác nhận thông tin giao hàng, ưu đãi, thanh toán và tạo đơn.'),('Coupon','Mã ưu đãi được áp dụng khi đơn hàng đáp ứng các điều kiện.'),('Voucher','Chương trình giảm giá hoặc miễn phí vận chuyển có điều kiện.'),('Endpoint','Địa chỉ và phương thức cụ thể mà client dùng để gọi API.'),('Guest session','Phiên mua hàng của khách chưa đăng nhập, dùng để duy trì giỏ hoặc tra cứu đơn.'),('JWT','Token có chữ ký, chứa thông tin xác thực và thời hạn sử dụng.'),('Refresh token','Token dùng để yêu cầu cấp mới access token khi phiên còn hợp lệ.'),('Role','Vai trò xác định nhóm quyền và phạm vi chức năng của tài khoản.'),('Snapshot','Bản chụp dữ liệu tại một thời điểm nhằm giữ nguyên thông tin giao dịch.'),('Webhook','Yêu cầu HTTP do dịch vụ ngoài gửi để thông báo một sự kiện.'),('FEFO','Nguyên tắc ưu tiên xuất kho lô có hạn sử dụng gần nhất.'),('Hold stock','Lượng hàng tạm giữ cho đơn trong thời gian chờ thanh toán hoặc xử lý.'),('Payment gateway','Dịch vụ trung gian tiếp nhận và phản hồi giao dịch thanh toán.'),('Shipment','Hồ sơ vận chuyển gắn với đơn hàng và đơn vị giao nhận.'),('Idempotency','Tính chất xử lý lặp lại cùng yêu cầu mà không tạo tác động trùng.'),('CORS','Cơ chế trình duyệt kiểm soát yêu cầu giữa các nguồn khác nhau.'),('Responsive','Khả năng giao diện thích ứng với kích thước màn hình và thiết bị.'),('Catalog item','Sản phẩm được công bố để người mua xem thông tin và đặt mua.'),('Materialized data','Dữ liệu đã được kiểm tra và chuyển từ vùng trung gian sang dữ liệu chính thức.'),('Provider','Dịch vụ ngoài cung cấp một chức năng như thanh toán, giao hàng hoặc AI.'),('Fallback','Phương án dự phòng khi dịch vụ hoặc quy trình chính không khả dụng.')]

for title,name,headers,rows in [('DANH MỤC TỪ VIẾT TẮT','_GF_ABBR',('Từ viết tắt','Diễn giải'),abbreviations),('DANH MỤC THUẬT NGỮ','_GF_GLOSS',('Thuật ngữ','Diễn giải'),terms)]:
 heading=new_heading[title][0]; insert.extend([heading,build_table(title,name,headers,rows)])

# Insert after the acknowledgements content and before the original Chapter 1.
chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))
# Remove only trailing empty paragraphs left between the acknowledgements and the new front matter.
children=list(body); insert_at=children.index(chapter1)
while insert_at>0 and children[insert_at-1].tag==q('p') and not text_of(children[insert_at-1]):
 body.remove(children[insert_at-1]); insert_at-=1
for offset,el in enumerate(insert): body.insert(insert_at+offset,el)
# Add section break paragraph before Chapter 1; section 2 uses Roman numerals restarting at i.
chapter1=next(p for p in paras() if style_of(p)=='Title' and text_of(p).startswith('CHƯƠNG 1'))
front_break=ET.Element(q('p')); pp=ET.SubElement(front_break,q('pPr'))
mid_sect=deepcopy(base_sect); sect_type(mid_sect); page_num(mid_sect,'lowerRoman',1)
set_section_end(front_break,mid_sect)
body.insert(list(body).index(chapter1),front_break)
# Final body section starts Arabic page 1 at Chapter 1.
final=body.find(q('sectPr'))
sect_type(final); page_num(final,'decimal',1)

# Enable Word's update-fields-on-open behavior for all live PAGEREF fields.
settings=ET.fromstring(files['word/settings.xml']); u=settings.find(q('updateFields'))
if u is None: u=ET.SubElement(settings,q('updateFields'))
u.set(q('val'),'true')
def preserve_ns_declarations(original_bytes, serialized_bytes):
 old=original_bytes.decode('utf-8','replace'); new=serialized_bytes.decode('utf-8','replace')
 declarations=re.findall(r'xmlns:([A-Za-z_][\w.-]*)=\"([^\"]+)\"',old)
 start=new.find('<', new.find('?>')+2)
 end=new.find('>',start)
 head=new[:end]
 for prefix,uri in declarations:
  if f'xmlns:{prefix}=' not in head:
   head+=f' xmlns:{prefix}=\"{uri}\"'
 return (head+new[end:]).encode('utf-8')
old_settings=files['word/settings.xml']; old_document=files['word/document.xml']
files['word/settings.xml']=preserve_ns_declarations(old_settings,ET.tostring(settings,encoding='utf-8',xml_declaration=True))
files['word/document.xml']=preserve_ns_declarations(old_document,ET.tostring(root,encoding='utf-8',xml_declaration=True))
with ZipFile(out,'w',ZIP_DEFLATED) as zout:
 for name,data in files.items(): zout.writestr(name,data)
print('saved',out,'bytes',out.stat().st_size,'figures',len(caption_fig),'tables',len(caption_tbl),'TOC entries',len(toc_items))
