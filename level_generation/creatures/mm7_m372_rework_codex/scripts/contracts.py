"""Read the actual private manifests and evaluate their selected GLB against each row, distance and speed."""
from common import *
import yaml,hashlib
sys.path.insert(0,str(C/'claude_shared/postprocess'));import gait_audit,stride_audit,floor_audit
root=P/'work/runtime_root';p=P/'export/mm7_m372.glb';cooked=root/'worlds/mm7/models/mm7_m372.glb';o=model(p);d=model(cooked)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
ex=o.glb.json['meshes'][0]['extras']
receipt=dict(source=digest(p),desktop=digest(cooked),triangles=[len(o.glb.accessor(o.glb.json['meshes'][i]['primitives'][0]['indices']))//3 for i in [0,*ex['openyamm_lods']]],worlds={})
names={n['name'] for n in d.glb.json['nodes']};variants=[v['name'] for v in d.glb.json['extensions']['KHR_materials_variants']['variants']]
assert len(variants)==6 and len(d.clips)==8 and {'Socket_Palm_L','Socket_Palm_R'}<=names
for aa,bb in zip(o.glb.json['animations'],d.glb.json['animations']):
    assert aa['name']==bb['name'] and len(aa['samplers'])==len(bb['samplers'])
    for a,b in zip(aa['samplers'],bb['samplers']):
        for k in ('input','output'):assert np.array_equal(o.glb.accessor(a[k]),d.glb.accessor(b[k]))
for world in ['mm7','xeen']:
    rows=[r for r in yaml.safe_load((root/f'worlds/{world}/models/actors.yml').read_text())['actors'] if r['model']=='worlds/mm7/models/mm7_m372.glb']
    assert rows==yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
    for r in rows:
        a=r['animation'];c=r['clips'];assert r['skin'] in variants and c['walking']=='Walk2' and c['attack_melee']==c['attack_ranged']=='Walking'
        assert (set(c.values())|{a['run'],a['cast']})<=d.clips.keys() and {a['upper_body_root'],*a['look']['nodes']}<=names
        r['model']=str(cooked)
    assert len(rows)==(9 if world=='mm7' else 1)
    receipt['worlds'][world]=dict(descriptors=[r['descriptor'] for r in rows],floor=floor_audit.audit(world,None,2.5,.01,rows),
        gait={rs:gait_audit.audit(world,None,rows,rs) for rs in ['standard','maw']},strides=stride_audit.audit(world,None,.1,rows))
(P/'review/gates/contracts.json').write_text(json.dumps(receipt,indent=2))
for world,v in receipt['worlds'].items():
    for k in ('floor','strides'): print(world,k,[r for r in v[k] if r.get('flagged')])
    for rs,rsrows in v['gait'].items():print(world,rs,[r for r in rsrows if r['flagged']])

issues=[]
for w,v in receipt['worlds'].items():
    issues += [(w,'floor',r['problems']) for r in v['floor'] if r['problems']]
    issues += [(w,'stride',r['clip']) for r in v['strides'] if r['flagged'] or r['doubtful']]
    issues += [(w,rs,r['descriptor']) for rs,rows in v['gait'].items() for r in rows if r['flagged']]
assert not issues,issues
assert all(np.allclose(x[0],y[0],atol=2e-6) for x,y in zip(o.skinned_positions(o.world(o.sample('Death',max(o.clip_times('Death'))))),o.skinned_positions(o.world(o.sample('Dead',0)))))
