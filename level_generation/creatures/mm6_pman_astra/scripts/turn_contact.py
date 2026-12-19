"""Blender BVH narrow phase on exported poses, welding UV splits and omitting only topological neighbours."""
import json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

P=Path(__file__).resolve().parents[1]
work=P/'work'
poses=json.loads((work/'look5_samples.json').read_text())
out={}
for level in range(8):
    d=np.load(work/f'posed5_{level}.npz')
    q,t,ids,h,n,bind=[d[k] for k in ['q','tri','ids','head','neck','bind']]
    rigid=h[t].all(1)
    mobile=(n&~h)&~np.isin(ids,json.loads((work/'sections.json').read_text())['neck'][4])
    transition=mobile[t].any(1)
    labels=np.where(rigid,'head',np.where(transition,'neck','body'))
    cells=t.tolist()
    neighbours=list(map(set,cells))
    hits={}
    rest=set()
    for k,points in enumerate([bind,*q],-1):
        tree=BVHTree.FromPolygons(points.tolist(),cells,all_triangles=True)
        for i,j in tree.overlap(tree):
            if i>=j or not neighbours[i].isdisjoint(neighbours[j]):continue
            category='/'.join(sorted((labels[i],labels[j])))
            if k<0:
                rest.add((i,j))
                continue
            if (i,j) in rest:continue
            group='turns' if k<16 else ('engine' if k<1032 else 'clips')
            hit=hits.setdefault(group,{}).setdefault(category,dict(poses=[],first=[poses[k],ids[t[i]].tolist(),ids[t[j]].tolist()]))
            if not hit['poses'] or hit['poses'][-1]!=k:hit['poses'].append(k)
    out[level]=dict(rest_pairs=len(rest),new_pairs_by_pose=hits)
    if level==0:
        # Measure the collar against the rigid surface only. No neck weight can affect these pairs.
        witnesses=[]
        for row in hits.values():
            for k in row.get('body/head',{}).get('poses',[]):
                pts=q[k].tolist()
                head=BVHTree.FromPolygons(pts,t[rigid].tolist(),all_triangles=True)
                coat=t[labels=='body']
                pairs=head.overlap(BVHTree.FromPolygons(pts,coat.tolist(),all_triangles=True))
                depth=0.
                for i in np.unique(coat[[j for _,j in pairs]]):
                    p=Vector(pts[i])
                    b,normal,f,distance=head.find_nearest(p)
                    if (p-b).dot(normal)<0 and distance>depth:
                        depth=distance
                        record=dict(pose=poses[k],inside_mm=depth,point=int(ids[i]),head_triangle=ids[t[rigid][f]].tolist())
                if depth:witnesses.append(record)
        (P/'review/look/collar.json').write_text(json.dumps(witnesses,indent=2)+'\n')
    print(level,len(rest),{s:{k:len(v['poses']) for k,v in row.items()} for s,row in hits.items()},flush=True)
(P/'review/look/contact.json').write_text(json.dumps(out,indent=2)+'\n')
