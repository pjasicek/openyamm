"""Temporary section armature. No trial joints, clothing controls or poses are saved to the master."""
from render import *
import study,json
from flex import flex,ringframes
guides={}
from mathutils import Quaternion,Matrix
from mathutils.bvhtree import BVHTree

section=json.loads((work/'sections.json').read_text())
begin=section['arms']
size=(len(ob.data.vertices)-begin)//2
probe='probe' in args
res=480 if preview else 850
rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
sc.collection.objects.link(rig)
report={}
rest=study.rest
offsets=np.cumsum([0]+[12]*11+[16]*4)
controls={}
def centre(indices):
    return Vector(rest[indices].mean(0))
def control(name,indices,p):
    b=rig.data.edit_bones.new(name)
    b.head=p/1000
    b.tail=b.head+Vector((0,.012,0))
    ob.vertex_groups.new(name=name).add(list(indices),1.,'REPLACE')
    controls[name]=p

def fixture():
    # Finger curl is evaluated first, independently of forearm orientation.
    hand=study.fixture()
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for s in (1,-1):
        a=begin+(size if s<0 else 0)
        for j in range(15):
            idx=list(range(a+offsets[j],a+offsets[j+1]))
            control(f'arm{s}.{j}',idx,centre(idx))
        control(f'hand{s}',range(a+offsets[-1],a+size),Vector((s*study.base.x,*study.base[1:])))
        for j,row in enumerate(section['cape']):
            for k,i in enumerate(row):
                if rest[i,0]*s>10 and j>=2:
                    control(f'cape{i}',[i],Vector(rest[i]))
        for i in section['armholes'][int(s<0)]:
            control(f'hole{i}',[i],Vector(rest[i]))
    control('neck0',range(section['head']),Vector((0,-15,1570)))
    for row in section['neck'][:-1]:
        for i in row:control(f'n{i}',[i],Vector(rest[i]))
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Test','ARMATURE').object=rig
    return hand

def transform(key,target,q=None):
    bone=rig.pose.bones[key]
    bone.location=(target-controls[key])/1000
    if q is not None:bone.rotation_quaternion=q

def aim(axis,d):
    across=Vector(axis).normalized()
    normal=Vector(d).cross(across).normalized()
    forward=across.cross(normal)
    return Matrix((across,normal,forward)).transposed()

