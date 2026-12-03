from common import *
from merge_head_material import compact
ARCH=ROOT/'work/review1-before'
PARENT=ARCH/'source'/BODY.name
W=ROOT/'work/revision1'
V=ROOT/'review/revision1'
assert sha(PARENT)=='91ba5e904b7e1c9349d921ec1400c49eda22963a21901f6a68de8e8cfd5229a6'
def write_glb(g,path):
    g.json,g.bin=compact(g.json,g.bin)
    tmp=path.with_suffix('.tmp');g.write(tmp);tmp.replace(path)
def key(g,a,j,kind,t,v):
    v=np.array(v)
    if kind=='rotation':
        v[1:]*=np.cumprod(np.where((v[1:]*v[:-1]).sum(1)<0,-1.,1.))[:,None]
    target=dict(node=j,path=kind)
    c=next((c for c in a['channels'] if c['target']==target),None)
    if c is None:
        c=dict(target=target,sampler=len(a['samplers']));a['channels'].append(c);a['samplers'].append({})
    a['samplers'][c['sampler']]=dict(input=t,output=g.append_accessor(v,'VEC4' if kind=='rotation' else 'VEC3'),interpolation='LINEAR')
def swing(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b)
    return R.from_rotvec(unit(v)*np.arctan2(np.linalg.norm(v),a@b)).as_matrix()
