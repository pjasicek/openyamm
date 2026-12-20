"""Stage 1 only. Use evaluated geometry for closure, feet and the blade. No animation sampling."""
from collections import Counter
from digits import *
ref=json.loads((W/'inputs.json').read_text())
stats=json.loads((W/'mesh.json').read_text())
trial=json.loads((W/'probes.json').read_text())
dome=V[T[tags=='Dome'],2].max()
tip=V[:,2].max()
heights={}
for k,y in [('dome',dome),('tip',tip)]:
    old=ref[k+'_mm']
    heights[k]=dict(installed_mm=old,model_mm=float(y),units=y*.119,old_units=old*.119,delta_pct=(y/old-1)*100)
    assert abs(y/old-1)<.02
peasant=np.load(W/'mm7_m352.npz')['v'][:,2].max()*.10574
heights['above_peasant_pct']=(dome*.119/peasant-1)*100
assert len(stats['components'])==2 and stats['components'][1]==32
assert trial['separated_tips']==[56]*10
assert np.max(abs(V[s['hands'][0]]*[-1,1,1]-V[s['hands'][1]]))<.001
assert s['head']==stats['head_end']
for hole in s['holes']:
    for a,b in zip(hole,hole[1:]+hole[:1]):
        assert set(tags[np.isin(T,[a,b]).sum(1)==2])=={'Mail','Arm'}
closed=np.load(W/'closed.npz')['v']
q=(closed[:len(V)]-base)@B
other=(closed[s['hands'][1]]*[-1,1,1]-base)@B
assert np.max(abs(q[hand]-other))<.001
q[hand]=other
digits=measure(q)
assert np.max(abs(np.array(digits['ratios'])-[.845,.905,1,.950,.778]))<.035
assert max(digits['adjacent_gaps_mm'])<.5 and 0<=digits['minimum_to_grip_mm']<.5
assert max(digits['fingers_to_grip_mm'])<.5
# Project the long-finger surface into the Rise of Baa front-cover bins, sampled on our own mesh.
def cover(q,t):
    f=np.array(paths[1:])
    x0,x1=q[f[:,0],0].mean(1)[[0,-1]]
    parts=t[np.isin(t,f[:,1:]).all(1)]
    weights=np.array([[i,j,8-i-j] for i in range(9) for j in range(9-i)])/8
    x,y,z=((weights@q[parts]).reshape(-1,3)-origin).T
    r=np.hypot(y,z)
    a=np.degrees(np.arctan2(-y,z))
    valid=(r>10)&(r<38)
    hist=np.histogram2d(x[valid],a[valid],bins=[round((x1-x0)/5),10],range=[(x0,x1),(40,140)])[0]
    return np.mean(hist>0)*100
m=dict(zip(s['hands'][1],hand))
right=np.array([[m[v] for v in row] for row in T[np.isin(T,s['hands'][1]).all(1)]])
digits['cover_pct']=cover(q,right)
shaft=closed[len(V):][F]
for i,finger in enumerate(s['paths'][6:]):
    a=closed[T[np.isin(T,finger[1:]).all(1)]]
    digits.setdefault('distance_to_sword_mm',[]).append(gap(a,shaft))
assert max(digits['distance_to_sword_mm'])<2
assert digits['cover_pct']>=35
q0=q[np.array(paths[1:])].mean(2)-origin
angles=np.degrees(np.unwrap(np.arctan2(-q0[:,:,1],q0[:,:,2]),axis=1))
digits['wrap_deg']=(angles[:,-1]-angles[:,0]).tolist()
digits['tip_deg']=angles[:,-1].tolist()
assert min(digits['wrap_deg'])>100
heel=[]
for idx in s['feet']:
    sole=V[idx]
    assert np.min(sole[:,2])==0
    dx,dy,_=sole[8]-sole[0]
    heel.append(np.degrees(np.arctan2(abs(dy),abs(dx))))
assert max(heel)<=12
step=np.load(W/'stride.npz')['v']
contacts=[step[ids,2].min() for ids in s['feet']]
assert max(abs(np.array(contacts)))<1
# One triangle per count. Boundaries go with the downstream part.
group=np.full(len(V),'Torso and tabard',dtype='U24')
group[:s['head']]='Head and coif'
for j in range(2):
    group[np.concatenate(s['arms'][j][:11])]='Upper arms'
    group[np.concatenate(s['arms'][j][11:])]='Vambraces'
    group[s['hands'][j]]='Gauntlets'
    group[np.concatenate(list(s['legs'][j].values()))]='Legs and knees'
    group[s['feet'][j]]='Sabatons'
group[np.unique(T[(tags=='Rivet')&(V[T[:,0],2]<750)])]='Legs and knees'
totals=dict(Counter(group[T.max(1)]))
assert sum(totals.values())==stats['triangles']
metrics=dict(heights=heights,hand=digits,feet_angle_deg=heel,step_contact_mm=contacts,triangles=totals)
out=json.dumps(metrics,indent=2,default=float)
print(out)
(W/'measure.json').write_text(out)
