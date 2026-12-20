"""Cross-check the review artifacts against the selected GLB before handing off."""
from sets5 import *
from ladder5 import cuts
import sys,hashlib
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb
def read(name):return json.loads((out/(name+'.json')).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
choice=read('selection')
receipt=read('receipt')
assert receipt['pick']==choice['picked']=='safe'
path=P/f'export/{P.name}.glb'
assert sha(path)==receipt['sha256']==sha(D/'safe.glb')
assert sha(W/'s4c/reviewed.glb')==receipt['source']
master=Glb(W/'s4c/reviewed.glb')
result=Glb(path)
def attrs(g,i):
    pr=g.json['meshes'][0]['primitives'][i]
    ix=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return {k:g.accessor(n)[ix] for k,n in pr['attributes'].items()}
keep=np.load(D/'locked.npy')
c=np.load(D/'mesh_safe.npz')
for i in [0,1]:
    new=attrs(result,i)
    old=attrs(master,i)
    for name,val in new.items():
        assert np.array_equal(val[keep[c['sel']&(head==i)]],old[name][keep[head==i]])
assert np.all(c['sel'][keep])
b=np.load(D/'sets.npz')
assert not np.any(~c['sel']&(np.load(D/'visible.npy')==0))
counts={}
for tag in cuts:
    row=choice['ladder'][tag]
    drift=read('drift_'+tag)
    uv=read('uv_'+tag)['nodes']['M406']
    sweep=read('sweep')[tag]
    count=row['tris']
    assert count==sum(read('rest')[tag]['regions'].values())==sweep['triangles']==read('export')[tag]['triangles'][0]
    assert sum(pr['faces'] for pr in uv[0])==count and row['samples']==sweep['keys']==690
    escapes=sum(pr['escaping'] for pr in uv[0])
    counts[tag]=dict(escapes=escapes,large=len(drift['large']),p99=drift['p99'])
    if tag=='safe':
        assert not escapes and not drift['large'] and row['pass']
        assert not any(sweep[k] for k in ('sword','hem','arm','floor_delta_mm'))
        assert all(p['escaping']==p['baseline'] for p in uv[1])
        assert read('rest')[tag]['intersections']==0
viewer=read('viewer')
assert viewer['switched']==160 and not viewer['failed'] and not viewer['consoleErrors']
manifest=json.loads((P/'review/viewer/manifest.json').read_text())
for item in manifest['models']:
    file=P/'review/viewer'/(item['id']+'.glb')
    assert sha(file)==item['sha256']
    model=Glb(file)
    n=sum(model.accessor(pr['indices']).size//3 for pr in model.json['meshes'][0]['primitives'])
    assert n==receipt['triangles'][int(item['id'][-1])]
assert sum(c['keys'] for c in read('reimport').values())==690
assert all(not t['problems'] for t in read('floor'))
assert 'GRIPAUDIT PASS' in (out/'grip.txt').read_text()
assert 'PASSED' in (out/'gait.txt').read_text()
assert 'inverted closed parts: 0' in (out/'winding.txt').read_text()
arms=read('arm')['clips']
assert set(arms)==set(read('reimport'))
for clip in arms.values():
    for side in clip.values():
        assert not side['hand_in_body_cm'] and not side['forearm_in_body_cm']
        assert side['finger_stretch_p99_max']==[1,1]
for name in 'portrait hands cloth armour tiers_450 rest ladder_sheet'.split():assert (out/(name+'.png')).stat().st_size>5000
uv=a['wuv']
ix=np.empty(len(v),int)
ix[T]=np.arange(T.size).reshape(-1,3)
cut=np.isin(np.arange(len(v)),T[(uv.reshape(-1,2)[ix[T]]!=uv).any(2)])
pins=cut|b['pins']
# Two closed components. Each removed vertex accounts for two triangles.
minimum=2*int(pins.sum())-4+max(0,2*int((~pins[verts(face)]).sum())-550)
report=dict(audits=counts,hidden=int(sum(np.load(D/'visible.npy')==0)),locked=int(keep.sum()),
            pins=int(pins.sum()),min_tris_with_seams_and_face=minimum,
            reimport_max_mm=max(v['max_error_mm'] for v in read('reimport').values()),
            dome_mm=read('motion')['Standing']['dome_mm'],spike_mm=read('motion')['Standing']['spike_mm'])
print(report)
(out/'checks.json').write_text(json.dumps(report,indent=2))
