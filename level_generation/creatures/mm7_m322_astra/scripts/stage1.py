"""Run with the isolated creature Blender launcher. The blend has no rig, UVs or animation."""
import sys, json, subprocess, os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
pfem=P.parent/'mm6_pfem_astra/scripts'
sys.path[:0]=[str(P/'scripts'),str(pfem)]
from mesh import *
import fairing
from check import check_digits
from mathutils.bvhtree import BVHTree
import elf_head
import arms

W=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
neck=elf_head.head()
from figure import torso,arm
rim,waist=torso(neck)
arm(rim)
from legs import legs
legs(waist)
ids=mirror(0,0)
for k,i in list(marks.items()):
    if ids[i]!=i: marks[k+'_R']=ids[i]
ends=elf_head.ends|{ids[i] for i in elf_head.ends}
for i,k in ids.items():
    v=V[k]
    if v.x<0 and 163<v.z<900 and 0<v.y+130 and abs(v.x)<246:
        f=exp(-((v.z-548)/94)**2)+exp(-((v.z-200)/36)**2)+exp(-((v.z-835)/36)**2)
        v.z+=3*f*sin(.035*v.x+.03*v.y)
        v.y+=2*f*cos(.105*v.z+.021*v.x)
digits=arms.digits+ [([ids[k] for k in r],[ids[k] for k in tip]) for r,tip in arms.digits]
for v in V:
    if abs(v.x)<.0001: v.x=0
# Round the chin, philtrum and bridge after welding the mirror seam.
fair([i for i,v in enumerate(V) if abs(v.x)<23 and 1530<v.z<1560 and v.y<-61],.43,4)
fair([i for i,v in enumerate(V) if abs(v.x)<.01 and 1580<v.z<1675 and v.y<-90],.33,2)
fair([i for i,v in enumerate(V) if abs(v.x)<32 and 1555<v.z<1583 and v.y<-78
      and abs(v.z-1569)>3],.24,2)
fair([i for i,v in enumerate(V) if abs(v.x)<53 and 1500<v.z<1540 and v.y>-61],.34,2)
fair([i for i,v in enumerate(V) if abs(v.x)<163 and 1381<v.z<1480 and v.y<65],.25,2)
for v in V:
    if abs(v.x)<.0001: v.x=0

from shape import controls
coefficients=np.loadtxt(P/'scripts/shape.txt')
fields=controls(np.array(V))
shift=(coefficients@fields.reshape(len(fields),-1)).reshape(-1,3)
arms.base+=Vector(shift[arms.paths[1][3][0]])
for i,v in enumerate(V):
    v+=Vector(shift[i])
import finish
finish.sculpt()
mirrorIndex=finish.condition(ids)
for v in V:
    if abs(v.z)<.00001: v.z=0
me=bpy.data.meshes.new('A06 | elf')
me.from_pydata([v/1000 for v in V],[],F)
me.update()
assert not me.validate(verbose=True)
ob=bpy.data.objects.new('Elf',me)
sc.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
tones={'Eye':.63,'Limbus':.05,'Iris':.126,'Pupil':.006,'Lash':.045,'Lip':.263,'Brow':.156,
       'Hair':.225,'Vest':.192,'Edge':.127,'Brass':.57,'Cord':.094,'Sole':.09,'Boot':.185,
       'Cuff':.227,'Guard':.205,'Wrap':.152,'Trousers':.29,'Seam':.197,'Nail':.565}
for name in dict.fromkeys(parts):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(tones.get(name,.435),)*3+(1,)
    m.roughness=.74
    me.materials.append(m)
for f,name in zip(me.polygons,parts):
    f.use_smooth=True
    f.material_index=me.materials.find(name)
for e in me.edges: e.use_edge_sharp=e.key in creases and any(V[i].x for i in e.vertices)
bm=bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(me)
bm.free()
me.update()
def tris():
    return np.array([t.vertices[:] for t in me.loop_triangles]), np.array([parts[t.polygon_index] for t in me.loop_triangles])
T,tags=tris()
hair=T[tags=='Hair']
free=np.setdiff1d(hair,T[tags!='Hair'])
if 'quick' not in sys.argv:
    np.savez(W/'fair.npz',v=np.array(V)-[0,0,200],tri=hair,tags=tags[tags=='Hair'],free=free,tips=list(ends))
    subprocess.run(['python3',str(pfem/'fairing.py'),str(W/'fair.npz'),str(W/'fair.npy')],check=True,timeout=90)
    points=np.load(W/'fair.npy')+[0,0,200]
    for i in free:
        V[i]=Vector(points[i])
        me.vertices[i].co=V[i]/1000
    me.update()
    T,tags=tris()

print(len(T),Counter(tags.tolist()))
finish.shade(me)
stats=dict(triangles=len(T),vertices=len(V),polygons=len(F),quads=sum(len(f)==4 for f in F),
           parts=dict(Counter(tags.tolist())),marks=marks,
           hair= fairing.angles(np.array(V),hair,fairing.pairs(np.array(V),hair,tags[tags=='Hair'],ends)))
bm=bmesh.new()
bm.from_mesh(me)
stats.update(tips=check_digits(me,digits),lengths=arms.lengths,paths=arms.paths,
             wrist=list(arms.base),hand_axes=[list(v) for v in (arms.across,arms.normal,arms.h)])
stats.update(nonmanifold=sum(not e.is_manifold for e in bm.edges),bad_vertices=sum(not v.is_manifold for v in bm.verts),
             inconsistent=sum(not e.is_contiguous for e in bm.edges),volume=bm.calc_volume(signed=True),
             flipped=sum(t.normal.dot(me.polygons[t.polygon_index].normal)<0 for t in me.loop_triangles))
bm.free()
tree=BVHTree.FromPolygons(V,T.tolist(),all_triangles=True)
hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(T[i])&set(T[j])]
stats['crossings']=len(hits)
q=np.array(V)
assert not hits, Counter((str(tags[i]),str(tags[j])) for i,j in hits)
print({k:v for k,v in stats.items() if k not in ('marks','parts','paths')})
cn=np.array([c.vector[:] for c in me.corner_normals])
np.savez(W/'surface.npz',v=q,mirror=mirrorIndex,tri=T,tags=tags,n=cn[np.array([t.loops[:] for t in me.loop_triangles])],
         tone=[tones.get(n,.435) for n in tags])
(W/'mesh.json').write_text(json.dumps(stats,indent=2))
if 'quick' not in sys.argv:
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.overlay.show_overlays=False
            view.shading.color_type='MATERIAL'
            rv=view.region_3d
            rv.view_rotation=Vector((.35,1,-.02)).to_track_quat('-Z','Y')
            rv.view_distance=2.15
            rv.view_location=(0,0,.865)
            rv.view_perspective='ORTHO'
    sc.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'m322_astra.blend'))
