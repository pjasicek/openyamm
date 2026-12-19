"""Build the unrigged clay, reopen and audit its actual triangles."""
import sys,json,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from head import *
from check import topology
import fairing
W=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0

def triangles(me):
    me.calc_loop_triangles()
    return np.array([t.vertices[:] for t in me.loop_triangles]),np.array([parts[t.polygon_index] for t in me.loop_triangles])

smooth_parts=['Hair','Tunic','Trousers','Sleeve','Panel','Mantle','Cape','Lining','Face','Neck']

def smooth(me,allowed=None):
    # Recheck after each pass because the preferred quad diagonal can change.
    for step in range(10):
        tri,tags=triangles(me)
        v=np.array([p.co[:] for p in me.vertices])*1000
        use=np.isin(tags,smooth_parts)
        t=tri[use]; labels=tags[use]
        groups=fairing.pairs(v,t,labels,creases)
        stats=fairing.angles(v,t,groups)
        if all(not item['over_35'] for item in stats.values()) or 'raw' in args:break
        # The eyelid rim sits against the eyeball. Keep its silhouette during fairing.
        free=np.setdiff1d(np.unique(t),tri[tags=='Lash'])
        if allowed is not None:free=np.intersect1d(free,allowed)
        np.savez(W/'fair.npz',v=v,tri=t,tags=labels,sharp=sorted(creases),free=free)
        subprocess.run(['python3','-B',fairing.__file__,W/'fair.npz',W/'fair.npy'],check=True,timeout=100)
        for k,pos in zip(free,np.load(W/'fair.npy')[free]):
            me.vertices[k].co=Vector(pos)/1000
        me.update()
    print('angles',stats)
    return stats

neck=portrait()
head_end=len(V)
if 'head' in args:
    cap(neck,'Neck')
else:
    from body import costume
    costume(neck)
# A slight upright counterpoise through heel, hip and nape.
for v in V:
    if v.y<0:
        v.y*=np.interp(v.z,[0,160,240,470,555,655,840,1200,1300,1410,1480],[.96,.97,.94,.87,.90,1.12,1.08,1.045,.92,.82,1])
    # Bring the high back and fastenings in close to the neck.
    v.y*=np.interp(v.z,[1240,1312,1380,1435,1465,1474],[1,.93,.84,.83,.97,1])
    v.y+=np.interp(v.z,[0,150,505,900,1280,1480,1700],[-13,-11,11,6,9,23,23])
if 'head' not in args:
    from body import sections
    from cloth import fit_cord
    fit_cord(sections)
obj=build()
me=obj.data
print('Pre fair',len(me.loop_triangles),Counter(parts[t.polygon_index] for t in me.loop_triangles),flush=True)
if 'head' in args:
    smooth(me)
else:
    # Preserve the accepted body, portrait and lower hair exactly.
    approved=np.load(W/'before_3'/'surface.npz')['v']
    assert len(approved)==len(V)
    for vertex,co in zip(me.vertices,approved*.001):
        vertex.co=co
    from forelock import sculpt
    mobile=sculpt(me,forelock,reflected)
    def both(line):return [reflected[i] for i in line[:0:-1]]+line
    np.savez(W/'forelock.npz',line=both(forelock[0]),skin=both(list(range(forelock[0][0]-13,forelock[0][0]))))
    smooth(me,mobile)
stats={'stage':1}
top=max(p.co.z for p in me.vertices)
for k,p in enumerate(me.vertices):
    if 'head' in args:p.co.z+=(1.70-top)*max(0,(p.co.z-1.64)/(top-1.64))
    V[k]=p.co*1000
me.update()
if 'head' not in args:
    from finish import shape_normals
    shape_normals(me)
    from mathutils import Quaternion
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
            space.region_3d.view_distance=2.86
            space.region_3d.view_location=(0,0,.91)
            space.region_3d.view_rotation=Quaternion((0,0,1),-.42)@Quaternion((1,0,0),1.54)
            space.region_3d.view_perspective='ORTHO'
    name=str(W/'nobl_astra.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    obj=bpy.context.active_object
    assert len(bpy.data.objects)==1 and obj.name=='Swordsman' and not obj.data.uv_layers
    assert not bpy.data.armatures and not obj.modifiers and not obj.animation_data
    me=obj.data
stats.update(topology(me))
tri,tags=triangles(me)
v=np.array([vert.co[:] for vert in me.vertices])*1000
use=np.isin(tags,smooth_parts)
stats['dihedrals']=fairing.angles(v,tri[use],fairing.pairs(v,tri[use],tags[use],creases))
seam=np.intersect1d(tri[tags=='Sleeve'],tri[tags=='Tunic'])
stats['weld_vertices']=[int(np.count_nonzero(v[seam,0]*side>0)) for side in (-1,1)]
assert min(stats['weld_vertices'])>=10
stats.update(material_triangles=dict(Counter(tags.tolist())),head_end=head_end,
             landmarks={k:list(V[i]) for k,i in marks.items()},landmark_vertices=marks,
             min_triangle_mm2=min(t.area*1e6 for t in me.loop_triangles))
np.savez(W/'surface.npz',v=v,tri=tri,tags=tags,n=np.array([n.vector[:] for n in me.corner_normals])[[t.loops[:] for t in me.loop_triangles]],tone=[tones.get(k,.43) for k in tags])
(W/'mesh.json').write_text(json.dumps(stats,indent=2))