def limbs(s,pose):
    raised=pose=='lift'
    carry=pose=='carry' and s<0
    def mirror(v):return Vector((s*v[0],v[1],v[2]))
    if raised:
        elbow=Vector((343 if s<0 else 369,-248,1417))
        if s<0:
            grip=Vector((288,-394,1725))
            frame=aim((-.99,0,.142),(.14,-.61,1))
            wrist=grip-frame@Vector((0,-34.06,94))
        else:
            wrist=Vector((189,-315,1683))
            frame=aim((.82,.14,.55),(-.55,-.24,.82))
    elif carry:
        elbow=Vector((376,11,1165))
        frame=aim((0,0,-1),(.387,-1,0))
        grip=Vector((510,-320,1165))
        wrist=grip-frame@Vector((0,-34.06,94))
    else:
        elbow=Vector((265,19,1150))
        wrist=Vector((297,-38,897))
        d=(wrist-elbow).normalized()
        frame=aim((.01,1,-.28),d)
    hand=frame@Matrix(study.basis).transposed()
    reflection=Matrix.Diagonal((s,1,1))
    transform(f'hand{s}',mirror(wrist),(reflection@hand@reflection).to_quaternion())
    if carry or (raised and s<0):
        pole.hide_render=False
        pole.location=mirror(grip)/1000
        pole.rotation_mode='QUATERNION'
        pole.rotation_quaternion=mirror(-frame.col[0]).to_track_quat('Z','Y')
    upper=elbow-Vector((207,10,1410))
    fore=wrist-elbow
    arm=Vector((.56,0,-.83)).rotation_difference(upper)
    start=begin+(size if s<0 else 0)
    f=ringframes(rest[start:start+196])
    p=np.array([controls[f'arm{s}.{j}'] for j in range(15)]+[mirror(wrist)])
    r=np.tile(np.eye(3),(16,1,1))
    c=mirror(Vector(p[0]))
    top=c.lerp(elbow+arm@(c-Vector((320,30,1181))),.42)
    top+=Vector((-3,-7,-8) if carry else (13,0,-14))
    if raised:top=Vector((317,-83,1347))
    p[0]=mirror(top)
    q=Quaternion().slerp(arm,.77 if raised else .42)
    r[0]=reflection@q.to_matrix()@reflection
    p[4]=mirror(elbow)
    if raised:
        p[4]=mirror(Vector((326.243,-228.298,1426.212) if s<0 else (346.999,-225.897,1426.063)))
    if carry:p[4]=mirror(Vector((366.77,1.968,1182.579)))
    r[12:]=reflection@hand@reflection
    for j in range(12,15):
        p[j]=p[15]+r[j]@(p[j]-mirror(study.base))
    guides[s]=p[4].copy()
    roll=flex(p,r,f,s)
    print(pose,s,'swivel',round(np.degrees(roll),2))
    for j in range(15):
        transform(f'arm{s}.{j}',Vector(p[j]),Matrix(r[j]).to_quaternion())
    for i in section['armholes'][int(s<0)]:
        key=f'hole{i}'
        p=mirror(controls[key])
        transform(key,mirror(p))
    for j,row in enumerate(section['cape']):
        if j<2:continue
        for i in row:
            if rest[i,0]*s<=10:continue
            key=f'cape{i}'
            p=mirror(controls[key])
            f=[0,0,0,.78,.48,.065,.14,.33,.52,.72,.91,1,1][j]
            u=np.clip((p.x-95)/190,0,1)
            if raised:
                fp=f
                shoulder=np.clip((p.x-83)/165,0,1)
                wave=exp(-((p.y+10)/152)**2)
                p.z+=shoulder*(142*fp**1.05)*(.46+.54*wave)
                p.y-=shoulder*wave*61*fp
                p.x+=u*14*fp
                if j==12:p.z-=6*shoulder
            else:
                p.x-=u*f*(4 if carry else 12)
                p.z-=f*u*(4 if carry else 7)
            transform(key,mirror(p))
    cap=section['armholes'][int(s<0)]
    for r,j in enumerate((12,14,16,None,None,None,None,None,None,None,None,6,8,10)):
        if j is None:continue
        i=cap[r]
        k=section['cape'][-1][j*s]
        # Fit the deltoid below the inner rim with room for the skin to slide.
        hem=controls[f'cape{k}']+rig.pose.bones[f'cape{k}'].location*1000
        delta=controls[f'hole{i}']-controls[f'cape{k}']
        transform(f'hole{i}',hem+delta.normalized()*4.6)
    return float(np.degrees(fore.angle(frame.col[2])))

