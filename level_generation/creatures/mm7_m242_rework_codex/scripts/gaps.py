"""Measure the nearest mating bone surfaces along the two arm and ten finger chains, including the coarse proxies."""
from common import *
from scipy.spatial import cKDTree
g=Glb(OUT);m=Model(g);jn=[g.json['nodes'][i]['name'] for i in m.joints]
result={}
for mesh in g.json['meshes']:
    p=mesh['primitives'][0];a=p['attributes']
    v=g.accessor(a['POSITION']);ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0'])
    tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    dom=ids[np.arange(len(v)),wt.argmax(1)]
    parts={}
    for joint,n in enumerate(jn):
        if not any(k in n for k in ('UpperArm','Forearm','Hand','Finger')):continue
        f=tri[(dom[tri]==joint).all(1)&(wt[tri].max(2)>.98).all(1)]
        if len(f)==0:continue
        xyz=v[f]
        pts=np.vstack([xyz.reshape(-1,3),((xyz+np.roll(xyz,1,axis=1))/2).reshape(-1,3),xyz.mean(1)])
        parts[n]=np.unique(pts.round(6),axis=0)
    pairs=[]
    for n,pts in parts.items():
        par=m.parent[m.joints[jn.index(n)]]
        parent=g.json['nodes'][par]['name']
        if parent not in parts:continue
        # The closest bind patches are enough for a conservative upper bound on the gap.
        dist,ij=cKDTree(parts[parent]).query(pts,k=min(4,len(parts[parent])))
        ii=np.argsort(np.asarray(dist).ravel())[:32]
        r,c=np.unravel_index(ii,dist.shape)
        pairs.append((n,parent,parts[n][r],parts[parent][ij[r,c]],float(dist.min())))
    evidence={}
    for role in m.clips:
        ts=np.linspace(0,m.clip_times(role)[-1],1 if role=='Dead' else round(m.clip_times(role)[-1]*24)+1)
        w=np.stack([m.world(m.sample(role,float(t)))[m.joints]@m.inverse_binds for t in ts])
        gaps={}
        for n,parent,x,y,bind in pairs:
            def posed(points,idx):
                pp=np.c_[points,np.ones(len(points))]
                return (w[:,jn.index(idx)]@pp.T).transpose(0,2,1)[:,:,:3]
            d=np.linalg.norm(posed(x,n)-posed(y,parent),axis=2).min(1)
            gaps[n]=dict(bind_mm=round(bind*1000,2),maximum_mm=round(d.max()*1000,2),
                         increase_mm=round((d.max()-bind)*1000,2),time=round(ts[d.argmax()],4))
        evidence[role]=gaps
    result[mesh['name']]=evidence
save('joint-gaps.json',result)
