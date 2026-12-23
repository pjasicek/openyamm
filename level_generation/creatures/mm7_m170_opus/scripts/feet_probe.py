import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/'; g=np.load(P+'work/rig.npz'); c=np.load(P+'work/clips.npz'); N=[str(x) for x in g['names']]; V,W,T=g['v'],g['w'],g['f']; PT=np.array([str(x) for x in g['parts']])[g['part']]; fp=PT[T[:,0]]
def tree(X,F): u,i=np.unique(F,return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(),i.reshape(-1,3).tolist(),epsilon=0.)
for k in ('Death','Run'):
    R,p=c[k+'|R'],c[k+'|p']; A=R@g['R'].transpose(0,2,1); t=p-np.einsum('fjab,jb->fja',A,g['pos'])
    for f in range(len(R)):
        X=np.einsum('vj,jab,vb->va',W,A[f],V,optimize=True)+W@t[f]; S=tree(X,T[fp=='Skirt'])
        for n in ('Shoe.L','Shoe.R','Shin.L','Shin.R'):
            F=T[fp==n]; q=S.overlap(tree(X,F))
            if not q: continue
            C=X[F[[j for _,j in q]]].mean((0,1)); best=None; ax=X[PT=='Skirt'][V[PT=='Skirt'][:,2]>.9].mean(0)-X[F].mean((0,1)); ax/=np.linalg.norm(ax)
            for mag in np.arange(.005,.09,.005):
                for d in [ax]+[np.array(x,float)/np.linalg.norm(x) for x in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(1,0,1),(-1,0,1),(1,0,-1),(-1,0,-1))]:
                    Y=X.copy(); m=np.isin(PT,[n,n.replace('Shoe','Shin')]); Y[m]+=d*mag
                    if not S.overlap(tree(Y,T[np.isin(fp,[n,n.replace('Shoe','Shin')])])): best=(round(mag,3),d.round(2).tolist()); break
                if best: break
            print(k,f,n,len(q),'at',C.round(2).tolist(),'free by',best)
