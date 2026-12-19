"""Disposable fit tests after saving the unposed master. Nothing here goes into the blend."""
from arms import tips,paths,base,across,normal,h
from render import *
from grip import targets,clearance
from mathutils.bvhtree import BVHTree
import json

sides=['left','right']
basis=np.array([across,normal,h]).T
signs=[np.ones(3),np.array([-1,1,1])]
rest=np.array([v.co*1000 for v in ob.data.vertices])
local=(rest-base[:])@basis
def world(side,p):
    return Vector((np.array(p)@basis.T+base[:])*signs[side]/1000)

def closeup(i,name,centre,span,d,up=(0,0,-1)):
    def axis(q):return Vector((basis@q)*signs[i]).normalized()
    view(name+'_'+sides[i],0,world(i,centre),span,600 if preview else 900,axes=(axis(d),axis(up)))

def geometry(name,v,f,material):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.materials.append(bpy.data.materials[material])
    me.update()
    item=bpy.data.objects.new(name,me)
    sc.collection.objects.link(item)
    return item

def cylinder(i,r):
    n=48
    v=[world(i,(x,-r-15.06+r*cos(j*tau/n),94+r*sin(j*tau/n))) for x in (-185,185) for j in range(n)]
    f=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
    if not i:f=[t[::-1] for t in f]
    return geometry('Gauge',v,f,'Belt')

def fixture():
    # A row of section controls per finger so that the shape of the flexed pads can be judged
    # independently of the final skinning method. The controls only rotate and translate.
    arm=bpy.data.armatures.new('Grip test')
    obj=bpy.data.objects.new('Test',arm)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for s in range(2):
        for k,(row,c,_,_) in enumerate(targets((rest*signs[s]-base[:])@basis,paths[5*s:],19)):
            bone=arm.edit_bones.new(f'{s}.{k}')
            bone.head=world(s,c)
            bone.tail=bone.head+Vector((0,.004,0))
            ob.vertex_groups.new(name=bone.name).add(row+[a for a,b in tips.items() if b in row],1.,'REPLACE')
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Grip','ARMATURE').object=obj
    return obj

