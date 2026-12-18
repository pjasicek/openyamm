"""Disposable section controls. Evaluate the deformed triangles before photographing each test."""
from render import *
from study import geometry
from math import atan2
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
import json,stance

section=json.loads((work/'sections.json').read_text())
begin=section['arms']
size=(len(ob.data.vertices)-begin)//2
pivot=Vector((0,-.018,1.452))
origin=Quaternion()
probe='probe' in args
res=520 if preview else 800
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
        for j in range(len(stance.weights)+1):
            idx=[a+k for k in range(size) if (9 if k>=164 else stance.index(k))==j]
            control(f'arm{s}.{j}',idx,(s*.149,-.003,1.233))
            if j<8:
                control(f'inside{s}.{j}',[],(s*.149,-.003,1.233))
                for k in idx:
                    f=stance.relief(j,k-a)
                    ob.vertex_groups[f'inside{s}.{j}'].add([k],f,'REPLACE')
                    ob.vertex_groups[f'arm{s}.{j}'].add([k],1-f,'REPLACE')
    tail={i for f,t in zip(ob.data.polygons,parts) if t in ('Ponytail','Tail end') for i in f.vertices}
    tail-={i for f,t in zip(ob.data.polygons,parts) if t=='Tie' for i in f.vertices}
    control('tail',tail,pivot)
    for j,r in enumerate([set(range(section['head']))-tail]+section['neck']):
        control(f'neck{j}',r,pivot)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Test','ARMATURE').object=rig

def pose(name,reach=0,yaw=0,pitch=0):
    for s in (1,-1):
        drop=Quaternion((0,1,0),s*radians(32 if reach else stance.drop))
        elbow=sum((p.co for p in ob.data.vertices[begin+116:begin+128]),Vector())/12
        humerus=drop@Vector((s*(elbow.x-.149),elbow.y+.003,elbow.z-1.233))
        flex=radians(-reach)+atan2(-humerus.y,-humerus.z) if reach else 0
        q=Quaternion((1,0,0),flex)@drop
        for j,fraction in enumerate([.10,.24,.46,.74,.92,1.,1.,1.,1.,1.] if reach else (*stance.weights,1.)):
            bone=rig.pose.bones[f'arm{s}.{j}']
            bone.rotation_quaternion=origin.slerp(q,fraction)
            bone.location=Vector((s*(.010 if reach else 0),-.065 if reach else 0,.028 if reach else .008))*fraction
            if not reach:
                dx,dz=stance.settle[min(j,8)]
                bone.location=Vector((s*dx,0,dz))
                if j>=8:
                    # Align the sleeve below the elbow and tip the palm away from the skirt.
                    fore=Quaternion((0,1,0),s*.094)
                    pivot_elbow=Vector((s*.052,-.010,-.174))
                    bone.location+=pivot_elbow-fore@pivot_elbow
                    bone.rotation_quaternion=fore@q
                    if j==9:
                        hand=Quaternion((0,1,0),-s*.203)
                        pivot_wrist=Vector((s*.075,-.056,-.346))
                        bone.location+=pivot_wrist-hand@pivot_wrist
                        bone.rotation_quaternion=hand@fore@q
            if j<8:
                ins=rig.pose.bones[f'inside{s}.{j}']
                ins.rotation_quaternion=bone.rotation_quaternion
                ins.location=bone.location if reach else Vector((s*[.005,.011,.014,.011,.006,-.003,-.006,.001][j],0,.011))
    for j,f in enumerate([1.,.78,.53,.28,.08]):
        bone=rig.pose.bones[f'neck{j}']
        # Flex around the compressed side of the neck, leaving the opposite side free to extend.
        if yaw and not pitch:f=[1,.94,.68,.39,.13][j]
        turn=Quaternion((0,0,1),radians(yaw*f))
        tilt=Quaternion((1,0,0),radians(pitch*f))
        offset=Vector((0,-.055 if pitch>0 else .066,0))
        bone.rotation_quaternion=turn@tilt
        bone.location=turn@(offset-tilt@offset)+Vector((0,0,(.021 if pitch<0 else .014 if yaw else .008 if pitch else 0)*f))
        if pitch<0:bone.location+=turn@Vector((0,.027*f,0))
        if j==0:
            # Release the tuft to hang from the tie instead of driving it through the collar.
            tail=rig.pose.bones['tail']
            root=Vector((0,.059,1.424))-pivot
            tail.rotation_quaternion=turn@Quaternion((1,0,0),radians(-7 if pitch<0 else 21 if yaw and not pitch else pitch*.56))
            tail.location=bone.location+bone.rotation_quaternion@root-tail.rotation_quaternion@root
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
    if name in ('hang','reach'):
        if name=="hang":
            result["widths"]=stance.widths(v,np.array(tri),[part(i) for i in range(len(tri))])
            start,elbow,wrist=[v[begin+i:begin+i+n].mean(0) for i,n in ((48,16),(116,12),(176,12))]
            def slope(d):return np.degrees(np.arctan2(d[:2],-d[2]))
            result["arm_angles_deg"]=np.abs(slope(elbow-start)-slope(wrist-elbow)).tolist()
            result["outward_deg"]=float(slope(wrist-start)[0])
            assert result["arm_angles_deg"][0]<=5 and 6<=result["outward_deg"]<=9,result
        skirt=BVHTree.FromPolygons(v,[tuple(t.vertices) for t in mesh.loop_triangles
                                  if parts[t.polygon_index] in ('Skirt','Sash','Apron')],all_triangles=True)
        for tag in ('Sleeve','Hand'):
            result[tag.lower()+'_clearance_mm']=min(skirt.find_nearest(v[k])[3]*1000
                for f,t in zip(mesh.polygons,parts) if t==tag for k in f.vertices)
        elbow=v[begin+116:begin+128].mean(0)
        axis=elbow-np.array([.149+(.010 if reach else 0),-.003-(.065 if reach else 0),1.233+(.028 if reach else .008)])
        result['measured_flex_deg']=float(np.degrees(atan2(-axis[1],-axis[2])))
    else:
        support=BVHTree.FromPolygons(v,[tuple(t.vertices) for t in mesh.loop_triangles
                    if parts[t.polygon_index] in ('Neck','Collar','Collar edge','Blouse','Bodice','Sleeve')],all_triangles=True)
        result['min_tail_clearance_mm']=min(support.find_nearest(v[k])[3]*1000 for f,t in zip(mesh.polygons,parts)
                                          if t in ('Ponytail','Tie','Tail end') for k in f.vertices)
    report[name]=result
    print(name,result,flush=True)

