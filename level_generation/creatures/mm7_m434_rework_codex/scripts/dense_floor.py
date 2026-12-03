"""Check interpolated floor clearance and both ends of each jaw triangle set on the fitted body."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(P/'export/mm7_m434.glb'))
p=m.primitives[0]
nodes=m.glb.json['nodes']
names=[nodes[i]['name'] for i in m.joints]
major=p['joints'][np.arange(len(p['joints'])),p['weights'].argmax(1)]
def tip(j):
    mask=major==names.index(j)
    return np.flatnonzero(mask)[p['positions'][mask,2].argmax()]
upper,lower=tip('Head'),tip('Jaw')
stats={}
for clip in m.clips:
    duration=m.clip_times(clip)[-1]
    times=np.unique(np.r_[np.linspace(0,duration,int(np.ceil(192*duration))+1),[5/6] if clip=='Attack' else []])
    bottom=[]
    gape=[]
    for t in times:
        pts=m.skinned_positions(m.world(m.sample(clip,t)))[0][0]
        bottom.append(pts[:,1].min())
        gape.append(np.linalg.norm(pts[upper]-pts[lower]))
    item={'sample_count':len(times),'lowest':float(min(bottom)),'lowest_time':float(times[np.argmin(bottom)])}
    if clip=='Attack':
        item.update(tip_distance_at_start=float(gape[0]),tip_distance_at_impact=float(gape[list(times).index(5/6)]),
                    widest_tip_distance=float(max(gape)),widest_time=float(times[np.argmax(gape)]))
    stats[clip]=item
(P/'review/dense_floor.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats))
assert min(v['lowest'] for v in stats.values())*426>-2.5

