from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("end=new.find('>')\n head=new[:end]", "start=new.find('<', new.find('?>')+2)\n end=new.find('>',start)\n head=new[:end]")
p.write_text(s,encoding='utf-8')
