"""Takes the triangles that hidden.py found out of the game mesh: work/rig.npz (kept whole as work/rig_full.npz)."""
from geo import *
full=P/'work/rig_full.npz'; g=dict(np.load(full,allow_pickle=True)); h=np.load(P/'work/hidden.npz'); f=g['f']; part=g['parts'][g['part'][f[:,0]]].astype(str); hid=np.zeros(len(f),bool)
for n in np.unique(part):
    if n in ('Loin','Plate.Back'): continue          # they turn a lot, and a missing underside would show; the pelt was checked by unhide.py
    a,b=np.flatnonzero(part==n),np.flatnonzero(h['lab']==n); assert len(a)==len(b),n; hid[a]=h['hid'][b]
# Skin keeps a ring of hidden triangles beside every visible one; the rest was checked in every frame by unhide.py.
_,w=np.unique(np.round(g['v']*1e6).astype(np.int64),axis=0,return_inverse=True); w=w.ravel()
seen=np.zeros(w.max()+1,bool); solid=np.isin(part,['Skin','Head','Hair']); seen[w[f[~hid&solid]].ravel()]=True
hid&=~(solid&seen[w[f]].any(1))
# The thigh cords are open toward the skin. From behind one looks into them at the front of the thigh: close that part (smallest area over the open edge).
add=[]; q=w[f[part=='HipCord.R']]; es=set(map(tuple,np.vstack([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]).tolist())); nx={a:b for a,b in es if (b,a) not in es}; back={}
for a,b in zip(w[f[part=='HipCord.R']].ravel().tolist(),f[part=='HipCord.R'].ravel().tolist()): back.setdefault(a,b)
done=set()
for a0 in list(nx):
    if a0 in done: continue
    L=[a0]
    while nx.get(L[-1],L[0])!=L[0] and len(L)<80: L.append(nx[L[-1]])
    done|=set(L); L=L[::-1]; X=np.array([g['v'][back[a]] for a in L]); n=len(L); cost=np.zeros((n,n)); cut=np.zeros((n,n),int)
    for d in range(2,n):
        for i_ in range(n-d):
            j=i_+d; c=[cost[i_,k]+cost[k,j]+np.linalg.norm(np.cross(X[k]-X[i_],X[j]-X[i_])) for k in range(i_+1,j)]; k=int(np.argmin(c)); cost[i_,j]=c[k]; cut[i_,j]=i_+1+k
    todo=[(0,n-1)]
    while todo:
        a,b=todo.pop()
        if b-a<2: continue
        k=cut[a,b]; todo+=[(a,k),(k,b)]
        if X[[a,k,b]].mean(0)[1]<-.03: add.append([back[L[x]] for x in (a,k,b)])
print('cord undersides closed with',len(add),'triangles'); f=np.vstack([f,np.array(add,f.dtype)]); part=np.r_[part,['HipCord.R']*len(add)]; hid=np.r_[hid,np.zeros(len(add),bool)]
g['f']=f[~hid]; np.savez_compressed(P/'work/rig.npz',**g); print('hidden triangles removed',int(hid.sum()),'of',len(f),'left',int((~hid).sum()),{n:int(hid[part==n].sum()) for n in np.unique(part) if hid[part==n].any()})
