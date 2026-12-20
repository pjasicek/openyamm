"""Half-frame disjoint-face tests over the candidate, including the game look overlay."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1]
work=P/'work'
stage=work/'s6'
d=np.load(stage/'reduced.npz')
surface=np.load(work/'surface.npz')
T=d['faces']
tags=surface['tags'][d['ids']]
sections=json.loads((work/'sections.json').read_text())
blade=(T.min(1)>=sections['sword'])&(T.max(1)<sections['arms'])
def tree(points,triangles):return BVHTree.FromPolygons(points,triangles,all_triangles=True)
zones={k:np.unique(T[np.isin(tags,s.split())]) for k,s in {
    'hand':'Hand Nail','skirt':'Skirt Lining Facing','leg':'Trousers Turn Boot Sole Shoe',
    'sleeve':'Sleeve Roll Stripe Cuff'}.items()}
blocked=set()
bad_roles=[]
assert (stage/"Fidget_reimport.npy").stat().st_mtime>=(stage/"reduced.npz").stat().st_mtime
angles=json.loads((work/'angles.json').read_text())
for role in ['Fidget','Standing','Walking','Jog','Hit','Death','Dead','Look']:
    look=role=='Look'
    frames=np.load(work/'Look_skin.npy' if look else stage/(role+'_reimport.npy'),mmap_mode='r')
    faces=T[surface['v'][T,2].max(1)>1180] if look else T
    roles=tags[surface['v'][T,2].max(1)>1180] if look else tags
    sets=[set(t) for t in faces]
    triangles=faces.tolist()
    hits={}
    rows=[]
    for i,frame in enumerate(frames):
        pts=frame.tolist()
        surface_tree=tree(pts,triangles)
        pairs=[(a,b) for a,b in surface_tree.overlap(surface_tree) if a<b and sets[a].isdisjoint(sets[b])]
        row=dict(frame=angles[i] if look else i/2,pairs=len(pairs))
        if pairs:
            for a,b in pairs:
                if not look:
                    lost=set(surface['tri'][d['ids'][[a,b]]].ravel())-set(faces[[a,b]].ravel())
                    blocked.update(map(int,lost))
                hits[tuple(sorted((str(roles[a]),str(roles[b]))))]=faces[[a,b]].tolist()
            row['example']=[(str(roles[k]),faces[k].tolist()) for k in pairs[0]]
        if not look:
            sword=tree(pts,T[blade].tolist())
            for key,zone in zones.items():
                row[key]=min(sword.find_nearest(pts[k])[3] for k in zone)
            row['gap']=row['hand']
        rows.append(row)
    bad=[r for r in rows if r['pairs']]
    print(role,len(frames),len(bad),hits,flush=True)
    (stage/f'{role}_contacts.json').write_text(json.dumps(rows))
    if bad:bad_roles.append(role)
if bad_roles:print("avoid",sorted(blocked))
assert not bad_roles,bad_roles
