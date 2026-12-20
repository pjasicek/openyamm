"""Half-frame world-space checks for the overhead cut."""
from reels import actual, data, axes, T, tags, V, weapon, index, norm, dot, normal, out, np, json
x=data['AttackX']*1000
q=data['AttackR']
v=actual('Attack')
a,e,h,hd=[x[:,index[k]] for k in ['R UpperArm','R Forearm','R Hand','Head']]
bent=np.degrees(np.arccos(dot(normal(h-e),normal(e-a))))
rim=v[:,np.unique(T[tags=='Band']),2].max(1)
k=np.argmax(h[:,2])
tip=v[:,len(V)+np.argmax(weapon['v'][:,1])]
outward=(a[36:46,0]-tip[36:46,0]).max()
rise=h[k,2]-rim[k]
side=abs(h[k,0]-hd[k,0])
speed=norm(np.gradient(tip,axis=0))*.06
assert rise>=150 and side<=250 and 60<=bent[k]<=110
blade=weapon['v'][:,1]>150
behind=v[k,len(V):][blade,1].min()-hd[k,1]
assert behind>0 and tip[k,1]>h[k,1]
assert np.all(np.diff(tip[36:46,2])<0) and np.all(np.diff(tip[36:46,0])>0) and outward<450
peak=33+speed[33:49].argmax()
assert np.all(np.diff(speed[33:peak+1])>0) and np.all(np.diff(speed[peak:49])<0)
from scipy.spatial import cKDTree
spike=np.unique(T[tags=='Crest'])
distance=min(cKDTree(z[spike]).query(z[len(V):])[0].min() for z in v)
row=dict(seconds=k/60,above_rim_mm=rise,side_mm=side,bend_deg=bent[k],behind_mm=behind,
         max_outward_mm=outward,peak_s=peak/60,tip_at_impact_mm=tip[45].tolist(),nearest_crest_vertex_mm=distance)
print(row)
(out/'windup.json').write_text(json.dumps(row,indent=2,default=float))
