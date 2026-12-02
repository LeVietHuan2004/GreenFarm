from pathlib import Path
p=Path('tmp/add_front_matter.py'); s=p.read_text(encoding='utf-8')
s=s.replace("if oldrun is not None and oldrun.find(q('rPr')) is not None: run.append(deepcopy(oldrun.find(q('rPr'))))\n t=ET.SubElement(run,q('t')); t.text=val; para.append(run)", "if oldrun is not None and oldrun.find(q('rPr')) is not None: run.append(deepcopy(oldrun.find(q('rPr'))))\n rpr=run.find(q('rPr'))\n if rpr is None: rpr=ET.Element(q('rPr')); run.insert(0,rpr)\n sz=rpr.find(q('sz'))\n if sz is None: sz=ET.SubElement(rpr,q('sz'))\n sz.set(q('val'),'20')\n t=ET.SubElement(run,q('t')); t.text=val; para.append(run)")
s=s.replace("terms=[\n", "abbreviations.sort(key=lambda item:item[0].casefold())\nterms=[\n")
p.write_text(s,encoding='utf-8')
