"""Full-body, facial, six grip, torso and coil comparisons in the project's shared Three.js viewer."""
import json
import os
import sys
from pathlib import Path

import numpy as np
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared'))
import texpass_viewer_shots as capture

# Chrome's Unix socket needs a short absolute temp path. /proc binds it to this process's project directory.
os.chdir(p/'work/tmp')
os.environ['TMPDIR'] = f'/proc/{os.getpid()}/cwd'
driver = capture.SCRIPT.read_text().replace("mkdtemp('/tmp/openyamm-viewer-shots-')",
                                           "mkdtemp(process.env.TMPDIR+'/shot-')")
capture.SCRIPT = p/'work/viewer_shots.mjs'
capture.SCRIPT.write_text(driver)
spec = []
def camera(name,clip,time,view,target,direction,distance):
    target = np.asarray(target)
    position = target + np.asarray(direction)*distance/np.linalg.norm(direction)
    def coords(v):
        return ','.join(f'{x:.4f}' for x in v)
    spec.append(f'{name}:{clip}:{time}:{view}:body:{coords(position)}:{coords(target)}')
for clip,t in [('Standing',0),('Walk',.35),('Attack',.7),('Hit',.25)]:
    for view,axis in [('front',[0,.12,1]),('quarter',[-.7,.32,1]),('back',[0,.36,-1])]:
        target, distance = ([0,1.25,-.4],7.0) if view=='back' else ([0,1.35,-.3],5.9)
        camera(clip.lower()+'_'+view,clip,t,view,target,axis,distance)
camera('strike','Attack',1,'quarter',[-.1,1,-.12],[-.65,.3,1],5.9)
for name,axis in [('front',[0,0,1]),('quarter',[-.8,.12,1]),('profile',[1,0,.03]),('low',[.5,-.35,1]),('back',[0,.22,-1])]:
    camera('head_'+name,'Standing',0,'quarter',[-.025,2.015,.005],axis,.89)
for side,centres in [('left',[(.67,1.79,.11),(.60,1.45,.12),(.45,1.23,.12)]),
                     ('right',[(-.69,1.77,.16),(-.65,1.43,.13),(-.49,1.2,.12)])]:
    for k,target in enumerate(centres,1):
        camera(side+str(k),'Standing',0,'front',target,[.23 if side=='left' else -.23,.24,1],.68)
camera('torso','Standing',0,'quarter',[-.02,1.49,-.02],[.48,.13,1],1.52)
camera('torso_back','Walk',.35,'back',[0,1.45,-.04],[-.44,.05,-1],1.55)
camera('coil','Walk',.35,'back',[.08,.32,-.53],[.5,.9,-1],3.2)
camera('coil_above','Standing',0,'quarter',[.02,.29,-.61],[.64,1.6,-.93],3.7)
camera('party','Attack',1,'front',[0,1.12,-.1],[0,.05,1],9.5)
(p/'review/cameras.json').write_text(json.dumps(spec,indent=2)+'\n')
if len(sys.argv)>1:
    requested=set(sys.argv[1:])
    spec=[s for s in spec if s.split(':')[0] in requested]
    assert len(spec)==len(requested)
for tag in ('before','r20'):
    for tier in 'abc':
        capture.shots(p,p/'review/shots',f'naga_{tier}_{tag}',spec)
