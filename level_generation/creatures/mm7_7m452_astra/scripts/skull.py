"""Check the head through the landing. Compare the exported smooth normals and triangles in the head frame."""
from actor import *
t,W=g.world('Death')
if not final:normals=np.vstack([g.acc(m['attributes']['NORMAL']) for m in g.j['meshes'][0]['primitives']])
H='B_Head'
skin=(tagsV=='Skin') & ids(H) & (body.W.max(1)>.99999)
f=F[skin[F].all(1)]
assert len(f)>500
area_normals=lambda x:np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])
base=area_normals(body.V)
with open(O/'checks/head.txt','w') as log:
    print('Death frames',len(t),'rigid head triangles',len(f),file=log)
    err=np.max(abs(np.linalg.norm(normals[skin],axis=1)-1))
    print('max normal length error',err,file=log)
    assert err<1e-5
    for i in range(len(t)):
        M=W[H][i]
        stretch=np.linalg.svd(np.stack([M[:3,:3],W['B_Neck'][i,:3,:3]]),compute_uv=False)
        posed=(vertices(W,i)@C-M[:3,3])@M[:3,:3]@np.linalg.inv(body.ib[names.index(H),:3,:3]).T
        a=area_normals(posed)
        ratio=np.linalg.norm(a,axis=1)/np.linalg.norm(base,axis=1)
        flips=int(np.sum((base*a).sum(1)<=0))
        print(i,'scale min max',stretch.min(),stretch.max(),'area ratio',ratio.min(),ratio.max(),'flips',flips,file=log)
        assert np.max(abs(stretch-1))<.00001 and not flips and np.max(abs(ratio-1))<.001
