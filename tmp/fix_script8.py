from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("if txt in ('TÓM TẮT ĐỒ ÁN TỐT NGHIỆP','LỜI CẢM ƠN'): continue", "if txt in ('TÓM TẮT ĐỒ ÁN TỐT NGHIỆP','LỜI CẢM ƠN','ĐỒ ÁN TỐT NGHIỆP'): continue")
p.write_text(s,encoding='utf-8')
