"""Keep the whole free edge of the panel close to the advancing leg at each gait sample."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from pathlib import Path
import json
w=Path(__file__).resolve().parents[1]/'work'
d=dict(np.load(w/'motion.npz'))
mesh=np.load(w/'surface.npz')
V,T,G=mesh['v'],mesh['tri'],mesh['tag']
panel=np.array(json.loads((w/'sections.json').read_text())['Panel'])
names=d['names'].tolist()
W,H=d['weights'],d['H']
legs,tri=np.unique(T[G=='Leg'],return_inverse=True)
tri=tri.reshape(-1,3).tolist()
joints=[names.index(f'B_Panel_{i}') for i in [2,3]]
ids=panel[1,3:].flatten()
weight=W[ids][:,joints]
offset=V[ids,None]-H[joints]
# Include points between rows. A long triangle can cut the thigh even
# when its endpoints clear it.
sample=np.eye(len(ids))
sample=np.vstack([sample,.5*(sample[:-5]+sample[5:]),.5*sample[:5]])
lower=np.r_[np.full(20,.014),np.full(15,.011),np.full(5,.006)]
upper=np.r_[np.full(20,.042),np.full(20,.3)]
for key in ['Walking','Jog']:
    clip=np.load(w/(key+'_skin.npy'))
    x=d[key+'X'][:-1,joints]
    r=d[key+'R'][:-1,joints]
    n=len(x)
    trees=[BVHTree.FromPolygons(v[legs].tolist(),tri,all_triangles=True) for v in clip[:-1]]
    # Keep the sheet centred over the advancing thigh instead of folding
    # the tip back into the gap between the legs.
    scale=np.array([.76,1.,1.,1.15,1.,1.,1.,1.])
    delta=np.zeros((n,8))
    for iteration in range(38):
        for f,tree in enumerate(trees):
            row=delta[f].reshape(2,4)
            turn=np.array([Matrix.Rotation(float(a/.058),3,'Z') for a in row[:,3]])
            rel=np.einsum('ijk,nik->nij',r[f]@turn,offset)
            pts=np.einsum('ij,ijk->ik',weight,rel+x[f]+row[:,:3])
            pts=sample@pts
            pts[-5:]+=.5*clip[f,panel[1,2]]
            nearest=[tree.find_nearest(p) for p in pts]
            vec=pts-np.array([t[0] for t in nearest])
            dist=np.array([t[3] for t in nearest])
            sign=np.einsum('ij,ij->i',vec,np.array([t[1] for t in nearest]))
            dist[sign<0]*=-1
            normal=vec/np.where(abs(dist)<1e-8,1,dist)[:,None]
            J=np.zeros((len(pts),2,4))
            J[:,:,:3]=normal[:,None]*(sample@weight)[:,:,None]
            yaw=np.einsum('ij,jkl->ikl',sample,np.cross(r[f,:,:,2],rel)*weight[:,:,None])
            J[:,:,3]=np.einsum('nij,nj->ni',yaw,normal)/.058
            J=J.reshape(-1,8)
            J*=scale
            correction=np.clip(dist,lower,upper)-dist
            step=np.zeros(8)
            for i in np.argsort(abs(correction)):
                if not correction[i]:continue
                error=correction[i]-J[i]@step
                if error*correction[i]>0:step+=J[i]*error/(.001+J[i]@J[i])
            delta[f]+=.65*step*scale
        if key=='Jog':
            target=x[:,0,0]+delta[:,0]-x[:,1,0]
            delta[:,4]+=.34*(target-delta[:,4])
            delta[:,0]*=.975
        delta+=(.16 if iteration<32 else .036)*(np.roll(delta,1,0)+np.roll(delta,-1,0)-2*delta)
    for f,row in enumerate(delta.reshape(n,2,4)):
        x[f]+=row[:,:3]
        r[f]=r[f]@np.array([Matrix.Rotation(float(a/.058),3,'Z') for a in row[:,3]])
        both=panel[:,3:].flatten()
        local=np.einsum('ijk,nik->nij',r[f],V[both,None]-H[joints])
        clip[f,both]=np.einsum('ij,ijk->ik',W[both][:,joints],local+x[f])
    d[key+'X'][:,joints]=x[list(range(n))+[0]]
    d[key+'R'][:,joints]=r[list(range(n))+[0]]
    print(key,np.round(np.abs(delta).max(0),3))
    clip[-1]=clip[0]
    np.save(w/(key+'_skin.npy'),clip)
np.savez(w/'motion.npz',**d)
