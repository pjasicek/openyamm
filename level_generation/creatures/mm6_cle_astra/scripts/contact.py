"""BVH narrow phase over the complete fixed triangulation, lining and staff included."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
d=np.load(work/'surface.npz')
tri=np.vstack((np.load(work/'bind_tri.npy'),len(d['v'])+np.load(work/'staff.npz')['tri']))
tags=np.r_[d['tags'],np.full(len(tri)-len(d['tri']),'Staff')]
faces=tri.tolist()
sets=list(map(set,faces))
report={}
s5='s5' in args
if s5:args.remove('s5')
folder=work/'s5' if s5 else work
if s5:
    base=np.load(folder/'motion.npz')
    joint=base['names'][base['weights'].argmax(axis=1)]
    samples={}
    for side in ['Left','Right']:
        parts=['Shoulder','Arm','Elbow','ForeArm','Twist','Hand','Thumb','Index','Middle','Ring','Pinky']
        arm=np.array([any(k.startswith(side+m) for m in parts) for k in joint])
        body=tri[:len(d['tri'])]
        samples[side]=(np.flatnonzero(joint==side+'ForeArm'),body[~arm[body].any(1)].tolist())
    clearance={}
for f in args[1:]:
    if f=='evaluated':continue
    v=np.load(folder/(f+'_combined.npy'),mmap_mode='r')
    if f!='Look' and 'evaluated' in args:
        v=v.copy()
        v[:,:len(d['v'])]=np.load(folder/(f+'_actual.npy'))
    records={}
    if s5 and f!='Look':clearance[f]={'Left':[],'Right':[]}
    for j in np.unique(np.r_[np.arange(0,len(v),int(args[0])),len(v)-1]):
        p=v[j]
        b=BVHTree.FromPolygons((p*.001).tolist(),faces,all_triangles=True)
        if s5 and f!='Look':
            # A normal on the inside of a cloak hem can face away from a nearby, clear sleeve.
            points=p[:len(joint)].tolist()
            for side,(fore,body) in samples.items():
                tree=BVHTree.FromPolygons(points,body,all_triangles=True)
                gap=min(tree.find_nearest(points[k])[3] for k in fore)
                assert gap>0,(f,j,side)
                clearance[f][side].append(round(gap,4))
        for i,k in b.overlap(b):
            if k<=i or not sets[k].isdisjoint(sets[i]):continue
            key='/'.join(sorted((tags[i],tags[k])))
            q=records.setdefault(key,dict(frames={},sample=[]))
            q['frames'][int(j)]=q['frames'].get(int(j),0)+1
            if len(q['sample'])<2 or j!=q['sample'][-1][0]:
                q['sample'].append([int(j),*faces[i],*faces[k],p[tri[i]].mean(0).round().astype(int).tolist()])
    print(f,len(v),flush=True)
    for k,q in sorted(records.items()):
        g=q['frames']
        print(' ',k,len(g),min(g),max(g),max(g.values()),q['sample'][len(q['sample'])//2],flush=True)
    report[f]=records
(folder/('contacts_'+args[1]+'.json')).write_text(json.dumps(report))
if 'evaluated' in args:
    assert not any(report.values())
    if s5:
        counts={k:len(np.load(folder/(k+'_combined.npy'),mmap_mode='r')) for k in report}
        assert int(args[0])==1 and counts.pop('Look')==144 and sum(counts.values())==727
        (P/'review/s5/forearm_mm.json').write_text(json.dumps(clearance,indent=2))
        (P/'review/s5/bind.json').write_text(json.dumps(dict(contacts=counts,look=144),indent=2))
