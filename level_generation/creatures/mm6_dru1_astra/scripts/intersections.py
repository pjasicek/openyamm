"""Evaluate the exported skin at 60 Hz. Keep actual triangle pair witnesses for refitting."""
import json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
p=Path(__file__).resolve().parents[1]
w=p/'work'
out=p/'review/s3b'
out.mkdir(exist_ok=True)
mesh=np.load(w/'surface.npz')
t,g,v=mesh['tri'],mesh['tag'],mesh['v']
s=json.loads((w/'sections.json').read_text())
coat=np.array(s['Cloak'])
panel=np.array(s['Panel'])
cape=np.isin(t,np.r_[coat.ravel(),np.ravel(s['rails'])]).all(1)
tab=np.isin(t,panel).all(1)
limb=np.isin(g,['Arm','Armlet','Bracer','Hand','Nail','Leg','Boot','Cuff','Heel','Sole','Stud'])|((g=='Gold')&(abs(v[t,0]).min(1)>.135))
skin=np.isin(g,['Arm','Skin','Bodice','Neck','Leather edge'])
masks=[cape,tab,limb,skin,g=='Hair',np.isin(g,['Bodice','Belt','Skin','Leather edge','Scroll'])]
faces=[t[mask].tolist() for mask in masks]
labels=[np.where(mask)[0] for mask in masks]
results={}
data=np.load(w/'motion.npz')
for key in [n[:-1] for n in data if n.endswith('X')]:
    a=np.load(w/(key+'_skin.npy'),mmap_mode='r')
    records=[]
    for f,verts in enumerate(a):
        if key=='Dead' and f>0:
            records.append(records[0])
            continue
        coords=verts.tolist()
        trees=[BVHTree.FromPolygons(coords,tris,all_triangles=True) for tris in faces]
        collisions={}
        for i,j,name in [(0,2,'cloak'),(1,2,'panel'),(4,2,'hair'),(0,5,'back'),(4,5,'hair torso')]:
            hits=trees[i].overlap(trees[j])
            groups={}
            for u,b in hits:
                k,l=labels[i][u],labels[j][b]
                tag=name+' '+g[l]
                groups.setdefault(tag,[]).append([int(k),int(l)])
            collisions.update(groups)
        seat=[trees[3].find_nearest(coords[k])[3]*1000 for k in coat[1,1:5][:,[0,-1]].flat]
        rail=np.array(s['rails'])[:,1,:5]
        front=[1000*trees[3].find_nearest(coords[k])[3] for k in rail.flat]
        distance=[]
        if key in ['Walking','Jog']:
            distance=[trees[2].find_nearest(coords[k])[3]*1000 for k in panel[1,3:].flat]
        records.append(dict(hits=collisions,seat=seat,front=front,thigh=distance))
    results[key]=records
    print(key,'front',np.round(np.array([r['front'] for r in records]).reshape(-1,5).min(0),1),np.round(np.array([r['front'] for r in records]).reshape(-1,5).max(0),1),'max shoulder',round(max(max(r['seat']) for r in records),1),'frames',dict(Counter(t for r in records for t in r['hits'])),flush=True)
(out/'contacts.json').write_text(json.dumps(results))