def inspect(name):
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co for p in mesh.vertices])
    tri=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    def part(i):return parts[mesh.loop_triangles[i].polygon_index]
    sh=0
    if not pole.hide_render:
        pts=[pole.matrix_world@p.co for p in pole.data.vertices]
        shaft=BVHTree.FromPolygons(pts,[tuple(t.vertices) for t in pole.data.loop_triangles],all_triangles=True)
        other=tree.overlap(shaft)
        sh=len(other)
        if sh:print('staff',Counter(part(i) for i,j in other),np.mean([v[list(tri[k])].mean(0) for k,_ in other],0))
    if hits:
        print(Counter((part(i),part(j)) for i,j in hits))
        for i,j in { (part(i),part(j)):(i,j) for i,j in hits }.values():
            print(name,part(i),part(j),*(list(tri[k]) for k in (i,j)),(v[list(tri[i])].mean(0)*1000).round())
    if name in ('hang','carry','lift'):
        mats=np.array([rig.pose.bones[f'arm{s}.{j}'].matrix for s in (1,-1) for j in range(15)]+
                      [rig.pose.bones[f'hand{s}'].matrix for s in (1,-1)])
        np.savez(work/(name+'.npz'),v=v,mats=mats,elbow=[guides[1],guides[-1]],pole=np.array(pole.matrix_world))
    result=dict(intersections=len(hits),staff_hits=sh,min_area_mm2=min(t.area*1e6 for t in mesh.loop_triangles))
    if name=='lift':
        fingers={i for j,t in enumerate(tri) if part(j) in ('Hand','Nail') and v[t[0],0]>0 for i in t}
        result['guiding_hand_mm']=1000*min(shaft.find_nearest(v[i])[3] for i in fingers)
    report[name]=result
    print(name,result,flush=True)

def lineup():
    group=[]
    for name,x in [('pfem',-1.865),('gua',-.96),('pman',.83),('pmn2',1.67)]:
        data=np.load(work/(name+'.npz'))
        v=data['v']
        v[:,0]+=x
        obj=study.geometry(name,v,data['tri'],'Mantle')
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000004)
        for f in bm.faces:f.smooth=True
        bm.to_mesh(obj.data)
        bm.free()
        group.append(obj)
    view('lineup',0,(-.104,0,.933),4.61,978,2220)
    for o in group:o.hide_render=True

def trials():
    hand=fixture()
    if 'arms' not in args:
        for yaw in (60,-60,0):
            for name,pitch in [('up',-35),('down',35),('level',0)]:
                if not pitch and not yaw:continue
                bone=rig.pose.bones['neck0']
                turn=Quaternion((0,0,1),radians(yaw))
                tilt=Quaternion((1,0,0),radians(pitch))
                offset=Vector((0,-.074 if pitch>0 else .058,0))
                bone.rotation_quaternion=turn@tilt
                bone.location=turn@(offset-tilt@offset)+Vector((0,0,.027 if pitch>0 else .004))
                for j,row in enumerate(section['neck'][:-1]):
                    t=[.82,.625,.38][j]
                    for u,i in enumerate(row):
                        p=Vector(.5*rest[i]+.25*(rest[row[u-1]]+rest[row[(u+1)%32]]))-controls['neck0']
                        q=Quaternion((0,0,1),radians(yaw*t))@Quaternion((1,0,0),radians(pitch*t))
                        r=q@p+bone.location*1000*t
                        r.x*=.91
                        r.y*=.91
                        r.z+=3*cos(u*pi/16)**2
                        transform(f'n{i}',r+controls['neck0'])
                key=name+str(yaw)
                inspect(key)
                if not probe and yaw and pitch:
                    for side,az in [('throat',20),('nape',187)]:
                        view('neck_'+key+'_'+side,az,(0,-.012,1.609),.64,res)
        for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
    if 'neck' not in args:
        for name in ['hang','carry','lift']:
            if name=='carry':
                ob.modifiers['Test'].show_viewport=False
                study.solve(hand,19)
                ob.modifiers['Test'].show_viewport=True
                for bone in hand.pose.bones:
                    if bone.name.startswith('0.'):bone.matrix_basis=Matrix.Identity(4)
            angles=[limbs(s,name) for s in (1,-1)]
            inspect(name)
            report[name]['wrist_bend_deg']=angles
            if not probe:
                for side,az in [('front',0),('back',180),('side',-90)]:
                    view('shoulder_'+name+'_'+side,az,(0,-.11,1.394),1.11,res)
                if name=='lift':
                    view('lift_staff',0,(.035,0,1.43),1.96,752,1420)
                if name=='carry':
                    view('standing',0,(0,0,.90),1.96,1100,720)
                    lineup()
    (work/'trial.json').write_text(json.dumps(report,indent=2))
