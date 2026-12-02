from pathlib import Path
p=Path('tmp/add_front_matter.py')
s=p.read_text(encoding='utf-8')
old="files['word/settings.xml']=ET.tostring(settings,encoding='utf-8',xml_declaration=True)\nfiles['word/document.xml']=ET.tostring(root,encoding='utf-8',xml_declaration=True)"
new="""def preserve_ns_declarations(original_bytes, serialized_bytes):
 old=original_bytes.decode('utf-8','replace'); new=serialized_bytes.decode('utf-8','replace')
 declarations=re.findall(r'xmlns:([A-Za-z_][\\w.-]*)=\\\"([^\\\"]+)\\\"',old)
 end=new.find('>')
 head=new[:end]
 for prefix,uri in declarations:
  if f'xmlns:{prefix}=' not in head:
   head+=f' xmlns:{prefix}=\\\"{uri}\\\"'
 return (head+new[end:]).encode('utf-8')
old_settings=files['word/settings.xml']; old_document=files['word/document.xml']
files['word/settings.xml']=preserve_ns_declarations(old_settings,ET.tostring(settings,encoding='utf-8',xml_declaration=True))
files['word/document.xml']=preserve_ns_declarations(old_document,ET.tostring(root,encoding='utf-8',xml_declaration=True))"""
assert old in s
p.write_text(s.replace(old,new),encoding='utf-8')
