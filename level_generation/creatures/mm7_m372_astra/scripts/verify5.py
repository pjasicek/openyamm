"""Cross-check the exported evidence, frozen rest geometry and painted cuff charts."""
from bind import *
from frozen import layout
import json,hashlib
from PIL import Image

review=P/'review'
dest=review/'s5'
src=work/'s5/orig'
old=np.load(src/'surface.npz')
assert np.array_equal(T,old['tri']) and np.array_equal(tags,old['tag'])
cloth=sum(sec['bell'][1:9],[])
ids=np.r_[cloth,side_ids(cloth,-1)]
assert np.array_equal(np.flatnonzero((old['v']!=V).any(1)),np.sort(ids))
motion=np.load(work/'motion.npz')
prior=np.load(src/'motion.npz')
for field in ('names','h','b','weights','parent'):
    assert np.array_equal(motion[field],prior[field])
helpers={'Sleeve1','Sleeve2','BellFront','BellSide','XhalfForearm','Bend','Inner','Round','Return'}
fixed=[i for i,n in enumerate(keys) if n.split()[-1] not in helpers]
for k in roles:
    for suffix in 'XR':
        a=motion[k+suffix][:,fixed]
        assert np.allclose(a,prior[k+suffix][:,fixed],atol=1e-12,rtol=0)

body=layout('body')
tri=T[body['which']]
def area(triangles):
    a,b,c=triangles.transpose(1,0,2)
    return np.linalg.norm(np.cross(b-a,c-a),axis=1)
checks={}
for side,s in sides:
    mask=np.isin(tri,side_ids(cloth,s)).any(1)
    uv=body['uv'][mask].astype(float)
    xyz=V[tri[mask]]
    frozen=area(body['positions'][mask]*1000)
    now=area(xyz)
    density=np.sqrt(frozen.sum()/now.sum())
    assert .7<=density<=1.4
    jac=(xyz[:,1:]-xyz[:,:1]).transpose(0,2,1)@np.linalg.inv((uv[:,1:]-uv[:,:1]).transpose(0,2,1))
    singular=np.linalg.svd(jac,compute_uv=False)
    ratios=singular[:,0]/singular[:,1]
    order=ratios.argsort()
    stretch=np.interp(.90*now.sum(),now[order].cumsum(),ratios[order])
    checks[side]=dict(triangles=len(now),density_ratio=density,local_stretch_p90=stretch)
print(checks)
(dest/'bell_quality.json').write_text(json.dumps(checks,indent=2)+'\n')
quality=json.loads((dest/'quality.json').read_text())[0]['materials']
assert max(a['stretch_p90'] for a in quality)<=1.5
for path in [dest/(name+'.png') for name in ['side_compare','hands_clips','sleeve_four']]+[
        review/'s2'/(k+'.png') for k in ('Standing','Walk2','Jog','Hit','Fidget')]:
    with Image.open(path) as image:image.verify()
contract=json.loads((review/'s4/contract.json').read_text())
export=P/'export/mm7_m372_astra.glb'
assert hashlib.sha256(export.read_bytes()).hexdigest()==contract['sha256']
print(contract['sha256'])
