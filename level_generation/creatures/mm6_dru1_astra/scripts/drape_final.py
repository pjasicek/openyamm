"""Final contact projection of the two outer rails after bone reduction."""
import numpy as np,json,sys
from mathutils import Matrix,Vector
from pathlib import Path
from mathutils.bvhtree import BVHTree
w=Path(__file__).resolve().parents[1]/'work'
ease='transitions' in sys.argv
refine=ease or 'refine' in sys.argv
d=dict(np.load(w/('motion.npz' if refine else 'free.npz')))
mesh=np.load(w/'surface.npz')
V,T,G=mesh['v'],mesh['tri'],mesh['tag']
sec=json.loads((w/'sections.json').read_text())
coat=np.array(sec['Cloak'])
names=d['names'].tolist()
W=d['weights']
H=d['H']
tri=T[np.isin(G,['Arm','Bodice','Neck','Skin','Leather edge']) & (V[T,2].max(1)>1.05)]
if refine:
    tri=np.vstack([tri,T[np.isin(G,['Gold','Armlet']) & (abs(V[T,0]).min(1)>.14)]])
used,ii=np.unique(tri,return_inverse=True)
faces=ii.reshape(-1,3).tolist()

# Include the long triangles between rows, also the outer edge binding.
mask=np.isin(T,np.r_[coat.ravel(),np.ravel(sec['rails'])]).all(1)&(V[T,2].max(1)>1.25)
patch=T[mask]

anchors=coat[1,3:5][:,[0,-1]].flatten()
bones=[names.index(f'B_Cloak_{j}_{k}') for j in (0,1,2,7,8,9) for k in (0,1)]
weights=W[:,bones]
samples=np.array([[a,b,4-a-b] for a in range(5) for b in range(5-a)])/4
def skin():
    a=(W@r.reshape(len(H),9)).reshape(-1,3,3)
    return (a@V[:,:,None])[:,:,0]+W@(x-(r@H[:,:,None])[:,:,0])
for key in [n[:-1] for n in d if n.endswith('X')]:
    if ease and key in ('Standing','Walking','Jog','Dead'):continue
    if refine and not ease and key not in ('Fidget','Jog','Death'):continue
    frames=[]
    moves=[]
    for f,(x,r) in enumerate(zip(d[key+'X'],d[key+'R'])):
        edge=min(f,len(d[key+'X'])-1-f) if key!='Death' else f
        if (ease and not 0<edge<7) or (not ease and refine and key=='Death' and f!=45):
            frames.append(skin())
            continue
        if not refine and key in ['Death','Dead']:
            amount=1 if key=='Dead' else np.clip((f-42)/10,0,1)
            x[61:64]+=.012*r[3,:,0]*amount
        v=skin()
        bvh=BVHTree.FromPolygons(v[used].tolist(),faces,all_triangles=True)
        pivots=x[bones].copy()
        pivots[0]=v[anchors[[0,2]]].mean(0)
        pivots[6]=v[anchors[[1,3]]].mean(0)
        initial=x[bones].copy()
        if refine and (ease or key=='Death'):
            base=T[np.isin(G,['Arm','Skin','Bodice','Neck','Leather edge'])]
            bvh=BVHTree.FromPolygons(v.tolist(),base.tolist(),all_triangles=True)
        for iteration in range(40 if refine else 24):
            tree=BVHTree.FromPolygons(v.tolist(),patch.tolist(),all_triangles=True)
            hits=sorted(set(a for a,b in tree.overlap(bvh)))
            delta=np.zeros((len(bones),6))
            def project(ids,bary,n,dist):
                offsets=(V[ids,None]-H[bones])
                radial=np.einsum('ijk,nik->nij',r[bones],offsets)+x[bones]-pivots
                influence=weights[ids]*bary[:,None]
                axes=np.einsum('ni,nij->ij',influence,radial)/.036
                J=np.c_[influence.sum(0)[:,None]*n,np.cross(axes,n)]
                scale=(J*J).sum()
                if scale<.025:return
                move=dist-(delta*J).sum()
                if move*dist>0:delta[:]+=np.clip(move,-.008,.008)*J/scale
            for i in anchors:
                h,n,_,dist=bvh.find_nearest(v[i])
                n=np.array(n)
                if refine and dist>.014:
                    n=(v[i]-np.asarray(h))/dist
                else:
                    dist=np.dot(v[i]-h,n)
                if dist>(.014 if refine and key!='Death' else .0128) or dist<(.001 if refine else .003):
                    project([i],np.ones(1),n,np.clip(dist,.003,.013)-dist)
            for i in hits:
                ids=patch[i]
                pts=samples@v[ids]
                def depth(pt):
                    h,n,_,_=bvh.find_nearest(pt)
                    return (np.dot(pt-h,n),np.array(n))
                depths=[depth(pt) for pt in pts]
                j=min(range(len(pts)),key=lambda j:depths[j][0])
                dist,n=depths[j]
                blend=samples[j]@weights[ids]
                project(ids,samples[j] if blend@blend>.06 else np.ones(3)/3,n,.0017-min(0,dist))
            if np.abs(delta).max()<.00009:break
            for i in np.flatnonzero(abs(delta).max(1)):
                b=bones[i]
                axis=delta[i,3:]
                angle=.75*np.linalg.norm(axis)/.036
                rotation=np.array(Matrix.Rotation(float(angle),3,Vector(axis))) if angle>1e-8 else np.eye(3)
                r[b]=rotation@r[b]
                x[b]=pivots[i]+rotation@(x[b]-pivots[i])+.75*delta[i,:3]
            v=skin()
        shift=x[bones]-initial
        frames.append(skin())
        moves.append(abs(shift).max())
    np.save(w/(key+'_skin.npy'),np.asarray(frames,np.float32))
    print(key,round(max(moves),4),flush=True)
np.savez(w/('motion.npz' if refine else 'fitted.npz'),**d)
