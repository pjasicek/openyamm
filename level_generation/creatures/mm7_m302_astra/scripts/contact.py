"""Direct closed-mesh intersections in the export and the four extreme additive looks."""
import sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion,Vector
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from fk import G
g=G('',P/'export/mm7_m302.glb')
cg=G('',P.parents[2]/'assets_source/worlds/mm7/models/mm7_m302_club.glb')
tags=np.load(P/'work/tags.npy')
def get(g):
    V=[];F=[];J=[];W=[]
    for p in g.j['meshes'][0]['primitives']:
        a=p['attributes']
        F.append(g.acc(p['indices']).astype(int).reshape(-1,3)+sum(map(len,V)))
        V.append(g.acc(a['POSITION']))
        if 'JOINTS_0' in a:
            J.append(g.acc(a['JOINTS_0']));W.append(g.acc(a['WEIGHTS_0']))
    return np.vstack(V),np.vstack(F),J,W
v,f,j,w=get(g);j=np.vstack(j);w=np.vstack(w)
cv,cf,*_=get(cg)
F=np.vstack([f,cf+len(v)]);tags=np.r_[tags,np.repeat('club',len(cv))]
G0={'beard':'beard locks','head':'face cap ear nape burn moustache lip lid nose hook brow eye','cap':'hook','upper':'burn moustache',
    'coat':'edge shirt vest belt stud buckle Rarmhole Larmhole','club':'club','trunk':'vest shirt belt buckle edge'}
for s in 'RL':
    G0[s+'hand']=s+'palm '+' '.join(s+'digit'+str(i) for i in range(5))
    G0[s+'cuff']=s+'brace '+s+'rivets'
    G0[s+'arm']=s+'sleeve'
    G0[s+'leg']=' '.join(s+k for k in ('leg','cuff','sole','boot','laces'))
    for i in range(5):G0[s+str(i)]=s+'digit'+str(i)
G0['palm']='Rpalm'
sel={k:np.isin(tags,m.split()) for k,m in G0.items()}
ix={k:np.where(m)[0] for k,m in sel.items()}
faces={k:np.searchsorted(ix[k],F[m[F].all(1)]).tolist() for k,m in sel.items()}
sk=g.j['skins'][0]
ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
names=[g.n[i]['name'] for i in sk['joints']]
local=np.einsum('vkab,vb->vka',ib[j],np.c_[v,np.ones(len(v))])*w[:,:,None]
def vertices(M):
    mats=np.array([M[k] for k in names])
    return np.vstack([np.einsum('vkab,vkb->va',mats[j,:,:],local)[:,:3],cv@M['Sword'][:3,:3].T+M['Sword'][:3,3]])*1000
pairs=[('beard','coat'),('cap','coat'),('upper','coat'),('head','coat'),('Lhand','Rhand'),('Lcuff','Rcuff'),('Rleg','Lleg')]
for s in 'RL':
    for k in ['hand','cuff','arm','leg']:
        pairs+=[(s+k,part) for part in ('head','beard','club')]
    for k in ['hand','cuff']:
        pairs+=[(s+k,p) for p in ('coat','Lleg','Rleg',('L' if s=='R' else 'R')+'arm')]
pairs+=[(side+'arm','trunk') for side in 'RL']
pairs+=[('club','coat'),('club','head'),('club','beard')]
def depth(points,bvh):
    d=[]
    for p in points:
        r,n,i,dist=bvh.find_nearest(p)
        d.append(dist if (Vector(p)-r).dot(n)>0 else -dist)
    return min(d)
def check(M,turn,number):
    V=vertices(M)
    tree={}
    low={k:V[u].min(0) for k,u in ix.items()}; high={k:V[u].max(0) for k,u in ix.items()}
    def bvh(k):
        if k not in tree:tree[k]=BVHTree.FromPolygons(V[ix[k]].tolist(),faces[k],all_triangles=True)
        return tree[k]
    if not turn:
        gripM=np.linalg.inv(M['Sword'])
        local_grip=V[ix['Rhand']]@gripM[:3,:3].T+1000*gripM[:3,3]
        if c=='Standing' and not number:
            global first_grip
            first_grip=local_grip
        if 'first_grip' in globals():assert np.max(abs(local_grip-first_grip))<.01
    if c=='Standing' and not number and not turn:
        for k in ['R0','R1','R2','R3','R4','palm']:
            print('grip',k,round(depth(V[ix[k]],bvh('club')),2),'pairs',len(bvh(k).overlap(bvh('club'))))
    if c=='Fidget' and not turn and 14<=number<=55:
        print('touch',number,round(depth(V[ix['Lhand']],bvh('beard')),2))
    for k,l in pairs:
        if turn and not ({'head','beard','cap','upper'}&{k,l}):continue
        if (high[k]<low[l]).any() or (high[l]<low[k]).any():continue
        cross=bvh(k).overlap(bvh(l))
        if not cross:continue
        points,other=np.array(cross).T
        near=V[ix[k][np.unique(np.array(faces[k])[points])]]
        val=depth(near,bvh(l))
        detail=','.join(sorted(set(tags[ix[k][np.array(faces[k])[points,0]]])))+' vs '+','.join(sorted(set(tags[ix[l][np.array(faces[l])[other,0]]])))
        record.setdefault((k,l,bool(turn)),[]).append((round(val,2),number,turn,len(cross),detail))
def look(M,yaw,pitch):
    out=M.copy()
    q=Quaternion((0,1,0),np.radians(yaw))@Quaternion((1,0,0),-np.radians(pitch))
    half=np.array(Quaternion(q.axis,q.angle/2).to_matrix())
    def apply(i):
        k=g.n[i]['name'];out[k]=mat@out[k]
        for j in g.n[i].get('children',[]):apply(j)
    for k in ['B_Neck','B_Head']:
        mat=np.eye(4);mat[:3,:3]=half
        p=out[k][:3,3];mat[:3,3]=p-half@p
        apply(g.name[k])
    return out
args=sys.argv[sys.argv.index('--')+1:]
limits=(45,25) if 'live' in args else (30,15)
if 'live' in args:args.remove('live')
print('limits +-',limits)
for a in g.j['animations']:
    c=a['name']
    if args and c not in args:continue
    t,m=g.world(c);record={}
    for i in range(len(t)):
        M={k:v[i] for k,v in m.items()}
        check(M,(),i)
        if c in ['Dead','Death']:continue
        for y in [-limits[0],limits[0]]:
            for p in [-limits[1],limits[1]]:
                check(look(M,y,p),(y,p),i)
    print(c,len(t),'keys')
    for k,a in record.items():print(*k,len(a),min(a),min(i[1] for i in a),max(i[1] for i in a))