def comparison(standing=False):
    def reference(name,x):
        data=np.load(work/(name+'.npz'))
        v=data['v'].copy()
        v[:,2]-=v[:,2].min()
        item=geometry(name,v,data['tri'],'Blouse')
        bm=bmesh.new()
        bm.from_mesh(item.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        for f in bm.faces:f.smooth=True
        bm.to_mesh(item.data)
        bm.free()
        item.location.x=x
        return item
    # Camera scale in metres. Shift the imported figures by their game-units-per-metre ratios.
    figures={}
    for name,x,scale in [('pfem',-1.30,106.6034),('pman',.43,101.19956),('gua',1.22,107.27)]:
        item=figures[name]=reference(name,x)
        item.scale=(scale/105.6564,)*3
    if standing:
        ob.parent.location.x=-.398
        view('standing_lineup',0,(0,0,.987),3.58,1120,1880)
        ob.parent.location.x=0.
        for item in figures.values():item.hide_render=True
        return
    ob.location.x=rig.location.x=-.398
    view('lineup',0,(0,0,.987),3.58,1050,1790)
    for item in figures.values():item.hide_render=True
    reference('fmp',-.425)
    ob.location.x=rig.location.x=.425
    view('comparison',0,(0,0,.839),1.81,1200,1200)

def layer():
    # A 410 mm thigh swings forward beneath the skirt. The knee displaces the
    # cloth over a broad patch, with paired apron rows following the same motion.
    mesh=ob.data
    original=np.array([p.co for p in mesh.vertices])
    grid=np.array(section['skirt'])
    front=np.array(section['apron'])
    back=np.array(section['reverse'])
    tri=np.array([t.vertices[:] for t in mesh.loop_triangles])
    tags=np.array([parts[t.polygon_index] for t in mesh.loop_triangles])
    report['layers']={}
    for angle in (0,10,20,30):
        a=radians(angle)
        knee=Vector((-.093,-.410*sin(a),.894-.410*cos(a)))
        v=original.copy()
        for r,row in enumerate(grid):
            for j,k in enumerate(row):
                x,y,z=original[k]
                if r==0 or y>=0:continue
                push=max(0,.068-knee.y-.181)*exp(-((x-knee.x)/.158)**2-((z-knee.z)/.264)**2)
                motion=np.array([0,-push,.23*push])
                v[k]+=motion
                if r<len(front) and 20<=j<=28:
                    v[front[r,j-20]]+=motion
                    v[back[r,j-20]]+=motion
        skirt=BVHTree.FromPolygons(v,tri[tags=='Skirt'],all_triangles=True)
        def signed(index):
            p=Vector(v[index])
            pt,n,_,dist=skirt.find_nearest(p)
            return 1000*dist*(1 if (p-pt).dot(n)>0 else -1)
        gap=[signed(k) for k in back.flat]
        outer=[signed(k) for k in front.flat]
        tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
        hit=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
        # Distance from a tapered 65 to 54 mm radius thigh to the front of the skirt.
        hip=Vector((-.093,0,.894))
        clearance=min(1000*skirt.find_nearest(hip.lerp(knee,t))[3]-(65-11*t) for t in np.linspace(0,1,65))
        result=dict(thigh_clearance_mm=clearance,knee_mm=list(knee*1000),inner_gap_mm=[min(gap),max(gap)],outer_gap_mm=[min(outer),max(outer)],
                    samples=len(gap)+len(outer),crossings=len(hit),
                    max_displacement_mm=float(np.linalg.norm(v-original,axis=1).max()*1000))
        report['layers'][angle]=result
        print('layer',angle,result,flush=True)
        if not probe and angle in (0,30):
            for vertex,co in zip(mesh.vertices,v):vertex.co=co
            mesh.update()
            for az,side in [(-35,'front'),(-88,'side')]:
                view(f'layer_{angle}_{side}',az,(0,-.074,.678),.94,res)
    for vertex,co in zip(mesh.vertices,original):vertex.co=co
    mesh.update()

def trials():
    layer()
    fixture()
    for yaw in (60,-60,0):
        for name,pitch in [('up',-35),('down',35),('level',0)]:
            pose(name+str(yaw),yaw=yaw,pitch=pitch)
            if not probe and pitch and yaw>0:
                for side,az in [('throat',20),('nape',187)]:
                    view('neck_'+name+'_'+side,az,(0,-.012,1.475),.51,res)
    for name,reach in [('reach',60),('hang',0)]:
        pose(name,reach)
        if not probe:
            for side,az in [('front',0),('back',180),('side',90)]:
                y=-.245 if reach and az==90 else 0
                z,span=(1.301,.99 if y else .86) if reach else (1.145,1.14)
                view('shoulder_'+name+'_'+side,az,(0,y,z),span,res)
    if not probe:
        comparison()
        (work/'trial.json').write_text(json.dumps(report,indent=2))
