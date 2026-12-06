"""Mount newly referenced shipped attachments missing from the morning private hard-link tree."""
from common import *
import yaml,os,hashlib
mount=P/'work/runtime_root';installed=R/'assets_dev';copied=[]
def values(o):
    if isinstance(o,str):yield o
    if isinstance(o,dict):
        for v in o.values():yield from values(v)
    if isinstance(o,list):
        for v in o:yield from values(v)
def link(rel):
    src=installed/rel;dst=mount/rel
    if dst.exists():
        if rel!=Path('worlds/mm7/models/mm7_m398.glb') or hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(src.read_bytes()).digest():return
        t=dst.with_suffix('.private-link');os.link(src,t);os.replace(t,dst);copied.append(str(rel))
        for im in Glb(dst).j.get('images',[]):
            if im.get('uri'):link(Path(rel).parent/im['uri'])
        return
    assert src.is_file() and src.resolve().is_relative_to(installed) and not Path(rel).is_absolute(),rel
    dst.parent.mkdir(exist_ok=True,parents=True);os.link(src,dst);copied.append(str(rel))
    if dst.suffix=='.glb':
        for im in Glb(dst).j.get('images',[]):
            if im.get('uri'):link(Path(rel).parent/im['uri'])
for w in ('mm6','mm7','mm8','xeen'):
    obj=yaml.safe_load((mount/f'worlds/{w}/models/actors.yml').read_text())
    for st in sorted(set(values(obj))):
        if st.startswith('worlds/') and st.endswith('.glb'):link(Path(st))
print('Mounted previously absent shipped dependencies:',copied)
f=P/'review/gates/private-dependencies.json';previous=json.loads(f.read_text()) if f.exists() else []
f.write_text(json.dumps(sorted(set(previous+copied)),indent=2))
