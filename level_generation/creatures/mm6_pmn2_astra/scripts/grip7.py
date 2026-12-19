"""Confirm B at the 735 tested instants against the evaluated master and the gripped prop."""
from inputs import *
from scipy.spatial import cKDTree
folder=P/'export/s7'
b=P/'work/s6b'
m=Model(Glb(folder/'B/mm6_pmn2_astra.glb'))
ash=Model(Glb(folder/'mm6_pmn2_staff_astra.glb'))
wood=ash.primitives[0]['positions']
rod=np.load(P/'work/s4/Ash_ids.npy')
slot=next(i for i,node in enumerate(m.glb.json['nodes']) if node['name']=='Staff')
reference=np.load(work/'bound.npz')['v']
err,ids=cKDTree(reference).query(np.vstack([entry['positions'] for entry in m.primitives])[:,[0,2,1]]*[1,-1,1])
assert err.max()<1e-6
_,hand=np.unique(ids,return_index=True)
hand=hand[ids[hand]>=5584]
assert len(hand)==422
def maximum(a,b):return float(np.linalg.norm(a-b,axis=1).max())
result={}
for role in m.clips:
    master=np.load(b/f'{role}_actual.npy',mmap_mode='r')
    prop=np.load(b/f'{role}_master_staff.npy',mmap_mode='r')
    measured=[]
    for i,t in enumerate(m.clip_times(role)):
        pose=m.world(m.sample(role,t))
        mat=pose[slot]
        v=np.vstack([q for q,faces in m.skinned_positions(pose)])*1000
        local=(v[hand]-mat[:3,3]*1000)@mat[:3,:3]
        if not result and i==0:rest=local
        shaft=(wood@mat[:3,:3].T+mat[:3,3])*1000
        measured.append([maximum(v[:,[0,2,1]]*[1,-1,1],master[i,ids]),
                         maximum(shaft[:,[0,2,1]]*[1,-1,1],prop[i,rod]),maximum(local,rest),
                         v[:,1].min(),shaft[:,1].min(),np.linalg.norm(local[:,[0,2]],axis=1).min()])
    body,staff,grip,floor,low,radius=np.array(measured).T
    result[role]=dict(samples=len(body),body_mm=body.max(),prop_mm=staff.max(),hand_drift_mm=grip.max(),
                      body_floor_mm=[floor.min(),floor.max()],shaft_low_mm=low.min(),grip_radius_mm=radius.min())
    print(role,result[role],flush=True)
    assert max(body.max(),staff.max(),grip.max())<.04 and min(floor.min(),low.min())>-.01
    assert floor.max()<20 and radius.min()>19
assert sum(row['samples'] for row in result.values())==735
(P/'review/s7/grip.json').write_text(json.dumps(result,indent=2))
