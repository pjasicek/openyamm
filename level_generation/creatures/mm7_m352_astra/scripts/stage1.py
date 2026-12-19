import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from head import *
from check import topology,check_digits
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
if 'draft' in args:
    work=work/'draft'
    work.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from body import torso,legs,throat
from arms import arms,paths,sleeve
neck=portrait()
end=len(V)
left,right,waist=torso(neck)
legs(waist)
start=len(V)
arms(left,right)
(work/"sections.json").write_text(json.dumps(dict(head=end,sleeve=sleeve,neck=throat,arms=start,armholes=[left,right])))
from townsman import grow_beard
growth=grow_beard()
from locks import ends,rails,notches
(work/'locks.json').write_text(json.dumps(dict(ends=ends,rails=rails,notches=notches)))
ob=build()
me=ob.data
angles={} if "raw" in args else finish(me,work)
comb(me)
np.savez(work/'surface.npz',v=np.array(V),skin=np.array(V)-growth,normals=np.array([[tuple(me.corner_normals[l].vector) for l in t.loops] for t in me.loop_triangles]),tri=[tuple(t.vertices) for t in me.loop_triangles],
         tags=[parts[t.polygon_index] for t in me.loop_triangles],sharp=sorted(creases))
(work/'rings.json').write_text(json.dumps(paths))
stats=topology(me)
stats["dihedrals"]=angles
# Use actual post-fairing positions, including the split edge at each tip.
from mathutils.bvhtree import BVHTree
cloth=BVHTree.FromPolygons(V,[list(t.vertices) for t in me.loop_triangles
                            if parts[t.polygon_index] in ('Tunic','Brass','Collar')],all_triangles=True)
stats['locks']=[]
for m,(rail,end) in enumerate(zip(rails,ends,strict=True)):
    delta=np.diff(np.array(V)[rail],axis=0)
    delta/=np.linalg.norm(delta,axis=1)[:,None]
    steps=np.degrees(np.arccos(np.clip((delta[:-1]*delta[1:]).sum(1),-1,1)))
    q=np.array(V)[end]
    mid=len(end)//2
    section=.5*(q[:mid]+q[:mid-1:-1])
    thickness=np.linalg.norm(q[:mid]-q[:mid-1:-1],axis=1)
    gap=[cloth.find_nearest(V[i])[3] for i in end[mid:]]
    stats['locks'].append(dict(rail=rail,steps_deg=steps.round(3).tolist(),
        max_step_deg=round(float(steps[:-3].max()),3),
        tip_width_mm=round(float(np.linalg.norm((section[-1]-section[0])[:2])),3),
        tip_thickness_mm=[round(float(t),3) for t in (thickness.min(),thickness.max())],
        tip_z_mm=round(float(q[:,2].min()),3),
        tip_gap_mm=round(max(gap),3)))
# Depth along the fall to the line joining the lips immediately either side of the slit.
stats['notch_depths_mm']=[round(V[k].z-(V[a[len(a)//2-1]].z+V[b[0]].z)/2,3)
                          for k,a,b in zip(notches,ends,ends[1:])]
stats['max_lock_step_deg']=max(g['max_step_deg'] for g in stats['locks'])
stats['tip_spread_mm']=round(float(np.ptp([g['tip_z_mm'] for g in stats['locks']])),3)
stats['forehead_roll_mm']=round(V[marks['widow']].y-min(v.y for v in V if
                            abs(v.x)<.1 and v.z>=V[marks['widow']].z),3)
# Every armhole edge must have a sleeve on one side and a tunic panel on the other.
for hole in (left,right):
    for a,b in zip(hole,hole[1:]+hole[:1]):
        assert sorted(tag for f,tag in zip(F,parts) if a in f and b in f)==['Sleeve','Tunic']
stats['welded_armhole_edges']=[len(left),len(right)]
stats["tips_after_cuts"]=check_digits(me,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
stats["digit_lengths_mm"]=[float(np.linalg.norm(np.diff(np.array(V)[r].mean(1),axis=0),axis=1).sum()) for r in paths]
stats["shortest_edge_mm"]=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
print(stats['material_triangles'])
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
(work/'mesh.json').write_text(json.dumps(stats,indent=2))

if 'draft' not in args:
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
            space.region_3d.view_location=(0,0,.94)
            space.region_3d.view_rotation=Quaternion((0,0,1),-.42)@Quaternion((1,0,0),1.54)
            space.region_3d.view_perspective='ORTHO'
    name=str(work/'mm7_m352_astra.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==1 and ob.name=='M352' and not ob.data.uv_layers
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    assert len(ob.data.loop_triangles)==stats['triangles']
