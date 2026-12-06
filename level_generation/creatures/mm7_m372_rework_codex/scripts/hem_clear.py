"""Gather the fallen skirt toward the waist and across the hips, measuring the shoe and lining triangles."""
from common import *
from igl.copyleft.cgal import intersect_other
from scipy.ndimage import gaussian_filter1d
import igl
path=Path(sys.argv[1]);out=Path(sys.argv[2]);m=model(path);g=Glb(path)
pr=m.primitives[0];pos=pr['positions'];tri=pr['triangles'];names=[n['name'] for n in g.j['nodes']]
nodes={s:i for i,s in enumerate(names)};pel=nodes['FHP Pelvis']
W=np.zeros((len(pos),len(names)))
for j in range(4):np.add.at(W,(np.arange(len(pos)),np.asarray(m.joints)[pr['joints'][:,j]]),pr['weights'][:,j])
dom=np.array(names)[W.argmax(1)];lab=components(pos,tri);gown=lab==lab[np.argmin(abs(pos[:,1]-.65)+abs(pos[:,0]))]
sleeve=(np.char.startswith(dom,'Sleeve')|np.array([any(t in n for t in ('Forearm','UpperArm','Hand','Finger')) for n in dom]))&gown
center=pos[tri].mean(1);cloth=gown[tri[:,0]]&~sleeve[tri].any(1)&(center[:,1]>.165)&(center[:,1]<.83)
feet=np.isin(lab[tri[:,0]],np.unique(lab[pos[:,1]<.011]))
def sub(mask):
    v,f=np.unique(tri[mask],return_inverse=True)
    return v,np.ascontiguousarray(f.reshape(-1,3))
fv,ft=sub(feet);cv,ct=sub(cloth)
joints=[n for n,s in enumerate(names) if s.startswith(('xfr','xbk','xrt'))];rest=m.world({})
levels=smooth((1.0-rest[joints,1,3])/.86)
rad=rest[joints,:3,3]-rest[pel,:3,3];rad[:,1]=0;rad=unit(rad)
a=g.j['animations'][m.clips['Death']];ia=a['samplers'][0]['input'];ts=g.acc(ia)
pairs=np.array([(lift,wide) for lift in (0,.025,.05,.075,.10,.125,.155,.185) for wide in (0,.02,.04,.065,.09)])
frames=[];axes=[];rotations=[]
for t in ts:
    mat=m.world(m.sample('Death',t));v=m.skinned_positions(mat)[0][0];turn=mat[pel,:3,:3]@rest[pel,:3,:3].T
    # Draw the opening along the legs, leaving the belt fixed. The widened panel travels in the floor plane.
    up=turn[:,1].copy();up[1]=max(up[1],0);up=unit(up)
    wide=rad@turn.T;wide[:,1]=0;wide=unit(wide)
    field=np.stack((levels[:,None]*up,levels[:,None]*wide),axis=-1);axes.append(field);rotations.append(mat[:,:3,:3])
    influence=np.einsum('vj,jda->vda',W[cv][:,joints],field)
    frames.append((np.ascontiguousarray(v[fv]),np.ascontiguousarray(v[cv]),influence))
def clear(k,v,margin):
    shoe,cloth,field=frames[k];q=np.ascontiguousarray(cloth+field@v)
    if len(intersect_other(shoe,ft,q,ct,True,True)[0]):return False
    return not margin or igl.point_mesh_squared_distance(shoe,q,ct)[0].min()>.002**2
jump=np.sum((pairs[:,None]-pairs[None])**2,axis=2)*1000;cost=np.linalg.norm(pairs,axis=1)*200;trace=[]
for k in range(len(ts)):
    mask=np.array([clear(k,pr,True) for pr in pairs])
    ok=np.array([True if b else clear(k,pr,False) for b,pr in zip(mask,pairs)])
    local=np.where(mask,0,np.where(ok,.9,200))+np.linalg.norm(pairs,axis=1)
    if k==0:local[1:]+=200
    pathcost=cost[:,None]+jump;prev=pathcost.argmin(0);cost=local+pathcost[prev,np.arange(len(pairs))];trace.append(prev)
ix=cost.argmin();chosen=[]
for prev in reversed(trace):chosen.append(ix);ix=prev[ix]
raw=pairs[chosen[::-1]];fitted=gaussian_filter1d(raw,1.8,axis=0,mode='nearest');fitted[0]=0
for _ in range(3):
    miss=np.array([not clear(k,r,False) for k,r in enumerate(fitted)])
    if not miss.any():break
    fitted+=(raw-fitted)*np.minimum(1,gaussian_filter1d(miss.astype(float),1)*2)[:,None]
left=[k for k,r in enumerate(fitted) if not clear(k,r,False)]
offset=np.zeros((len(ts),len(names),3));offset[:,joints]=np.einsum('tjda,ta->tjd',np.array(axes),fitted);rots=np.array(rotations)
def channel(a,j,d):
    for ch in a['channels']:
        if ch['target']==dict(node=j,path='translation'):return a['samplers'][ch['sampler']]
    outid=g.add(d,5126,'VEC3');a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=j,path='translation')))
    a['samplers'].append(dict(input=a['samplers'][0]['input'],output=outid,interpolation='LINEAR'))
    return a['samplers'][-1]
dead=g.j['animations'][m.clips['Dead']]
for j in joints:
    par=m.parent[j];loc=np.einsum('tji,tj->ti',rots[:,par],offset[:,j]-offset[:,par])
    if np.max(abs(loc))<1e-8:continue
    sm=channel(a,j,np.tile(m.rest[j][0],(len(ts),1)));tr=g.acc(sm['output'])+loc;g.put(sm['output'],tr)
    ds=channel(dead,j,np.tile(m.rest[j][0],(2,1)));g.put(ds['output'],np.tile(tr[-1],(len(g.acc(ds['input'])),1)))
g.save(out);out.with_suffix('.hem-fit.json').write_text(json.dumps(dict(before=sum(not clear(k,np.zeros(2),False) for k in range(len(ts))),remaining_keys=left,max_gather_mm=float(1000*fitted[:,0].max()),max_spread_mm=float(1000*fitted[:,1].max()),frames=len(ts)),indent=2))
