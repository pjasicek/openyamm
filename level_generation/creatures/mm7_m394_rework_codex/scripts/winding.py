"""Count signed volumes even on two-sided source primitives, which the ordinary install check skips."""
import sys
import numpy as np
from common import OUT,P,REPO,Glb,save
sys.path.insert(0,str(REPO/'level_generation/decorations/mm8_3d/animated/scripts'))
from check_winding import components
g=Glb(OUT)
report={}
for m in g.json['meshes']:
    pr=m['primitives'][0]
    v=g.accessor(pr['attributes']['POSITION']).astype(float)
    normals=g.accessor(pr['attributes']['NORMAL'])
    tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    keys=[tuple(k) for k in v.round(5)]
    groups=components(tri,keys)
    rows=[]
    for group in groups:
        t=tri[group]
        a,b,c=v[t].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        area=np.linalg.norm(cross,axis=1)
        mean=normals[t].mean(axis=1)
        edges={}
        for i,j,k in t:
            for x,y in [(i,j),(j,k),(k,i)]:
                e=tuple(sorted((keys[x],keys[y])))
                edges[e]=edges.get(e,0)+1
        rows.append(dict(triangles=len(t),closed=all(n==2 for n in edges.values()),
            normal_agreement_area=float(area[(cross*mean).sum(axis=1)>=0].sum()/max(area.sum(),1e-14)),
            signed_volume=float((a*np.cross(b,c)).sum()/6)))
    report[m['name']]=rows
save(P/'review/after/winding-all-materials.json',report)
for mesh,rows in report.items():
    inv=[r for r in rows if r['closed'] and r['signed_volume'] < -1e-12]
    body=max(rows,key=lambda s:s['triangles'])
    print(mesh,len(rows),sum(r['closed'] for r in rows),'closed,',len(inv),'inverted, body normals',
          round(body['normal_agreement_area'],3),flush=True)
    assert not inv and body['normal_agreement_area']>.98
