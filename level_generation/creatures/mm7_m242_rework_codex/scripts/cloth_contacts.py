"""Measure non-adjacent intersections in the free ends of the MM7 robe with Blender BVH."""
from pathlib import Path
import json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb,Model

def pieces(v,tri):
    _,keys=np.unique(v.round(5),axis=0,return_inverse=True)
    par=list(range(keys.max()+1))
    def root(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for a,b,c in keys[tri]:
        par[root(a)]=root(c);par[root(b)]=root(c)
    return np.array([root(i) for i in keys])

def examine(path):
    g=Glb(path);m=Model(g);data={}
    for mi in range(4):
        pr=g.json['meshes'][mi]['primitives'][0];a=pr['attributes']
        rest=g.accessor(a['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        labels=pieces(rest,tri);parts=labels[tri[:,0]]
        # Only the free tatters below the waist. The collar, cape/shoulder junction and exposed bones are checked separately.
        pick=rest[tri,1].max(1)<1.02;tri=tri[pick];parts=parts[pick]
        ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']);wt/=wt.sum(1,keepdims=True)
        vv=np.c_[rest,np.ones(len(rest))]
        def hits(v):
            bvh=BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
            ij=np.asarray(bvh.overlap(bvh),dtype=int).reshape(-1,2)
            ij=ij[(ij[:,0]<ij[:,1])&(parts[ij[:,0]]!=parts[ij[:,1]])]
            return set(map(tuple,ij.tolist()))
        baseline=hits(rest);row={}
        for clip in m.clips:
            live=[]
            for t in np.linspace(0,m.clip_times(clip)[-1],1 if clip=='Dead' else round(16*m.clip_times(clip)[-1])+1):
                pal=m.world(m.sample(clip,t))[m.joints]@m.inverse_binds
                xyz=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),vv)[:,:3]
                curr=hits(xyz);live.append([len(curr),len(curr-baseline),float(t)])
            row[clip]=dict(mean_new_pairs=round(float(np.mean([x[1] for x in live])),2),worst=max(live,key=lambda x:x[1]))
        data[str(mi)]=dict(bind_pairs=len(baseline),clips=row)
    return data
def arms(path):
    g=Glb(path);m=Model(g);jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);reports={}
    for mi in range(4):
        pr=g.json['meshes'][mi]['primitives'][0];a=pr['attributes']
        rest=g.accessor(a['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']);wt/=wt.sum(1,keepdims=True)
        vv=np.c_[rest,np.ones(len(rest))]
        dominant=jn[ids[np.arange(len(ids)),wt.argmax(1)]]
        labels=pieces(rest,tri);classes=[]
        for idx in np.unique(labels):
            who=dominant[labels==idx]; vals,counts=np.unique(who,return_counts=True)
            classes.append((idx,vals[counts.argmax()]))
        groups=dict(classes);surface=np.array([groups[idx] for idx in labels[tri[:,0]]])
        evidence={}
        for s in 'LR':
            hand=np.array([x.startswith(f'B_{s}_Hand') or x.startswith(f'B_{s}_Finger') for x in surface])
            fore=surface==f'B_{s}_Forearm'
            # The elbow socket and the forearm's armbone connection deliberately interlock.
            body=np.array([not x.startswith(f'B_{s}_') for x in surface])
            def hits(v,part):
                target=BVHTree.FromPolygons(v.tolist(),tri[body].tolist(),all_triangles=True)
                probe=BVHTree.FromPolygons(v.tolist(),tri[part].tolist(),all_triangles=True)
                return set(target.overlap(probe))
            rest_hits=[hits(rest,q) for q in (hand,fore)]
            for role in m.clips:
                new=[[],[]]
                for t in np.linspace(0,m.clip_times(role)[-1],1 if role=='Dead' else round(48*m.clip_times(role)[-1])+1):
                    pal=m.world(m.sample(role,t))[m.joints]@m.inverse_binds
                    xyz=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),vv)[:,:3]
                    for i,q in enumerate((hand,fore)):
                        cur=hits(xyz,q)
                        new[i].append((len(cur),len(cur-rest_hits[i]),round(float(t),4)))
                evidence[f'{s}_{role}']={k:max(rows,key=lambda a:a[1]) for k,rows in zip(['hand','forearm'],new)}
        reports[str(mi)]=evidence
    return reports

if __name__=='__main__':
    for name,path in [('before',p/'work/before_rework/mm7_m242.glb'),('candidate',p/'export/mm7_m242.glb')]:
        target=p/f'review/metrics/cloth-{name}.json'
        if name=='before' and target.exists():continue
        target.write_text(json.dumps(examine(path),indent=2)+'\n')
        if name=='candidate':
            (p/'review/metrics/arm-crossings.json').write_text(json.dumps(arms(path),indent=2)+'\n')
