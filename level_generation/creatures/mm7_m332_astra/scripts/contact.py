"""Half-frame BVH checks on the actual Blender deformation. Pairs sharing a vertex are adjacent."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
d=np.load(work/'surface.npz')
V,T,tags=d['v'],d['tri'],d['tags']
sets=[set(t) for t in T]
body=T.tolist()
def vertices(*names):return np.unique(T[np.isin(tags,names)])
arms=json.loads((work/'sections.json').read_text())['arms']
hilt=vertices('Grip').min()-24
prop=(T.min(1)>=hilt)&(T.max(1)<hilt+120)
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
target=args[0]
step=int(args[1])
roles=args[2:] or ['Standing','Walking','Jog','Hit','Death','Dead','Fidget']
for role in roles:
    if role=='Look':
        # The underlying poses were checked in full. Only moving versus fixed, flexible versus
        # rigid and flexible versus flexible pairs can change under the additive turn.
        weights=np.load(work/'motion.npz')['weights']
        group=weights[:,5:7].sum(1)>0
        rigid=weights[:,6]==1
        face_group=np.where(rigid[T].all(1),2,np.where(group[T].any(1),1,0))
        batches=[T[face_group==j] for j in range(3)]
    report=[]
    counts=Counter()
    frames=np.load(work/(role+'_'+target+'.npy'),mmap_mode='r')
    assert frames.shape[1:]==V.shape, 'Rebuild motion and deformation for this topology'
    for f,q in enumerate(frames[::step]):
        if role=='Look':
            # Cull using the union of each group's bounds over all sampled turns for this clip.
            if f==0:
                lo,hi=frames.min(0),frames.max(0)
                keep=np.zeros(len(T),bool)
                for g,faces in enumerate(batches):
                    partner=np.unique(T[face_group!=g]) if g!=1 else np.unique(T)
                    keep[face_group==g]=((hi[faces].max(1)>=lo[partner].min(0))&
                                         (lo[faces].min(1)<=hi[partner].max(0))).all(1)
                use=np.flatnonzero(keep)
                verts,inverse=np.unique(T[use].ravel(),return_inverse=True)
                chunks=[np.flatnonzero(face_group[use]==j) for j in range(3)]
                heads=[inverse.reshape(-1,3)[ids].tolist() for ids in chunks]
                lut=[use[ids].tolist() for ids in chunks]
            points=q[verts].tolist()
            trees=[tree(points,m) for m in heads]
            pairs=[]
            for g,h in [(0,1),(0,2),(1,1),(1,2)]:
                ga,gb=lut[g],lut[h]
                pairs.extend((ga[i],gb[j]) for i,j in trees[g].overlap(trees[h])
                             if (g!=h or i<j) and sets[ga[i]].isdisjoint(sets[gb[j]]))
        else:
            points=q.tolist()
            actor=tree(points,body)
            pairs=[(i,j) for i,j in actor.overlap(actor) if i<j and sets[i].isdisjoint(sets[j])]
        hits={}
        for i,j in pairs:
            k=' '.join(sorted([tags[i],tags[j]]))
            hits[k]=[int(T[i,0]),int(T[j,0])]
        counts.update(hits.keys())
        row=dict(frame=f*step/2,pairs=len(pairs),regions=hits)
        if role=='Look':
            if pairs:row['example']=T[list(pairs[0])].tolist()
            report.append(row)
            continue
        tip=vertices('End')
        for label,names in [('shoulder',['Trim','Arm','Band']),('back',['Vest','Neck','Chest'])]:
            target_mesh=tree(points,T[np.isin(tags,names)].tolist())
            row[label]=min(target_mesh.find_nearest(points[k])[3] for k in tip)
        row['tip']=float(q[tip,2].min())
        row['tail']=float(q[vertices('Tail','End'),2].min())
        sword=tree(points,T[prop].tolist())
        for s,(start,stop,rows) in zip('LR',arms):
            limb=tree(points,T[(T.min(1)>=start)&(T.max(1)<stop)].tolist())
            for key,inds in [('hilt',range(hilt,hilt+56)),('case',range(hilt+56,hilt+120))]:
                row[s+key]=min(limb.find_nearest(points[k])[3] for k in inds)
            row[s+'wrist']=min(sword.find_nearest(points[k])[3] for k in rows[-1])
        if pairs:row['example']=T[list(pairs[0])].tolist()
        report.append(row)
    print(role,len(report),dict(counts),flush=True)
    dest=P/'review/s4' if target=='reimport' else work
    (dest/(role+'_contacts.json')).write_text(json.dumps(report))
    if target=='reimport':assert not counts,counts

    if role=='Look':
        angles=json.loads((work/'angles.json').read_text())
        lines=['clip frame yaw_deg pitch_deg crossing_pairs regions']
        for (role,frame,yaw,pitch),row in zip(angles,report,strict=True):
            labels=', '.join(sorted(row['regions']))
            lines.append(f"{role} {frame:4.1f} {yaw:3d} {pitch:3d} {row['pairs']:5d}  {labels}".rstrip())
        (P/'review/look_contacts.txt').write_text('\n'.join(lines)+'\n')
        assert not counts, counts
