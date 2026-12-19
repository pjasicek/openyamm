"""Blender cloth on the bind body. Transfer its surface back at the original UV grid sites."""
import bpy,numpy as np,json
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
d=np.load(w/'s1b/surface.npz')
V,T,G=d['v'],d['tri'],d['tag']
sec=json.loads((w/'s1b/sections.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mesh(name,v,t):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],t)
    me.update()
    ob=bpy.data.objects.new(name,me)
    sc.collection.objects.link(ob)
    return ob
body=mesh('Form',V,T[(T.max(1)<np.min(sec['Hood']))&(V[T,2].max(1)>1.05)])
body.modifiers.new('Form','COLLISION')
body.collision.thickness_outer=.002
body.collision.thickness_inner=.001
coat=np.array(sec['Cloak'])
points=V[coat[1,:6]].copy()
# Loosen the gathered pattern before dropping onto the sloping shoulder.
points[1:5,:,2]+=.017
points[1:5,:,1]-=np.abs(np.linspace(-1,1,21))[None,:]**5*np.array([-.004,-.012,.003,.006])[:,None]
def subdivide(p):
    for axis in (0,1):
        p=p.swapaxes(0,axis)
        x=np.linspace(0,len(p)-1,(len(p)-1)*4+1)
        j=np.minimum(x.astype(int),len(p)-2)
        p=p[j]+(p[j+1]-p[j])*(x-j)[:,None,None]
        p=p.swapaxes(0,axis)
    return p
sheet=subdivide(points)
m,n=sheet.shape[:2]
faces=[(i,i+1,i+1+n,i+n) for i in range((m-1)*n) if i%n<n-1]
ob=mesh('Cape',sheet.reshape(-1,3),faces)
group=ob.vertex_groups.new(name='Gather')
group.add(list(range(n))+list(range(n*(m-1),m*n)),1,'REPLACE')
for i in range(1,m-1):
    group.add(list(range(i*n,(i+1)*n)),.075 if i<17 else .16,'REPLACE')
cloth=ob.modifiers.new('Drape','CLOTH')
s=cloth.settings
s.quality=9
s.mass=.22
s.air_damping=5
s.vertex_group_mass=group.name
s.tension_stiffness=28
s.compression_stiffness=22
s.shear_stiffness=14
s.bending_stiffness=.09
s.bending_damping=1
s.time_scale=.28
cloth.collision_settings.distance_min=.002
cloth.collision_settings.collision_quality=5
for f in range(1,13):
    sc.frame_set(f)
    mesh_data=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co[:] for p in mesh_data.vertices]).reshape(sheet.shape)
    if f in (1,9,20,31):print(f,np.round(v[::4,-1]*1000))
assert np.isfinite(v).all() and np.max(abs(v-sheet))<.2
np.save(w/'drape.npy',v)
