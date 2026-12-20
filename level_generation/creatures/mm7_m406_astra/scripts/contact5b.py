"""Evaluate the written GLB with the real prop at every key and every half step."""
from export5b import *
from study import groups
from contacts import fn
from scipy.spatial import cKDTree
if 's6' in sys.argv:
    from shoulder6 import candidate,D,out
g=Glb(candidate)
m=Model(g)
prop=Glb(W/'before_install/mm7_m406_sword.glb')
mesh=np.load(W/'s5/mesh_safe.npz')
sel=mesh['sel']
body=mesh['src_index'][mesh['faces']]
bind=np.load(W/'s5/mesh_in.npz')['verts']*1000
head=np.load(W/'s5/mesh_in.npz')['head']
parts=[]
for i,pr in enumerate(m.primitives):
    delta,ids=cKDTree(bind).query(pr['positions']@C.T*1000)
    assert delta.max()<.001
    assert np.array_equal(ids[pr['triangles']],body[head[sel]==i])
    parts.append(ids)
times=np.arange(177)/120
worlds=np.array([m.world(m.sample('Attack',s)) for s in times])
points=np.zeros((len(times),len(bind),3))
for v,w in zip(points,worlds):
    for ids,(verts,f) in zip(parts,m.skinned_positions(w)):
        v[ids]=verts@C.T*1000
socket=worlds[:,labels(m).index('Sword')]
blade=prop.json['meshes'][0]['primitives'][0]
sword=(prop.accessor(blade['attributes']['POSITION'])@trans(socket[:,:3,:3])+socket[:,None,:3,3])@C.T*1000
f=prop.accessor(blade['indices']).astype(int).reshape(-1,3)
tri=np.ascontiguousarray(np.vstack((body,f+len(bind))),'i')
h=np.empty((10000,2),'i')
contacts={}
regions=mesh['region']
for k,(v,sq) in enumerate(zip(points,sword)):
    z=np.ascontiguousarray(np.vstack((v,sq)),'d')
    n=fn(len(tri),z.ctypes.data,tri.ctypes.data,len(body),len(tri),h.ctypes.data,len(h))
    assert n>=0
    for i,j in h[:n]:
        a,b=groups[tri[[i,j],0]]
        if j>=len(body):name='sword'
        elif 'Skirt' in (a,b) or 'panels' in regions[[i,j]]:name='hem'
        elif {a,b}&set('Hand Ring1 Middle1 Pinky1 Thumb1 Index1 Forearm'.split()) and {a,b}&set('Spine Spine1 Spine2 Spine3 Head Calf Pelvis Thigh'.split()):name='arm'
        else:continue
        row=contacts.setdefault(f'{name} {a}/{b}',[])
        if k not in row:row.append(k)
floor=np.minimum(points[:,mesh['src_index'],2].min(1),sword[:,:,2].min(1))
baseline=np.load(W/'s4/Attack_actual.npy')[:,:,2].min(1)
diff=float(np.max(abs(floor[::2]-baseline)))
np.savez(D/'samples.npz',v=points[::2],prop=sword[::2],tri=tri,world=worlds[::2])
result=dict(samples=len(times),contacts=contacts,floor_mm=[float(floor.min()),float(floor.max())],floor_delta_mm=diff)
(out/'contacts.json').write_text(json.dumps(result,indent=2))
print(result,flush=True)
assert not contacts and diff<.01 and np.abs(floor).max()<20
