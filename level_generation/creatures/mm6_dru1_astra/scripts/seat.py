"""Final contact projection of the two outer rails after bone reduction."""
import numpy as np,json
from mathutils import Matrix,Vector
from pathlib import Path
from mathutils.bvhtree import BVHTree
w=Path(__file__).resolve().parents[1]/'work'
d=dict(np.load(w/'drape_motion.npz'))
mesh=np.load(w/'surface.npz')
V,T,G=mesh['v'],mesh['tri'],mesh['tag']
sec=json.loads((w/'sections.json').read_text())
coat=np.array(sec['Cloak'])
names=d['names'].tolist()
W=d['weights']
H=d['H']
tri=T[np.isin(G,['Arm','Bodice','Neck','Skin','Leather edge']) & (V[T,2].max(1)>1.05)]
used,ii=np.unique(tri,return_inverse=True)
faces=ii.reshape(-1,3).tolist()
sides=[]
for cols,stations in [(range(5),[0,1]),(range(20,15,-1),[9,8])]:
    bones=[names.index('B_Cloak_'+str(x)+'_0') for x in stations]
    strip=coat[1,3:6,:][:,cols]
    pairs=np.concatenate([np.stack([strip[:2],strip[:2]],axis=-1).reshape(-1,2),
                          np.stack([strip[:-1],strip[1:]],axis=-1).reshape(-1,2),
                          np.stack([strip[:,:-1],strip[:,1:]],axis=-1).reshape(-1,2),
                          np.stack([strip,strip],axis=-1).reshape(-1,2)])
    outside=np.array(sec['rails'])[0 if stations[0]==0 else 1,1,3:10]
    pairs=np.vstack([pairs,np.c_[outside,outside]])
    weight=W[pairs][:,:,bones].mean(1)
    sides.append((pairs,weight,bones))
for key in [n[:-1] for n in d if n.endswith('X')]:
    frames=[]
    for f,(x,r) in enumerate(zip(d[key+'X'],d[key+'R'])):
        a=(W@r.reshape(len(H),9)).reshape(-1,3,3)
        v=(a@V[:,:,None])[:,:,0]+W@(x-(r@H[:,:,None])[:,:,0])
        bvh=BVHTree.FromPolygons(v[used].tolist(),faces,all_triangles=True)
        for pairs,weight,bones in sides:
            if key=='Attack' and bones[0]==names.index('B_Cloak_0_0'):
                # Keep the trailing seam behind the turning shoulder.
                for j in (0,1):
                    i=names.index(f'B_Cloak_{j}_1')
                    push=.041*np.clip(min((f-24)/6,(58-f)/6),0,1)*r[3,:,1]
                    x[i]+=push
                    v+=W[:,i,None]*push
            pts=v[pairs].mean(1)
            shift=np.zeros((2,3))
            for _ in range(12):
                contacts=[bvh.find_nearest(t) for t in pts+weight@shift]
                normals=np.array([t[1] for t in contacts])
                dist=np.array([t[3] for t in contacts])
                sign=np.einsum('ij,ij->i',normals,pts+weight@shift-np.array([t[0] for t in contacts]))
                dist[sign<0]*=-1
                delta=np.maximum(0,.004-dist)
                for k in (0,5):
                    if dist[k]>.010:delta[k]=.010-dist[k]
                J=(weight[:,:,None]*normals[:,None,:]).reshape(-1,6)
                # Pitch supplies the difference in clearance across a rounded shoulder.
                length=.041
                axis=r[3,:,0]
                offsets=V[pairs].mean(1)[:,None]-H[bones]
                radial=np.einsum('ijk,nik->nij',r[bones],offsets)
                angular=np.cross(axis,radial)/length
                J=np.c_[J,np.einsum('nij,nj->ni',angular,normals)*weight]
                move=np.zeros(8)
                for h in np.flatnonzero(delta):
                    amp=J[h]@J[h]
                    if amp<.06:continue
                    push=delta[h]-J[h]@move
                    if push*delta[h]>0:move+=push*J[h]/amp
                shift+=move[:6].reshape(2,3)*.65
                for m,b in enumerate(bones):
                    angle=np.clip(.65*move[6+m]/length,-.08,.08)
                    old=r[b].copy()
                    r[b]=np.array(Matrix.Rotation(float(angle),3,Vector(axis)))@old
                    pts+=weight[:,m,None]*(offsets[:,m]@(r[b]-old).T)
                if np.max(abs(move))<.00015:break
            x[bones]+=shift
            v+=W[:,bones]@shift
        a=(W@r.reshape(len(H),9)).reshape(-1,3,3)
        frames.append((a@V[:,:,None])[:,:,0]+W@(x-(r@H[:,:,None])[:,:,0]))
    np.save(w/(key+'_skin.npy'),np.asarray(frames,np.float32))
    print(key,flush=True)
np.savez(w/'seated.npz',**d)
