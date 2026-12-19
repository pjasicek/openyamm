"""Temporary section controls. Evaluate the deformed Blender mesh before photographing each test."""
from render import *
from study import geometry,base,basis,radius,rest
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
import json

section=json.loads((work/'sections.json').read_text())
begin=section['arms']
size=(len(rest)-begin)//2
paired={int(a):b for a,b in section['pairs'].items()}
probe='probe' in args
res=416 if preview else 672
report={}
identity=Quaternion()
staff=None
scale=1578/1750

def attach():
    global staff
    with bpy.data.libraries.load(str(work/'cle_staff_astra.blend')) as (_,dst):
        dst.objects=['Staff']
    staff=dst.objects[0]
    sc.collection.objects.link(staff)
    staff.scale=(1/scale,)*3
    staff.rotation_euler.z=radians(30.363)
    staff.hide_render=True

def evaluate(name,include_staff=False):
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=[p.co.copy() for p in mesh.vertices]
    tri=[tuple(t.vertices) for t in mesh.loop_triangles]
    tags=[parts[t.polygon_index] for t in mesh.loop_triangles]
    if include_staff:
        start=len(v)
        v.extend(staff.matrix_world@p.co for p in staff.data.vertices)
        tri.extend(tuple(k+start for k in t.vertices) for t in staff.data.loop_triangles)
        tags+=['Staff']*(len(tri)-len(tags))
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    if hits:
        by_pair={}
        for i,j in hits:
            by_pair.setdefault((tags[i],tags[j]),[]).append(sum((v[k] for k in tri[i]),Vector())*1000/3)
        for tag,p in by_pair.items():
            print(name,tag,len(p),np.min(p,0).round(),np.max(p,0).round())
    report[name]=dict(intersections=len(hits),min_area_mm2=min(t.area*1e6 for t in mesh.loop_triangles)*scale**2)
    print(name,report[name],flush=True)

def pose(name,yaw=0,pitch=0):
    rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
    sc.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    transforms={}
    def control(ids,rotation=identity,pivot=Vector(),move=Vector()):
        ids=list(ids)
        if not ids:return
        bone=rig.data.edit_bones.new('Trial')
        bone.head=(0,0,0)
        bone.tail=(0,.01,0)
        ob.vertex_groups.new(name=bone.name).add(ids+[paired[k] for k in ids if k in paired],1.,'REPLACE')
        matrix=rotation.to_matrix().to_4x4()
        matrix.translation=(pivot-rotation@pivot+move)/1000
        transforms[bone.name]=matrix
    if yaw:
        pivot=Vector((0,-15,1531))
        for group,f in zip([range(section['head'])]+section['neck'],[1,.88,.62,.31,0]):
            turn=Quaternion((0,0,1),radians(yaw*f))
            tilt=Quaternion((1,0,0),radians(pitch*(1 if f==1 else f*.04)))
            off=Vector((0,-60 if pitch>0 else 83,0)) if f==1 else pivot-Vector((0,-13,1498))
            control(group,turn@tilt,pivot,turn@(off-tilt@off)+turn@Vector((0,-5 if pitch<0 and f==1 else 0,0))+Vector((0,0,12 if pitch and f==1 else 0)))
    if name=='leg':
        pivot=Vector((95,0,851))
        r=Quaternion((1,0,0),radians(-40))
        control([i for i in range(section['leg'][0][0],min(paired)) if rest[i,0]>0],r,pivot)
        for j,row in enumerate(section['panels'][0]):
            for i,k in enumerate(row):
                f=[0,0,.24,.68,.94,1][j]*np.interp(i,[0,3,6,9,10],[.13,.37,1,1,.96])
                # Give the crease over the leading hip room to clear the trouser fold.
                lift=13*np.interp(i,[5,6,7,8,9],[0,.5,1,.6,0]) if j==2 else 0
                control([k],identity.slerp(r,f),pivot,Vector((0,-75*f*(1-f)-lift,-12*f)))
        for j,row in enumerate(section['tongue'][2:]):
            control(row,move=Vector((0,-[0,9,23][j],0)))
    if name=='arm':
        fist=np.load(work/'fists.npy')
        for k in range(begin,begin+size):ob.data.vertices[k].co=Vector(fist[k])/1000
        rows=section['sleeve']
        pivot=Vector((188,1,1331))
        reach=Quaternion((0,1,0),radians(-46))
        # Thumb up. Shaft through the fitted palm centre and planted on the floor.
        h=Vector((.93,-.368,0)).normalized()
        across=Vector((0,0,-1))
        hand=Matrix((across,h.cross(across),h)).transposed()
        grip=Vector((696,-175,1082/scale))
        wrist=grip-hand@Vector((0,-radius-15.06,94))
        q=(hand@Matrix(basis).transposed()).to_quaternion()
        for j,row in enumerate(rows[:10]):
            f=[.16,.47,.77,1.,1.,1.,1.,1.,1.,1.][j]
            t=[0,.01,.04,.14,.31,.52,.71,.88,.97,1][j]
            orientation=identity.slerp(reach,f).slerp(q,t)
            src=Vector(rest[row].mean(0))
            target=pivot+identity.slerp(reach,f)@(src-pivot)
            if j>=2:
                target=Vector([(249,2,1301),(313,-8,1263),(370,-22,1227),(405,-35,1206),
                               (437,-50,1196),(475,-64,1188),(496,-75,1186),wrist-h*88][j-2])
            control(row,orientation,src,target-src)
        control(range(rows[10][0],begin+size),q,base,wrist-base)
        for j,row in enumerate(rows[:3]):
            control([k+size for k in row],Quaternion((0,1,0),radians(-[1,2.4,4][j])),Vector((-188,1,1331)))
        control(range(rows[3][0]+size,len(rest)),Quaternion((0,1,0),radians(-6)),Vector((-188,1,1331)))
        for k in set(sum(section['cape'],[])+section['hem']):
            x,y,z=rest[k]
            f=np.clip((x-135)/105,0,1)*np.clip((z-1220)/115,0,1)
            control([k],identity.slerp(reach,.27*f),pivot,Vector((16*f,6*f,8*f)))
        staff.location=grip/1000
        staff.hide_render=False
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Test','ARMATURE').object=rig
    for b,m in transforms.items():rig.pose.bones[b].matrix=m
    evaluate(name,name=='arm')
    if not probe and ('armonly' not in args or name=='arm') and ('legonly' not in args or name=='leg'):
        if yaw and yaw>0:
            for side,az in [('throat',26),('nape',197)]:
                view('neck_'+name+'_'+side,az,(0,-.015,1.58),.49,res)
        if name=='arm':
            view('standing',9,(.14,0,.91),1.96,832 if preview else 1184,600 if preview else 868)
        if not yaw:
            for side,az in [('front',0),('back',180),('side',90)]:
                centre=(.14,0,1.265) if name=='arm' else (0,-.10,.74)
                view(name+'_'+side,az,centre,1.39 if name=='arm' else 1.27,res)
    ob.modifiers.clear()
    ob.vertex_groups.clear()
    bpy.data.objects.remove(rig,do_unlink=True)
    staff.hide_render=True
    if name=='arm':
        for k in range(begin,begin+size):ob.data.vertices[k].co=Vector(rest[k])/1000

def trials():
    attach()
    for yaw in (60,-60):
        for name,pitch in [('up',-35),('down',35),('level',0)]:
            pose(name+str(yaw),yaw=yaw,pitch=pitch)
    pose('leg')
    pose('arm')
    (work/'trial.json').write_text(json.dumps(report,indent=2))
