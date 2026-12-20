"""Check the required 4B rest mesh against the frozen UVs before building any S6 poses."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from texture_quality import read_glb,accessor,weighted_percentile

work=P/'work'
src=work/'s5/orig'
dest=P/'review/s6'
model=(P/'export' if '--export' in sys.argv else src)/'mm7_m372_astra.glb'
hashes={Path(path).name:digest for digest,path in
        (line.split(maxsplit=1) for line in (work/'s4/frozen.sha256').read_text().splitlines())}
for path in (src/'surface.npz',work/'body_uv.npz'):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[path.name]
digest=hashlib.sha256(model.read_bytes()).hexdigest()
if '--export' not in sys.argv:assert digest.startswith('15eac0991e2f')
mesh=np.load(src/'surface.npz')
atlas=np.load(work/'body_uv.npz')
tri=mesh['tri'][atlas['which']]
xyz=mesh['v'][tri]
uv=atlas['uv'].astype(float)
sections=json.loads((work/'sections.json').read_text())
left=sum(sections['bell'][1:9],[])
mirror=dict(zip(sections['arm'],sections['mirror']))
right=[mirror[i] for i in left]
assert len(left)==len(right)==156 and set(left).isdisjoint(right)

doc,binary=read_glb(model)
body=doc['meshes'][0]['primitives'][0]
def corners(attribute):
    indices=accessor(doc,binary,body['indices']).astype(int).reshape(-1,3)
    return accessor(doc,binary,body['attributes'][attribute])[indices]
actual=corners('POSITION')[:,:,[0,2,1]]*[1000,-1000,1000]
st=corners('TEXCOORD_0')
assert np.allclose(actual,xyz,rtol=0,atol=.0002)
assert np.allclose(st,uv*[1,-1]+[0,1],rtol=0,atol=1e-6)

def measure(points,coords):
    # Same per-corner Jacobian and rest-area weighting as verify5.py.
    edges=points[:,1:]-points[:,:1]
    area=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    assert np.all(area>0)
    jac=edges.transpose(0,2,1)@np.linalg.inv((coords[:,1:]-coords[:,:1]).transpose(0,2,1))
    sv=np.linalg.svd(jac,compute_uv=False)
    return weighted_percentile(sv[:,0]/sv[:,1],area,90)

result={}
for key,vertices,limit in [('L',left,3.0),('R',right,3.0),('body',tri.ravel(),1.5)]:
    mask=np.isin(tri,vertices).any(1)
    assert mask.sum()==(7250 if key=='body' else 342)
    p90=measure(xyz[mask],uv[mask])
    exported=measure(actual[mask],st[mask])
    assert abs(p90-exported)<1e-4
    result[key]=dict(triangles=int(mask.sum()),local_stretch_p90=p90,glb_stretch_p90=exported,
                     limit=limit,passed=max(p90,exported)<=limit)
print(json.dumps(result,indent=2))
(dest/'bell_quality.json').write_text(json.dumps(dict(**result,source_sha256=digest),indent=2)+'\n')
if not all(row['passed'] for row in result.values()):
    sys.exit('Stop before S6 production. The fixed 4B rest mesh and UVs exceed the paint gate.')
