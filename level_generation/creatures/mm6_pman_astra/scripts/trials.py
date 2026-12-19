"""Disposable section controls. Evaluate the deformed triangles before photographing each test."""
from render import *
from study import geometry
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
import json

section=json.loads((work/'sections.json').read_text())
begin=section['arms']
size=(len(ob.data.vertices)-begin)//2
pivot=Vector((0,-.018,1.539))
origin=Quaternion()
probe='probe' in args
res=540 if preview else 1024
rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
sc.collection.objects.link(rig)
report={}

def fixture():
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    def control(name,indices,p):
        b=rig.data.edit_bones.new(name)
        b.head=p
        b.tail=b.head+Vector((0,.012,0))
        ob.vertex_groups.new(name=name).add(list(indices),1.,'REPLACE')
    for s in (1,-1):
        a=begin+(size if s<0 else 0)
        for j in (0,10,1,2,3):
            idx=list(range(a+j*16,a+(j+1)*16)) if j!=3 else list(range(a+48,a+160))+list(range(a+176,a+size))
            control(f'arm{s}.{j}',idx,(s*.201,.023,1.371))
    for j,r in enumerate([range(section['head'])]+section['neck'][:-1]):
        control(f'neck{j}',r,pivot)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Test','ARMATURE').object=rig

def pose(name,reach=0,yaw=0,pitch=0):
    for s in (1,-1):
        q=Quaternion((1,0,0),radians(-reach))@Quaternion((0,1,0),s*radians(27 if reach else 32))
        for j,fraction in [(0,.14),(10,.25),(1,.40),(2,.66),(3,1.)]:
            bone=rig.pose.bones[f'arm{s}.{j}']
            bone.rotation_quaternion=origin.slerp(q,fraction)
            bone.location=Vector((s*(.026 if reach else .002),-.025 if reach else 0,-.003))*fraction
    for j,f in enumerate([1.,.78,.52,.245,.04]):
        bone=rig.pose.bones[f'neck{j}']
        # Flex around the compressed side of the neck, leaving the opposite side free to extend.
        turn=Quaternion((0,0,1),radians(yaw*f))
        tilt=Quaternion((1,0,0),radians(pitch*f))
        offset=Vector((0,-.055 if pitch>0 else .04,0))
        bone.rotation_quaternion=turn@tilt
        bone.location=turn@(offset-tilt@offset)
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co for p in mesh.vertices])
    tri=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    def part(i):return parts[mesh.loop_triangles[i].polygon_index]
    if hits:
        print(Counter((part(i),part(j)) for i,j in hits))
        for i,j in hits[:3]:
            print(name,part(i),part(j),*(list(tri[k]) for k in (i,j)),(v[list(tri[i])].mean(0)*1000).round())
    peaks=[v[a:a+48,2].max() for a in (begin,begin+size)]
    width=np.ptp(v[[k for f,name in zip(mesh.polygons,parts) if name=='Sleeve' for k in f.vertices],0])
    result=dict(cloth_width_mm=round(float(width)*1000,4),forward_deg=reach,yaw_deg=yaw,pitch_deg=pitch,intersections=len(hits),
                deltoid_difference_mm=round(abs(float(peaks[1]-peaks[0]))*1000,5),
                min_area_mm2=min(t.area*1e6 for t in mesh.loop_triangles))
    report[name]=result
    print(name,result,flush=True)

def comparison(standing=False):
    def reference(name,x):
        data=np.load(work/(name+'.npz'))
        v=data['v'].copy()
        v[:,2]-=v[:,2].min()
        item=geometry(name,v,data['tri'],'Tunic')
        bm=bmesh.new()
        bm.from_mesh(item.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        for f in bm.faces:f.smooth=True
        bm.to_mesh(item.data)
        bm.free()
        item.location.x=x
        return item
    woman=reference('pfem',-.78)
    guard=reference('gua',.80)
    view('standing_lineup' if standing else 'lineup',0,(0,0,.941),2.56,720 if preview else 1400,900 if preview else 1750)
    guard.hide_render=woman.hide_render=True
    if standing:return
    reference('pman',-.386)
    ob.location.x=rig.location.x=.386
    view('comparison',0,(0,0,.883),1.913,900 if preview else 1536,740 if preview else 1280)

def trials():
    fixture()
    for yaw in (60,-60):
        for name,pitch in [('up',-35),('down',35),('level',0)]:
            pose(name+str(yaw),yaw=yaw,pitch=pitch)
            if not probe and pitch and yaw>0:
                for side,az in [('throat',20),('nape',187)]:
                    view('neck_'+name+'_'+side,az,(0,-.012,1.544),.44,res)
    for name,reach in [('reach',60),('hang',0)]:
        pose(name,reach)
        if not probe:
            for side,az in [('front',0),('back',180),('side',90)]:
                y=-.245 if reach and az==90 else 0
                view('shoulder_'+name+'_'+side,az,(0,y,1.301),.99 if y else .96,res)
    if not probe:
        comparison()
        (work/'trial.json').write_text(json.dumps(report,indent=2))
