from pathlib import Path
import json, xml.etree.ElementTree as E, re,zipfile
from moteur import profiles
E.register_namespace('','http://www.w3.org/2000/svg');E.register_namespace('xlink','http://www.w3.org/1999/xlink')
D={}
for f in sorted(Path('data').glob('*.svg')):
    root=E.parse(f).getroot(); name=f.stem
    for g in list(root):
        if g.tag.endswith('metadata'):root.remove(g)
    for node in root.iter():
        if node.tag.endswith('text'):
            node.set('style',node.get('style','').replace("'DejaVu Sans'","'DejaVu Sans',Arial,sans-serif"))
        if node.tag.endswith('style'):node.text='svg *{stroke-linejoin:round;stroke-linecap:butt}'
    for g in root.iter():
        if not g.tag.endswith('}g') or not g.get('id','').startswith(('text_','line2d_')):continue
        style=' '.join(e.get('style','') for e in g.iter()).lower()
        for key,col in [('t','b3371c'),('s','006747'),('v','145ac4'),('x','006f70')]:
            if col in style:
                if key=='x' and g.find('.//{*}text') is not None:
                    text=g.find('.//{*}text'); tx=float(text.get('x','0'));ty=float(text.get('y','0'))
                    if not (96<tx<1094 and 121<ty<746) and 'Titre' not in (text.text or ''):continue
                if key=='x' and g.find('.//{*}text') is None:
                    e=g.find('.//{*}path');
                    if e is not None and not e.get('clip-path') and '1.7' not in style:continue
                g.set('class','layer-'+key+(' number' if g.get('id').startswith('text_') and len(''.join(g.itertext()).strip())<8 else ''));break
    s=E.tostring(root,encoding='unicode');s=re.sub(r'\s+',' ',s);s=re.sub(r'(?<=\d)\.(\d{3})\d+',r'.\1',s)
    assert name in s and 'Mise en forme A. Gibey' in s and all('layer-'+k in s for k in 'tsvx') and 'NaN' not in s
    D[name]=[list(profiles.get(name,(.5,50,100,540)))[:4],s]
assert len(D)==25
Path('site').mkdir(exist_ok=True)
print(len(D),list(D));Path('site/index.html').write_text(Path('interface.html').read_text().replace('/*PLANCHES*/',json.dumps(D,ensure_ascii=False)))
with zipfile.ZipFile('Sources_AtelierPH.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in [*Path('.').glob('*.py'),Path('interface.html'),Path('LISEZMOI.md')]:z.write(p)