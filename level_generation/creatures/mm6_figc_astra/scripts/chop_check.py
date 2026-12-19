"""Measure the actual equipped GLB at the lead's 60 Hz samples in Blender axes."""
import json
import numpy as np
from capture import C, Model, Glb, axes, ref, mag, dot, mv
from steel import prior, P

def measure(folder):
    actor=Model(Glb(folder/'export/mm6_figc_astra.glb'))
    index=[n.get('name') for n in actor.glb.json['nodes']].index
    frames=np.array([actor.world(actor.sample('Attack',t/60)) for t in range(91)])
    def point(bone):
        return frames[:,index(bone),:3,3]@C.T*1000
    M=C@frames[:,index('Axe'),:3,:3]@C.T
    edge,flat,haft=(M@axes).transpose(2,0,1)
    tip=point('Axe')+mv(M,ref['Axe'][np.argmin(ref['Axe'][:,0])])
    vel=.06*np.gradient(tip,axis=0)
    speed=mag(vel)
    path=np.degrees(np.arcsin(vel[:,2]/np.maximum(speed,1e-10)))
    yaw=np.degrees(np.arctan2(haft[:,0],-haft[:,1]))
    pitch=np.degrees(np.arcsin(haft[:,2]))
    facing=np.degrees(np.arcsin(edge[:,2]))
    slap=np.degrees(np.arctan2(abs(dot(vel,flat)),dot(vel,edge)))
    sight=tip-[0,-1500,1397]
    visible=np.degrees(np.arcsin(abs(dot(sight,flat))/mag(sight)))
    hand=.06*mag(np.diff(point('B_R_Hand'),axis=0))
    pelvis=point('B_Pelvis')
    neck=point('B_Neck')-pelvis
    shoulder=point('B_L_UpperArm')-point('B_R_UpperArm')
    def knee(side):
        thigh,calf,foot=(point('B_'+side+'_'+n) for n in ('Thigh','Calf','Foot'))
        a,b=calf-thigh,foot-calf
        return np.degrees(np.arccos(dot(a,b)/mag(a)/mag(b)))
    def drift(side):
        boot=point('B_'+side+'_Foot')
        return float(mag(boot-boot[0]).max())
    hit=51
    return dict(peak_s=speed.argmax()/60, hand_mps=hand.max(),head_mps=speed[hit],
        sideways_fraction=abs(vel[hit,0])/speed[hit],path_pitch=path[hit],velocity=vel[hit].tolist(),
        yaw_at_blow=yaw[hit],pitch_at_blow=pitch[hit],pitch_at_900=pitch[54],
        speed_at_900=speed[54],max_abs_yaw=abs(yaw[48:67]).max(),max_abs_recovery=abs(yaw[67:76]).max(),
        edge_error_at_blow=slap[hit],max_error=slap[47:55].max(),highest_edge_pitch=facing[52:67].max(),
        max_angle_from_edge_on=visible[52:73].max(),
        shoulder_turn=np.ptp(np.degrees(np.unwrap(np.arctan2(shoulder[:,1],shoulder[:,0])))),
        trunk=np.ptp(np.degrees(np.arctan2(-neck[:,1],neck[:,2]))),drop_mm=np.ptp(pelvis[:,2]),
        knee_at_hit=[knee(s)[hit] for s in 'LR'],deepest_knee=[knee(s).max() for s in 'LR'],
        planted_mm=[drift(s) for s in 'LR'],min_speed_gain=np.diff(speed[41:52]).min(),
        follow_through=np.diff(speed[51:59]).max(),low_key=int(tip[:,2].argmin()),
        tip_at_low=tip[tip[:,2].argmin()].tolist(),tip_at_1200=tip[72].tolist(),
        min_inside_shoulder=(tip[54:76,0]-point('B_R_UpperArm')[54:76,0]).min(),
        max_x=tip[54:76,0].max(),tip_mm=tip[47:76].tolist())

old,new=measure(prior),measure(P)
(P/'review/s8/chop.json').write_text(json.dumps(dict(installed=old,candidate=new),indent=2))
for k in new:
    if k!='tip_mm':print(k,old[k],new[k])
assert new['peak_s']==.85 and new['path_pitch']<=-45 and new['sideways_fraction']<=.35
assert new['max_abs_yaw']<=20 and new['max_abs_recovery']<=30 and new['pitch_at_900']<0
assert new['max_error']<=15 and new['highest_edge_pitch']<=-45
assert new['min_inside_shoulder']>0 and new['max_x']<0
assert new['hand_mps']>=14 and new['head_mps']>=18 and new['shoulder_turn']>=60
assert new['min_speed_gain']>=0 and new['follow_through']<0 and new['speed_at_900']>=5
assert max(new['planted_mm'])<.01 and new['trunk']>=old['trunk']
assert np.all(np.array(new['deepest_knee'])>old['deepest_knee'])
