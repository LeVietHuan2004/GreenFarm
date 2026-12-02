from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("# First section ends after the cover. Put section break on the last paragraph before summary.\ncurrent=paras(); sidx=current.index(summary); coverlast=current[sidx-1]", "# First section ends after the cover. Place its section break in a body-level paragraph.\ncurrent=paras(); sidx=current.index(summary)")
s=s.replace("first_sect=deepcopy(base_sect); sect_type(first_sect)\n# Hide cover folio by keeping its section footer empty; numeric setting is unnecessary.\nset_section_end(coverlast,first_sect)", "first_sect=deepcopy(base_sect); sect_type(first_sect)\n# Hide cover folio by keeping its section footer empty; numeric setting is unnecessary.\ncover_break=ET.Element(q('p')); set_section_end(cover_break,first_sect)\nbody.insert(list(body).index(summary),cover_break)")
p.write_text(s,encoding='utf-8')
