"""Measure cowl and peak edges separately from shoulder and sleeve edges of the connected cape."""
from common import *
from hands import components
out={}
for label,path in [('before',OLD),('candidate',OUT)]:
    g=Glb(path);m=Model(g);details={}
    for mi in range(4):
        pr=g.json['meshes'][mi]['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        layer=components(pos,tri)
        garment=[k for k in np.unique(layer) if pos[layer==k,1].max()>1.72 and pos[layer==k,1].min()<1.25]
        e=np.unique(np.sort(tri[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
        e=e[np.isin(layer[e[:,0]],garment)&(pos[e,1].min(1)>1.59)&(abs(pos[e,0]).max(1)<.23)]
        v,ind=np.unique(e,return_inverse=True);e=ind.reshape(-1,2)
        h=np.c_[pos[v],np.ones(len(v))];ids=g.accessor(a['JOINTS_0']).astype(int)[v];wt=g.accessor(a['WEIGHTS_0'])[v]
        wt=wt/wt.sum(1,keepdims=True)
        lengths=np.linalg.norm(pos[v][e[:,1]]-pos[v][e[:,0]],axis=1);keep=lengths>.0005;e=e[keep];lengths=lengths[keep]
        report={}
        for clip in m.clips:
            ratios=[]
            for t in np.linspace(0,m.clip_times(clip)[-1],1 if clip=='Dead' else round(48*m.clip_times(clip)[-1])+1):
                w=m.world(m.sample(clip,t));pal=w[m.joints]@m.inverse_binds
                x=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),h)[:,:3]
                ratio=np.linalg.norm(x[e[:,1]]-x[e[:,0]],axis=1)/lengths
                ratios.append((ratio.max(),np.percentile(ratio,99)))
            report[clip]=dict(maximum=round(max(q[0] for q in ratios),4),p99_maximum=round(max(q[1] for q in ratios),4))
        details[mi]=dict(edges=len(e),clips=report)
    out[label]=details
save('hood-peak.json',out)
