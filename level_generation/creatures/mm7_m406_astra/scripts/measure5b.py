"""Motion measurements using arm_trace.py's standing frame and the fitted sword, in world mm."""
from export5b import *
if 's6' in sys.argv:
    from shoulder6 import candidate,D,out
sample=np.load(D/'samples.npz')
world=sample['world']
names=labels(Model(Glb(candidate)))
def x(k):return world[:,names.index(k),:3,3]@C.T*1000
def elbow_angle(l):
    a=x(l+'UpperArm')-x(l+'Forearm')
    b=x(l+'Hand')-x(l+'Forearm')
    return np.rad2deg(np.arccos(dot(normal(a),normal(b))))
line=x('R UpperArm')-x('L UpperArm')
right=unit(line[0]*[1,1,0])
basis=np.array([np.cross(Z,right),right,Z])
yaw=np.rad2deg(np.arctan2(-line@basis[0],line@basis[1]))
h=x('Head')[0,2]-min(x('R Foot')[0,2],x('L Foot')[0,2])
hand=x('R Hand')
rel=(hand-x('R UpperArm'))@basis.T/h
speed=np.r_[0,norm(np.diff(hand,axis=0))*.06]
sword=C@world[:,names.index('Sword'),:3,:3]
tip=sample['prop'][:,np.argmax(norm(weapon['v']))]
vel=np.gradient(tip,axis=0)
edge=mv(trans(sword),vel)
err=np.rad2deg(np.arctan2(abs(edge[:,2]),edge[:,0]))
spd=norm(vel)*.06
bk=sword[:,:,1]@basis.T
vertical=np.interp(0,bk[34:42,0],t[34:42])
rim=sample['v'][:,np.unique(T[tags=='Band']),2].max(1)
elbow=elbow_angle('R ')
left=elbow_angle('L ')
balance=normal(x('L Hand')-x('L UpperArm'))
elevation=np.rad2deg(np.arcsin(balance[:,2]))
step=Rotation.from_matrix((world[1:,:,:3,:3]@trans(world[:-1,:,:3,:3])).reshape(-1,3,3)).magnitude()
recovery=speed[57:]
peaks=np.flatnonzero((recovery[1:-1]>recovery[2:])&(recovery[1:-1]>recovery[:-2]))+58
outward=(x('R UpperArm')[36:46,0]-tip[36:46,0]).max()
result=dict(wrist_peak_mps=speed.max(),outward_mm=outward,tip_impact_mm=tip[45].tolist(),vertical_s=vertical,above_rim_at_600_mm=hand[36,2]-rim[36],elbow_at_impact=elbow[45],wrist_H=rel[45].tolist(),
            blade_at_impact=bk[45].tolist(),tip_peak_mps=spd.max(),peak_s=t[spd.argmax()],edge_worst_deg=err[33:49].max(),
            left_give_deg=np.ptp(elevation[33:55]),left_elbow_deg=[left[33:55].min(),left[33:55].max()],
            trunk_range_deg=np.ptp(yaw),elbow_min_after=elbow[45:58].min(),speed_mps=speed[44:51].tolist(),
            max_speed_loss_pct=100*(1-(speed[46:58]/speed[45:57]).min()),hip_offset_mm=((hand-x('Pelvis'))[57]@basis.T).tolist(),
            blade_followthrough=bk[57].tolist(),recovery_peaks=peaks.tolist(),recovery_peak_mps=recovery.max(),
            max_joint_step_deg=np.rad2deg(step.max()))
print(json.dumps(result,default=float))
(out/'measurements.json').write_text(json.dumps(result,indent=2,default=float))
np.savetxt(out/'trace.csv',np.column_stack([t,elbow,left,elevation,yaw,rel,speed,bk,spd,err,hand[:,2]-rim]),delimiter=',',
    header='seconds,right_elbow,left_elbow,left_elevation,trunk_yaw,wrist_forward_H,wrist_right_H,wrist_up_H,wrist_mps,blade_forward,blade_right,blade_up,tip_mps,edge_deg,above_rim_mm',comments='',fmt='%.6f')
peak=spd.argmax()
assert spd[peak]>=25 and speed.max()>=12 and outward<450
assert np.all(np.diff(spd[33:peak+1])>0) and np.all(np.diff(spd[peak:49])<0)
assert vertical>=.62 and hand[36,2]>rim[36] and 140<=elbow[45]<=160 and -.20<=rel[45,2]<=-.05
assert abs(bk[45,2])<.15 and abs(spd.argmax()-45)<=3 and err[33:49].max()<15
assert elbow[45:58].min()>=110 and result['max_speed_loss_pct']<=50 and np.ptp(yaw)<=70
assert len(peaks)==1 and result['max_joint_step_deg']<60
assert 15<=result['left_give_deg']<=25 and left[33:55].min()>=150 and left[33:55].max()<=165
