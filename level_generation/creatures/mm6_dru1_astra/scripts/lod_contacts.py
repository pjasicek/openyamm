"""Check paired cloth against the actual indexed limb and boot triangles at every baked half frame."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
p=Path(__file__).resolve().parents[1]
w=p/'work'
repair='s4c' in sys.argv
folder=w/('s4c' if repair else 's4b')
out=p/'review'/('s4c' if repair else 'lods')
out.mkdir(exist_ok=True)
mesh=np.load(w/'s4b/surface.npz')
t,g,v=mesh['tri'],mesh['tag'],mesh['v']
parts=np.isin(g,['Arm','Armlet','Bracer','Hand','Nail','Leg','Boot','Cuff','Heel','Sole','Stud'])|((g=='Gold')&(abs(v[t,0]).min(1)>.135))
s=json.loads((w/'sections.json').read_text())
results={}
data=np.load(w/'motion.npz')
for level in ([0] if 'near' in sys.argv else range(4)):
    if level:
        plan=np.load(w/f'plan{level}.npz')
        core=plan['core']
        limbs=core[np.isin(core,t[parts]).any(1)]
        coat,panel=plan['cloak'],plan['panel']
        hair=plan['head'][np.isin(plan['head'],t[g=='Hair']).all(1)]
    else:
        limbs=t[parts]
        hair=t[g=="Hair"]
        coat=t[np.isin(t,np.r_[np.ravel(s['Cloak']),np.ravel(s['rails'])]).all(1)]
        panel=t[np.isin(t,s['Panel']).all(1)]
    used=np.unique(np.vstack((coat,panel,limbs,hair)))
    faces=[np.searchsorted(used,f).tolist() for f in (coat,panel,limbs,hair)]
    records={}
    cloth=np.array(s['Cloak'])
    row=np.full(len(v),-1)
    row[cloth]=np.arange(10)[:,None]
    rows=row[coat].max(1)
    folds={}
    for key in [n[:-1] for n in data if n.endswith('X')]:
        a=np.load(w/'s4b'/(key+'_skin.npy'),mmap_mode='r')
        if repair:
            offsets=np.load(folder/'offset.npy')[used]
            rot=(data['weights'][used]@data[key+'R'].reshape(len(a),-1,9)).reshape(len(a),len(used),3,3)
            change=np.einsum('kvij,vj->kvi',rot,offsets)
        count=Counter()
        for f,verts in enumerate(a):
            coords=(verts[used]+change[f] if repair else verts[used]).tolist()
            trees=[BVHTree.FromPolygons(coords,tris,all_triangles=True) for tris in faces]
            for i,label in enumerate(['cloak','panel']):
                for u,b in trees[i].overlap(trees[2]):
                    count[label]+=1
                    if count[label]==1:print(level,key,label,f,used[faces[i][u]],used[faces[2][b]],flush=True)
            for u,b in trees[0].overlap(trees[3]):
                count['hair']+=1
                count['r'+str(rows[u])]+=1
                if count['hair']==1:print(level,key,'hair',f,coat[u],hair[b],flush=True)
            for u,b in trees[0].overlap(trees[0]):
                if min(rows[u],rows[b])<6 or b<=u or any(j in coat[b] for j in coat[u]):continue
                folds.setdefault(key,Counter())[str(max(rows[u],rows[b]))]+=1
        records[key]=dict(samples=len(a),**count)
    (folder/f'layer_touches{level}.json').write_text(json.dumps(folds,indent=2))
    results[level]=records
    print(level,[(k,r) for k,r in records.items() if len(r)>1],flush=True)
(out/'contacts.json').write_text(json.dumps(results,indent=2))
assert not any(len(r)>1 for rows in results.values() for r in rows.values())
