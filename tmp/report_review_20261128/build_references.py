from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import json

base=Path(__file__).parent
refs=[
('R. T. Fielding','Architectural Styles and the Design of Network-based Software Architectures','Luận án tiến sĩ, University of California, Irvine, 2000; Chương 5: Representational State Transfer (REST).','https://ics.uci.edu/~fielding/pubs/dissertation/top.htm'),
('Vercel','Next.js Documentation: Server and Client Components','','https://nextjs.org/docs/app/getting-started/server-and-client-components'),
('TanStack','TanStack Query Documentation: Query Invalidation','','https://tanstack.com/query/latest/docs/framework/react/guides/query-invalidation'),
('Oracle','MySQL 8.0 Reference Manual: InnoDB Transaction Model; InnoDB and the ACID Model','','https://dev.mysql.com/doc/refman/8.0/en/innodb-transaction-model.html'),
('Spring','Spring Framework Documentation: Declarative Transaction Management','','https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative.html'),
('M. Jones, J. Bradley và N. Sakimura','JSON Web Token (JWT)','RFC 7519, Internet Engineering Task Force, tháng 5/2015.','https://www.rfc-editor.org/rfc/rfc7519.html'),
('Spring','Spring Security Documentation: Password Storage','','https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html'),
('Google','Gemini API Documentation: Text generation','','https://aistudio.google.com/docs/text-generation'),
('Docker','Get started with Docker containers','','https://docs.docker.com/learn/paths/get-started-with-docker-containers/'),
('Vercel','Environment variables','','https://vercel.com/docs/environment-variables'),
('Railway','Healthchecks','','https://docs.railway.com/deployments/healthchecks'),
('Redgate','Flyway Documentation: Versioned migrations','','https://documentation.red-gate.com/fd/versioned-migrations-273973333.html'),
('VNPAY','Kết nối Cổng thanh toán VNPAY','','https://sandbox.vnpayment.vn/apis/docs/thanh-toan-pay/pay.html'),
('Giao Hàng Nhanh','GHN Developer: Tạo đơn','','https://developer.ghn.vn/vi/docs/order/create'),
('Cloudinary','Java Image and Video Upload','','https://cloudinary.com/documentation/java_image_and_video_upload'),
('Resend','API Reference: Send Email','','https://resend.com/docs/api-reference/emails/send-email'),
('Testcontainers','Testcontainers for Java','','https://java.testcontainers.org/'),
]

doc=Document();sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for name in ['Normal','Title']:
    st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
    st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
normal=doc.styles['Normal'];normal.font.size=Pt(12)
normal.paragraph_format.line_spacing=1.15
normal.paragraph_format.space_after=Pt(10)
title=doc.add_paragraph('TÀI LIỆU THAM KHẢO','Title');title.alignment=WD_ALIGN_PARAGRAPH.CENTER
title.runs[0].font.name='Times New Roman';title.runs[0].font.size=Pt(14);title.runs[0].bold=True
title.runs[0].font.color.rgb=RGBColor(0,0,0)
title.paragraph_format.space_after=Pt(16)

def link(p,url):
    h=OxmlElement('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r');rp=OxmlElement('w:rPr');fonts=OxmlElement('w:rFonts')
    for x in ['ascii','hAnsi','eastAsia']:fonts.set(qn('w:'+x),'Times New Roman')
    rp.append(fonts);color=OxmlElement('w:color');color.set(qn('w:val'),'000000');rp.append(color)
    size=OxmlElement('w:sz');size.set(qn('w:val'),'24');rp.append(size);run.append(rp)
    text=OxmlElement('w:t');text.text=url;run.append(text);h.append(run);p._p.append(h)

for i,(author,title,detail,url) in enumerate(refs,1):
    p=doc.add_paragraph();p.paragraph_format.left_indent=Inches(.35);p.paragraph_format.first_line_indent=Inches(-.35)
    p.paragraph_format.keep_together=True
    p.add_run(f'[{i}] {author}, ')
    r=p.add_run(title);r.italic=True
    p.add_run('. '+(detail+' ' if detail else '')+'[Trực tuyến]. Địa chỉ: ')
    link(p,url)
    if i==4:
        p.add_run('; ');link(p,'https://dev.mysql.com/doc/refman/8.0/en/mysql-acid.html')
    p.add_run('. [Truy cập ngày 28/11/2026].')

out=Path('D:/GreenFarm/output/report/GreenFarm_TaiLieuThamKhao_DeXuat_20261128.docx')
assert out.name=='GreenFarm_TaiLieuThamKhao_DeXuat_20261128.docx'
for node in [doc.element,doc.styles.element]:
    for border in node.xpath('.//w:pBdr'):
        border.getparent().remove(border)
doc.core_properties.title='Tài liệu tham khảo đề xuất cho báo cáo GreenFarm'
doc.core_properties.subject='Danh mục nguồn tham khảo được soạn riêng; không chỉnh sửa báo cáo gốc'
doc.core_properties.author=''
doc.save(out)
(base/'references.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf8')
print(out)
