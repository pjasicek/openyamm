"""Upper bound on each rigid carpal or phalanx's distance to any adjacent bone surface on its own arm."""
from common import *
from hands import components
from scipy.spatial import cKDTree
g=Glb(OUT);m=Model(g);jn=[g.json['nodes'][i]['name'] for i in m.joints]
ts=[(c,t) for c in m.clips for t in np.linspace(0,m.clip_times(c)[-1],1 if c=='Dead' else round(24*m.clip_times(c)[-1])+1)]
pal=np.stack([m.world(m.sample(c,t))[m.joints]@m.inverse_binds for c,t in ts])
results={}
for mi in range(4):
    p=g.json['meshes'][mi]['primitives'][0];a=p['attributes']
    v=g.accessor(a['POSITION']);tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']);lab=components(v,tri)
    parts=[]
    for label in np.unique(lab):
        sel=lab==label;choices=np.bincount(ids[sel].ravel(),weights=wt[sel].ravel(),minlength=len(jn));j=choices.argmax()
        n=jn[j]
        if not any(k in n for k in ('Hand','Finger','Forearm','UpperArm')):continue
        f=v[tri[lab[tri[:,0]]==label]]
        ss=np.unique(np.vstack([f.reshape(-1,3),((f+np.roll(f,1,1))/2).reshape(-1,3),f.mean(1)]).round(6),axis=0)
        parts.append((label,n,j,ss))
    rows=[]
    for lab1,n1,j1,x in parts:
        if not ('Hand' in n1 or 'Finger' in n1):continue
        distances=[];d0=[]
        for lab2,n2,j2,y in parts:
            if lab2==lab1 or n2[2]!=n1[2] or np.linalg.norm(x.mean(0)-y.mean(0))>.21:continue
            dd,cc=cKDTree(y).query(x,k=2)
            sel=np.argsort(dd.ravel())[:12];ix,iy=np.unravel_index(sel,dd.shape)
            def transform(q,idx):return (pal[:,idx]@np.c_[q,np.ones(len(q))].T).transpose(0,2,1)[:,:,:3]
            distances.append(np.linalg.norm(transform(x[ix],j1)-transform(y[cc[ix,iy]],j2),axis=2).min(1))
            d0.append(dd.min())
        assert distances
        best=np.stack(distances).min(0);k=best.argmax()
        rows.append(dict(piece=int(lab1),bone=n1,rest_mm=round(min(d0)*1000,2),maximum_mm=round(best.max()*1000,2),
                increase_mm=round((best.max()-min(d0))*1000,2),clip=ts[k][0],time_s=round(ts[k][1],3)))
    results[mi]=rows
save('fragment-neighbors.json',results)
