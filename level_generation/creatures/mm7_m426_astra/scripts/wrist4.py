"""Only rename the 14 hand and forearm nodes in a disposable copy for the unmodified lead script."""
from export4 import *
g=Glb(actor)
nodes={n['name']:n for n in g.json['nodes']}
for s,side in [('Left','L'),('Right','R')]:
    for k,j in dict(Arm='UpperArm',ForeArm='Forearm',Hand='Hand',Twist='ForearmTwist',
                      Index1='Finger1',Middle1='Finger2',Pinky1='Finger4').items():
        nodes['B_'+side+'_'+j]['name']=s+k
g.write(work/'wrist_alias.glb')
assert Glb(work/'wrist_alias.glb').bin==Glb(actor).bin
