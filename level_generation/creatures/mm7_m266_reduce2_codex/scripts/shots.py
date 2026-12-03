"""Capture matching camera/clip/time on the six review GLBs through the standard viewer."""
import json
import sys
from pathlib import Path
import numpy as np

p = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared'))
from texpass_viewer_shots import shots
spec = []
def camera(name,clip,time,view,target,direction,distance):
    target = np.asarray(target)
    position = target + np.asarray(direction)*distance/np.linalg.norm(direction)
    def coords(v):
        return ','.join(f'{x:.4f}' for x in v)
    spec.append(f'{name}:{clip}:{time}:{view}:body:{coords(position)}:{coords(target)}')

for clip,t in [('Standing',0),('Walking',.31),('Attack',.62)]:
    for view,axis in [('front',[0,.12,1]),('quarter',[-.78,.44,1]),('back',[0,.42,-1])]:
        camera(clip.lower()+'_'+view,clip,t,view,[0,.95,0],axis,6.1)
# Standing head bounds and side directions follow the Hydra project's head-by-head review.
centers = [[-.90,1.53,.55],[-.43,1.58,.81],[-.035,1.85,.61],[.325,1.55,1.015],[.825,1.45,1.049]]
for k,(target,side) in enumerate(zip(centers,[-.65,-.33,0,.47,.85]),1):
    camera('head'+str(k),'Standing',0,'quarter',target,[side,.26,1],1.7)
camera('neck_roots','Standing',0,'back',[0,1.03,.47],[.16,.85,-1],2.65)
camera('foot','Walking',.31,'quarter',[-.485,.19,1.10],[-1,.38,.7],1.42)
camera('tail','Standing',0,'back',[-.59,.41,-.68],[-.38,1.35,-1],3.75)
camera('flank','Walking',.31,'quarter',[-.39,.65,.0],[-1,.22,-.18],2.45)
camera('head5_profile','Standing',0,'left',[.825,1.45,1.049],[1,.06,.02],1.7)
camera('jaws_low','Standing',0,'quarter',[0,1.48,.88],[.24,-.63,1],3.05)
camera('party','Attack',.62,'front',[0,1.02,0],[0,.055,1],9.5)
camera('belly','Walking',.9,'left',[.288,.269,.395],[.92,-.48,.5],1.7)
(p/'review/cameras.json').write_text(json.dumps(spec,indent=2)+'\n')
if len(sys.argv)>1:
    requested = set(sys.argv[1:])
    spec = [s for s in spec if s.split(':')[0] in requested]
    assert len(spec) == len(requested)
for tag in ('before','r20'):
    for tier in 'abc':
        shots(p,p/'review/shots',f'm266_{tier}_{tag}',spec)
