"""Disposable fit tests after saving the unposed master. Nothing here goes into the blend."""
from arms import tips,paths,base,across,normal,h,scale
from render import *
from grip import targets,clearance
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import json

sides=['left','right']
basis=np.array([across,normal,h]).T
signs=[np.ones(3),np.array([-1,1,1])]
rest=np.array([v.co*1000 for v in ob.data.vertices])
local=(rest-base[:])@basis/scale
radius=13.8/scale
def world(side,p):
    return Vector((np.array(p)*scale@basis.T+base[:])*signs[side]/1000)

def closeup(i,name,centre,span,d,up=(0,0,-1)):
    def axis(q):return Vector((basis@q)*signs[i]).normalized()
    view(name+'_'+sides[i],0,world(i,centre),span,372 if preview else 540,axes=(axis(d),axis(up)))

def geometry(name,v,f,material):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.materials.append(bpy.data.materials[material])
    me.update()
    item=bpy.data.objects.new(name,me)
    sc.collection.objects.link(item)
    return item

def place(i):
    axis=Vector((-basis[:,0])*signs[i])
    pole.rotation_mode='QUATERNION'
    pole.rotation_quaternion=axis.to_track_quat('Z','Y')
    pole.location=world(i,(0,-radius-15.06,94))
    pole.hide_render=False
    bpy.context.view_layer.update()
    return pole

def fixture():
    # A row of section controls per finger so that the shape of the flexed pads can be judged
    # independently of the final skinning method. The controls also compress finger pads at contact.
    arm=bpy.data.armatures.new('Grip test')
    obj=bpy.data.objects.new('Test',arm)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for s in range(2):
        for k,(row,c,_,_) in enumerate(targets((rest*signs[s]-base[:])@basis/scale,paths[5*s:],radius)):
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
        for k,(row,_,dst,R) in enumerate(targets(local if not s else (rest*signs[s]-base[:])@basis/scale,paths[5*s:],r)):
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
        local_pos=(v*signs[s]-base[:])@basis/scale
        t=tri[local_pos[tri[:,0],2]>-30]
        t=t[np.abs(local_pos[t[:,0],0])<130]
        tree=BVHTree.FromPolygons(local_pos,t,all_triangles=True)
        cross=[(a,b) for a,b in tree.overlap(tree) if a<b and set(t[a]).isdisjoint(t[b])]
        shaft=place(s)
        pts=np.array([(shaft.matrix_world@p.co)*1000 for p in shaft.data.vertices])
        shaft_bvh=BVHTree.FromPolygons((pts*signs[s]-base[:])@basis/scale,[tuple(a.vertices) for a in shaft.data.loop_triangles],all_triangles=True)
        shaft_hits=len(tree.overlap(shaft_bvh))
        shaft.hide_render=True
        dist=scale*clearance(local_pos,t,r)
        groups=[np.isin(t,p[1:]).any(1) for p in paths[s*5:s*5+5]]
        gap=[round(float(dist[g].min()),4) for g in groups]
        finger=BVHTree.FromPolygons(local_pos,t[groups[1]],all_triangles=True)
        thumb_mm=min(finger.find_nearest(local_pos[j])[3] for j in np.ravel(paths[s*5]))
        gaps=[]
        for j in (1,2,3):
            near=[]
            for a,b in [(j,j+1),(j+1,j)]:
                other=BVHTree.FromPolygons(local_pos,t[groups[b]],all_triangles=True)
                near.extend(other.find_nearest(local_pos[k])[3] for k in np.ravel(paths[s*5+a][2:]))
            gaps.append(round(scale*min(near),4))
        palm=float(dist[~np.any(groups,axis=0)].min())
        # Same 15 degree occupancy statistic as the installed guard, restricted to 35 mm.
        wrap=[]
        for path in paths[s*5:s*5+5]:
            radial=local_pos[np.ravel(path),1:]-[-r-15.06,94.]
            y,z=radial[np.linalg.norm(radial,axis=1)<35].T
            wrap.append(15*len(np.unique(np.degrees(np.arctan2(z,y))//15)))
        assert len(t)==len(tri)//2
        report[sides[s]]=dict(triangles=len(t),wrap_deg=wrap,min_gap_mm=float(dist.min()),palm_mm=palm,thumb_to_index_mm=scale*thumb_mm,digit_mm=gap,adjacent_mm=gaps,
                              staff_triangle_hits=shaft_hits,shaft_hits=int((dist<0).sum()),hand_self_hits=len(cross))
        print(r,sides[s],report[sides[s]],flush=True)
        if cross and not s:
            for a,b in cross[:4]:print('trial',local_pos[t[[a,b]]].round(1))
    return v,report

def study():
    for s in range(2):
        if not args or 'open' in args:
            for name,d in [('back',(0,1,0)),('palm',(0,-1,0)),('side',(-1,0,0)),('little',(1,0,0))]:
                closeup(s,'open_'+name,(-5,-9,89),.226,d)
    if set(args)<=set(['open','full']):return
    arm=fixture()
    trial={}
    v,trial['27.6mm']=solve(arm,radius)
    np.save(work/'closed.npy',v)
    if not args or 'grip' in args:
        for i in range(2):
            shaft=place(i)
            closeup(i,'fist_thumb',(0,-31,79),.185,(-.69,-1,-.04))
            closeup(i,'fist_knuckles',(0,-30,80),.177,(-.62,.45,1),(0,1,0))
            closeup(i,'fist_palm',(0,-30,80),.18,(0,-1,.3))
            closeup(i,'fist_back',(0,-30,80),.18,(.4,1,.04))
            shaft.hide_render=True
    (work/'grip.json').write_text(json.dumps(trial,indent=2))