def solve(obj,r):
    for s in range(2):
        q=signs[s][:,None]*basis
        for k,(row,_,dst,R) in enumerate(targets(local if not s else (rest*signs[s]-base[:])@basis,paths[5*s:],r)):
            bone=obj.pose.bones[f'{s}.{k}']
            matrix=Matrix(q@R@q.T).to_4x4()
            matrix.translation=world(s,dst)
            bone.matrix=matrix
    bpy.context.view_layer.update()
    result=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([a.co*1000 for a in result.vertices])
    tri=np.array([tuple(t.vertices) for t in result.loop_triangles if parts[t.polygon_index] in ('Hand','Nail')])
    report={}
    for s in range(2):
        local_pos=(v*signs[s]-base[:])@basis
        t=tri[local_pos[tri[:,0],2]>-30]
        t=t[np.abs(local_pos[t[:,0],0])<130]
        tree=BVHTree.FromPolygons(local_pos,t,all_triangles=True)
        cross=[(a,b) for a,b in tree.overlap(tree) if a<b and set(t[a]).isdisjoint(t[b])]
        dist=clearance(local_pos,t,r)
        groups=[np.isin(t,p[1:]).any(1) for p in paths[s*5:s*5+5]]
        gap=[round(float(dist[g].min()),4) for g in groups]
        palm=float(dist[~np.any(groups,axis=0)].min())
        # Same 15 degree occupancy statistic as the installed guard, restricted to 35 mm.
        wrap=[]
        for path in paths[s*5:s*5+5]:
            radial=local_pos[np.ravel(path),1:]-[-r-15.06,94.]
            y,z=radial[np.linalg.norm(radial,axis=1)<35].T
            wrap.append(15*len(np.unique(np.degrees(np.arctan2(z,y))//15)))
        assert len(t)==len(tri)//2
        report[sides[s]]=dict(triangles=len(t),wrap_deg=wrap,min_gap_mm=float(dist.min()),palm_mm=palm,digit_mm=gap,
                              shaft_hits=int((dist<0).sum()),hand_self_hits=len(cross))
        print(r,sides[s],report[sides[s]],flush=True)
        if cross and not s:
            for a,b in cross[:4]:print('trial',local_pos[t[[a,b]]].round(1))
    return v,report

def study():
    for s in range(2):
        if not args or 'open' in args:
            for name,d in [('back',(0,1,0)),('palm',(0,-1,0)),('side',(-1,0,0))]:
                closeup(s,'open_'+name,(-5,-9,89),.226,d)
    if set(args)<=set(['open','full']):return
    arm=fixture()
    trial={}
    v,trial['38mm']=solve(arm,19)
    if not args or 'grip' in args:
        for i in range(2):
            pole=cylinder(i,19.)
            closeup(i,'fist_thumb',(0,-31,79),.185,(-.69,-1,-.04))
            closeup(i,'fist_knuckles',(0,-30,80),.177,(-.62,.45,1),(0,1,0))
            pole.hide_render=True
    r=json.loads((work/'inputs.json').read_text())['shaft_diameter_mm']/2
    v,trial['shaft']=solve(arm,r)
    if not args or 'stand' in args:
        trial['standing']=standing(v,r)
    (work/'trial.json').write_text(json.dumps(trial,indent=2))


def standing(trial,r):
    # A single sculpted arm placement for a scale and carriage check, no keyframes or arm rig.
    v=rest.copy()
    arm_start=len(v)-2*(len(v)-paths[5][0][0]+63+22*16)
    assert abs(rest[arm_start,0]-215)<65
    for s,sgn in enumerate([1,-1]):
        start=arm_start+s*((len(v)-arm_start)//2)
        end=start+(len(v)-arm_start)//2
        shoulder=Vector((sgn*185,21,1442))
        elbow=Vector((sgn*346,62,1215))
        wrist=Vector(base*1)
        wrist.x*=sgn
        dest=Vector((-325,43,1198) if s else (285,41,1174))
        hand=Vector((-355,-181,1022) if s else (301,-50,924))
        upper=(elbow-shoulder).rotation_difference(dest-shoulder)
        lower=(wrist-elbow).rotation_difference(hand-dest)
        grip=Matrix(np.array([[0,0,-1],[-1,0,0],[0,-1,0]]).T@(signs[s][:,None]*basis).T).to_quaternion() if s else lower
        for i in range(start,end):
            j=(i-start)//16
            p=Vector(rest[i])
            if 176<=i-start<208:j=(i-start-176)//16+.5
            elif j>=13:j-=2
            if j<12:
                t=min(1,(j+1)/4)
                if 5<=i-start-j*16<=11:t*=min(1,(j+1)/5)
                rot=upper.slerp(lower,max(0,(j-9)/6))
                target=dest+rot@(p-elbow)
                result=p.lerp(target,t)
            elif j<19:
                t=(j-12)/7
                rot=lower.slerp(grip,t*t)
                centre=elbow.lerp(wrist,t)
                result=dest.lerp(hand,t)+rot@(p-centre)
            else:
                result=hand+grip@(Vector(trial[i] if s else rest[i])-wrist)
            v[i]=result
    ob.modifiers.clear()
    for a,p in zip(ob.data.vertices,v):a.co=p/1000
    ob.data.update()
    refs=np.load(work/'reference.npz')
    up=Vector(refs['axis']).rotation_difference(Vector((0,0,1)))
    pole=(refs['x']-refs['center'])@np.array(up.to_matrix()).T
    # Turn the back spike clear of the shoulder once the shaft stands vertical.
    pole=pole@np.array(Matrix.Rotation(radians(-31),3,'Z')).T
    pole+=np.array([-355+r+15.06,-275,-1000*pole[:,2].min()])/1000
    item=geometry('Halberd',pole,refs['tri'],'Shoe')
    # Compare against the actual asymmetric octagonal shaft, ferrules and entire head.
    tris=[tuple(t.vertices) for t in ob.data.loop_triangles]
    body=BVHTree.FromPolygons([a.co for a in ob.data.vertices],tris,all_triangles=True)
    metal=BVHTree.FromPolygons(pole,refs['tri'],all_triangles=True)
    contact=dict(halberd_hits=len(metal.overlap(body)),butt_m=float(pole[:,2].min()))
    print('Standing',contact,flush=True)
    frame=(24,(-.112,-.05,.94),2.05,960 if preview else 1536,704 if preview else 1024)
    view('standing',*frame)
    ob.hide_render=True
    item.hide_render=True
    old=geometry('Installed',refs['v'],refs['f'],'Hauberk')
    # Reconnect coincident points on the comparison copy so UV splits don't break shading.
    bm=bmesh.new()
    bm.from_mesh(old.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    bm.to_mesh(old.data)
    bm.free()
    for f in old.data.polygons:f.use_smooth=True
    geometry('Installed halberd',refs['x'],refs['tri'],'Shoe')
    view('installed',*frame)
    return contact
