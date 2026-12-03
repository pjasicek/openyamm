"""Anchor the far right vane at its mantle, then mirror the final visible vertex weights onto every shadow."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
from glb import Glb
src=P/'export/mm6_hrp.glb';g=Glb(src);skin=g.doc['skins'][0]['joints'];names=np.array([g.doc['nodes'][j]['name'] for j in skin])
def attrs(pr):return {k:g.accessor(v) for k,v in pr['attributes'].items()}
def dense(a):
    x=np.zeros((len(a['POSITION']),len(skin)))
    for slot in (0,1):
        if 'JOINTS_'+str(slot) in a:np.add.at(x,(np.arange(len(x))[:,None],a['JOINTS_'+str(slot)]),a['WEIGHTS_'+str(slot)])
    return x
body,head,wing=g.doc['meshes'][3]['primitives'];b=attrs(body);a=attrs(wing);bw=dense(b);ww=dense(a)
bx=b['POSITION'];wx=a['POSITION'];bn=names[bw.argmax(1)];wn=names[ww.argmax(1)]
tr=g.accessor(body['indices']).reshape(-1,3)
tr=tr[np.isin(bn[tr],['Spine','Spine1','Spine2','Neck','RShoulder']).all(1)]
ids=np.flatnonzero((wn=='RWing0')&(wx[:,0]>-.19));surf=bx[tr]
near=cKDTree(surf.mean(1)).query(wx[ids],k=20)[1];ss=surf[near].reshape(-1,3,3)
cp,bc=closest_on_triangles(np.repeat(wx[ids],20,axis=0),*ss.transpose(1,0,2));cp=cp.reshape(-1,20,3);bc=bc.reshape(-1,20,3)
d=np.linalg.norm(cp-wx[ids,None],axis=2);k=d.argmin(1);ri=np.arange(len(ids));distance=d[ri,k]
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
amount=(smooth((.049-distance)/.019) if '--firm' in sys.argv else smooth((.031-distance)/.022))*smooth((wx[ids,0]+.19)/.035)
f=tr[near[ri,k]];normal=np.cross(bx[f[:,1]]-bx[f[:,0]],bx[f[:,2]]-bx[f[:,0]]);normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-10)
old_root=wx[ids].copy();p=cp[ri,k]-.003*normal
wx[ids]+=(p-wx[ids])*amount[:,None]
w=(bw[f]*bc[ri,k,:,None]).sum(1)
ww[ids]+=(w-ww[ids])*amount[:,None]
width=8 if 'JOINTS_1' in a else 4
j=np.argsort(-ww,axis=1,kind='stable')[:,:width];weights=np.take_along_axis(ww,j,axis=1);weights/=weights.sum(1,keepdims=True)
g.set_accessor(wing['attributes']['POSITION'],wx)
for slot in range(width//4):
    for key,v in [('JOINTS_',j),('WEIGHTS_',weights)]:g.set_accessor(wing['attributes'][key+str(slot)],v[:,slot*4:slot*4+4])
for lod in range(4):
    sh=g.doc['meshes'][lod+4]['primitives'][0];pieces=[];tri=[];off=0
    for v in g.doc['meshes'][lod]['primitives']:
        at=attrs(v);pieces.append(at);tri.extend(off+g.accessor(v['indices']).ravel());off+=len(at['POSITION'])
    for k,i in sh['attributes'].items():
        g.set_accessor(i,np.concatenate([a[k] if k in a else np.zeros_like(a[k.replace('_1','_0')]) for a in pieces]))
    g.set_accessor(sh['indices'],np.array(tri))
g.save(src)
print(json.dumps(dict(far_root_wedges=int((amount>.001).sum()),fully_anchored=int((amount>.95).sum()),largest_root_move_mm=float(1000*np.max(np.linalg.norm(wx[ids]-old_root,axis=1))))))
