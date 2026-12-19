"""Unrigged sword. Local Y is the tip axis and X is the cutting direction, in the supplied socket."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import *
from check import topology
bpy.ops.wm.read_factory_settings(use_empty=True)
W=P/'work'
stations=[(62,24,4.5),(115,32,5),(190,21,4.5),(540,17.5,3.5),(625,21,4),(690,35,5),(758,22,3)]
rows=[]
for y,w,b in stations:
    r=[xyz((w*x,y,b*z)) for x,z in [(1,0),(.87,.41),(.10,.94),(0,1),(-.10,.94),(-.87,.41),
                                      (-1,0),(-.87,-.41),(-.10,-.94),(0,-1),(.10,-.94),(.87,-.41)]]
    if rows:
        for i,k in enumerate(r):
            face('Gold' if i in (3,4,9,10) else 'Sword',rows[-1][i-1],rows[-1][i],k,r[i-1])
    rows.append(r)
for i in [0,1,3,5,6,7,9,11]:sharp([r[i] for r in rows])
p=xyz((0,785,0))
for i,k in enumerate(r):face('Sword',r[i-1],k,p)
centre=xyz((0,62,0))
for i,k in enumerate(rows[0]):face('Sword',rows[0][i-1],k,centre)
sharp(rows[0],True)
# Broad, recurving quillons with flattened ends.
guard=[]
for i in range(-7,8):
    x,y,a,b=[(0,49,12.7,21),(26,49,12.7,18),(36,49,11.8,16),(41,50,8,11),
              (72,57,7,9),(107,71,9,10),(131,85,16,13),(139,91,15,12)][abs(i)]
    guard.append(ring(8,lambda t:(x*np.sign(i),y+a*np.clip(cos(t)*1.25,-1,1),b*np.clip(sin(t)*1.19,-1,1))))
    if abs(i) in (2,3,6):sharp(guard[-1],True)
tube(guard,'Gold')
# The 26 mm high points on the leather match the old grip. A short neck clears the little finger.
shaft=[]
for y,radius in [(-128,7),(-120,19),(-105,24),(-90,19),(-83,12),(-82,16),(-77,16),(-76,12),(-60,12.8),
              (-46,13),(-36,12),(-26,13),(-16,12),(-6,13),(8,12),(21,13),(31,14),(36,15)]:
    shaft.append(ring(8,lambda t:(radius*cos(t),y,radius*sin(t))))
tube(shaft,['Gold']*7+['Grip']*9+['Gold'])
for r in [shaft[5],shaft[6],shaft[7],shaft[-2]]:sharp(r,True)
obj=build()
obj.name='Sword'
obj.data.name='Swordsman | blade'
me=obj.data
bpy.context.preferences.filepaths.save_version=0
name=str(W/'nobl_sword_astra.blend')
bpy.ops.wm.save_as_mainfile(filepath=name)
bpy.ops.wm.open_mainfile(filepath=name)
me=bpy.context.active_object.data
assert not me.uv_layers and not bpy.data.armatures
V[:]=[v.co*1000 for v in me.vertices]
stats=topology(me)
stats['stations_mm']=[[y,max(abs(V[i].x) for i in r),max(abs(V[i].z) for i in r)] for r,(y,w,b) in zip(rows,stations)]
stats['max_error_mm']=float(np.abs(np.array(stats['stations_mm'])-stations).max())
assert stats['triangles']<=700 and stats['max_error_mm']<=.5 and abs(V[p].y-785)<.001
assert not any(stats[k] for k in ('zero_area','nonmanifold_edges','inside_faces','self_intersections'))
stats['tip_mm']=V[p].y
stats['guard_width_mm']=2*max(v.x for v in V)
np.savez(W/'sword.npz',v=np.array(V),tri=[tuple(t.vertices) for t in me.loop_triangles],
        n=np.array([n.vector[:] for n in me.corner_normals])[[t.loops[:] for t in me.loop_triangles]],
        tone=[tones[parts[t.polygon_index]] for t in me.loop_triangles])
(W/'sword.json').write_text(json.dumps(stats,indent=2))
