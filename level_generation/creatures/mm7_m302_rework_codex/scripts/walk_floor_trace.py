"""Measure the skinned boot floor and velocity of the planted sole all around the actual export."""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
def trace(file):
    model=Model(Glb(file));pr=model.primitives[0];names=[n['name'] for n in model.glb.json['nodes']]
    foot={}
    for side,phase in [('L',.732),('R',.244)]:
        bones=[names.index(f'B_{side}_{part}') for part in ('Foot','Toe0')]
        mask=(np.isin(np.asarray(model.joints)[pr['joints']],bones)*pr['weights']).sum(1)>.3
        foot[side]=(phase,mask,mask&(pr['positions'][:,1]<pr['positions'][mask,1].min()+.005))
    t=np.arange(96)/96
    heights={s:[] for s in foot};centers={s:[] for s in foot}
    for sec in t:
        xyz=model.skinned_positions(model.world(model.sample('Walking',sec)))[0][0]
        for s,(_,mask,sole) in foot.items():
            heights[s].append(xyz[mask,1].min())
            centers[s].append(xyz[sole].mean(0))
    floor=np.min([heights[s] for s in foot],axis=0)*1000
    data={'sample_hz':96,'ground_mm':[round(float(floor.min()),3),round(float(floor.max()),3)]}
    for s,(event,mask,sole) in foot.items():
        h=np.array(heights[s])*1000
        z=np.array(centers[s])[:,2];vz=(np.roll(z,-1)-z)*96
        supporting=((t-event)%1 < .5-1/96)
        data[s]=dict(lift_mm=round(float(h.max()),3),peak_phase=round(float(t[h.argmax()]),4),
            planted_floor_extrema_mm=[round(float(h[supporting].min()),3),round(float(h[supporting].max()),3)],
            planted_speed_mps=[round(float(-vz[supporting].max()),4),round(float(-vz[supporting].min()),4)],
            largest_48hz_vertical_step_mm=round(float(np.max(abs(np.roll(h[::2],-1)-h[::2]))),3))
    return data
print(json.dumps({tag:trace(P/path/'mm7_m302.glb') for tag,path in [('previous','work/walk_review2_before/export'),('revised','export')]},indent=2))
