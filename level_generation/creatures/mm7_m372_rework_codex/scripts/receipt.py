"""Verify what the cooker actually wrote, its materials, all eight mesh loads and original consumer rows."""
from common import *
import struct,hashlib,yaml,collections,re
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dest=Path('worlds/mm7/models/mm7_m372.glb')
root=P/'work/runtime_root';source=P/'export/mm7_m372.glb';desktop=root/dest
cache=json.loads((P/'work/cook_source/.cook-cache/models/desktop.json').read_text())['model:'+str(dest)]
assert cache['inputs']['source']==H(source) and cache['output']==H(desktop)==H(P/'work/cooked'/dest)
report={'source':H(source),'desktop':H(desktop),'comparisons':{},'materials':{},'sidecars':{},'rows':{},'palettes':{},'residents':{}}
for name,p in [('before_source',oldpath),('before_desktop',P/'work/before_root'/dest),('source',source),('desktop',desktop)]:
    g=Glb(p);meshes=[]
    for i,mesh in enumerate(g.j['meshes']):
        parts=mesh['primitives'];meshes.append(dict(mesh=mesh['name'],faces=sum(len(g.acc(q['indices']))//3 for q in parts),materials=[q['material'] for q in parts]))
    report['comparisons'][name]=dict(sha256=H(p),meshes=meshes,looks=[v['name'] for v in g.j['extensions']['KHR_materials_variants']['variants']])
    mats=[dict(name=x['name'],mask=x.get('extras',{}).get('openyamm_region_mask'),ramps=x.get('extras',{}).get('openyamm_region_ramps')) for x in g.j['materials']]
    report['materials'][name]=mats
# Keep material masks, row-to-material associations, and ramp colours identical at every distance.
assert report['materials']['source']==report['materials']['before_source']
for name in report['comparisons']:
    assert len(report['comparisons'][name]['meshes'])==8 and len(report['comparisons'][name]['looks'])==6
for im,entry in zip(g.j['images'],cache['textures']):
    f=desktop.parent/im['uri'];cf=P/'work/cooked'/dest.parent/im['uri'];assert entry['key']==f.stem and H(f)==H(cf)
    report['sidecars'][im['name']]=dict(file=im['uri'],sha256=H(f),source_png_sha256=entry['png_sha256'],format=entry['decision'][0],size=entry['size'])
assert len(report['sidecars'])==12
for w in ('mm7','xeen'):
    ap=Path('worlds')/w/'models/actors.yml'
    rows=lambda p:[r for r in yaml.safe_load(p.read_text())['actors'] if r['model']==str(dest)]
    assert rows(R/'assets_dev'/ap)==yaml.safe_load((P/f'work/before_rework/{w}_actors.yml').read_text())
    actual=rows(root/ap);assert actual==yaml.safe_load((P/f'integration/{w}_actors.yml').read_text())
    report['rows'][w]=dict(fragment=H(P/f'integration/{w}_actors.yml'),mounted=H(root/ap),actors=[(r['descriptor'],r['skin']) for r in actual])
tables=yaml.safe_load((R/'assets_dev/worlds/xeen/source/towns/villagers.yml').read_text())['settlements']
for v in tables:
    ids=[r['row'] for r in v.get('palette',[]) if 376<=r['row']<=384]
    if ids:report['palettes'][v['name']]=dict(map=v['map'],group=v['group'],ids=ids)
for scene in sorted((R/'assets_dev/worlds/xeen/maps').glob('*.scene.yml')):
    rows=[]
    for b in re.split(r'^    - actor_index: ',scene.read_text(),flags=re.M)[1:]:
        info=re.search(r'^      monster_info_id: (\d+)',b,re.M)
        if not info:continue
        ident=int(info[1])
        if 376<=ident<=384 or ident==11905:rows.append(dict(actor=int(b.splitlines()[0]),monster_info_id=ident,group=int(re.search(r'^      group: (\d+)',b,re.M)[1])))
    if rows:report['residents'][scene.name.split('.')[0]]=rows
assert set(report['residents'])>={'xeen_'+v for v in ('dd09','x4','d3','d1','d4','x5','x6')}
(P/'review/gates/stage.json').write_text(json.dumps(report,indent=2))
