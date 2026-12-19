"""Source and retarget in Blender space. Distances in mm and angles in degrees."""
import json
from capture import clips, track, pelvis, donor, C, dot, unit
from steel import *
m=dict(np.load(out/'motion.npz'))
j=names.index
def angle(x):
    return np.degrees(np.arctan2(-x[:,1],x[:,2]))
def pitch_span(X,root,neck):
    return float(np.ptp(angle(X[:,neck]-X[:,root])))
X=m['AttackX']*1000
old=z['AttackX']*1000
x=np.array([donor.world(donor.sample(clips['Attack'],t))[:,:3,3]@C.T for t in np.arange(91)/60])
bend=[float(np.ptp(angle(x[:,58]-(x[:,5]+x[:,12])/2)))]+[pitch_span(t,j(pelvis),j('B_Neck')) for t in [old,X]]
hip,knee,ankle=[X[:,j('B_L_'+b)] for b in ['Thigh','Calf','Foot']]
a=knee-hip
b=ankle-knee
flex=np.degrees(np.arccos(np.clip(dot(a,b)/mag(a)/mag(b),-1,1)))
travel=X[:,j(pelvis)]-X[0,j(pelvis)]
feet=[float(mag(X[:,j(s+'Foot')]-X[0,j(s+'Foot')]).max()) for s in sides]
u=ref['Axe'][np.argmin(ref['Axe'][:,0])]
R=m['AttackR'][:,j('Axe')]
tip=X[:,j('Axe')]+mv(R,u)
v=.06*np.gradient(tip,axis=0)
edge=mv(R,unit(u*[1,1,0]))
lead=dot(v,edge)/mag(v)
delta=np.diff(tip,axis=0)
impact=abs(timekeys('Attack')[1:]-.85)<=.050001
signed=float(np.mean((dot(delta,edge[1:])/mag(delta))[impact]))
def pose(k):
    return np.load(out/f'{k}_skin.npy',mmap_mode='r')
stand=pose('Standing')[0]
fall=pose('Death')
joins={k:float(abs(pose(k)[[0,-1]]-stand).max()) for k in ['Attack','Hit','Fidget']}
joins.update(Death=float(abs(fall[0]-stand).max()),Dead=float(abs(pose('Dead')-fall[-1]).max()))
fling={}
for s,name in enumerate(props):
    D=m['DeathX']*1000
    vhand=(D[30,j(sides[s]+'Hand')]-D[29,j(sides[s]+'Hand')])*.06
    delta=(D[31,j(name)]-D[30,j(name)])*.06
    assert np.allclose(delta,vhand-[0,0,9.81/120])
    pts=fall[:,len(V):len(V)+len(ref['Shield'])] if not s else fall[:,-len(ref['Axe']):]
    fling[name]=dict(mps=vhand.tolist(),rest_floor=float(pts[-1,:,2].min()))
    assert abs(fling[name]['rest_floor'])<.01
result=dict(signed_impact=signed,pitch_deg=bend,feet_drift_mm=feet,pelvis_at_blow=travel[51].tolist(),
    knee_deg=flex[[0,51]].tolist(),tip_speed_mps=mag(v)[49:54].tolist(),edge_cos=lead[49:54].tolist(),
    death_pelvis_mm=np.round(m['DeathX'][:85:3,j(pelvis),2]*1000,1).tolist(),release=fling,joins_mm=joins)
print(result)
(P/'review/s8/action.json').write_text(json.dumps(result,indent=2))
assert max(joins.values())<.001 and abs(fall[rest_key:]-fall[-1]).max()<.001
assert abs(fall[-1,plates,2].min())<.01 and abs(fall[-1,3312:4371,2].min())<3
assert abs(np.diff(m['DeathX'][38:51,j(pelvis),2])).max()<.085
assert bend[2]>=bend[1] and max(feet)<.01 and 80<=-travel[51,1]<=120
assert flex[51]>max(flex[0],52.6) and lead[51]>0 and signed>0 and v[51,1]<0 and mag(v).argmax()==51
