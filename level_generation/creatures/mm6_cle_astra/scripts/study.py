"""Disposable fit tests after saving the unposed master. Nothing here goes into the blend."""
from arms import tips,paths,base,across,normal,h
from render import *
from grip import targets,clearance
from mathutils.bvhtree import BVHTree
import json

radius=15.5125*1750/1578
paths=json.loads((work/'rings.json').read_text())
tips.update(dict(json.loads((work/'nails.json').read_text())))
sides=['left','right']
basis=np.array([across,normal,h]).T
signs=[np.ones(3),np.array([-1,1,1])]
rest=np.array([v.co*1000 for v in ob.data.vertices])
local=(rest-base[:])@basis
def world(side,p):
    return Vector((np.array(p)@basis.T+base[:])*signs[side]/1000)

def closeup(i,name,centre,span,d,up=(0,0,-1)):
    def axis(q):return Vector((basis@q)*signs[i]).normalized()
    view(name+'_'+sides[i],0,world(i,centre),span,440 if preview else 560,axes=(axis(d),axis(up)))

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
    v=[world(i,(x,-r-15.06+r*cos(j*tau/n),94+r*sin(j*tau/n))) for x in (-96,96) for j in range(n)]
    f=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
    f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,2*n))])
    if not i:f=[t[::-1] for t in f]
    pole=geometry('Gauge',v,f,'Cuff')
    for p in list(pole.data.polygons)[:n]:p.use_smooth=True
    return pole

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
        for k,(row,c,_,_) in enumerate(targets((rest*signs[s]-base[:])@basis,paths[5*s:],radius)):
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
    # Contact flattens each opposing pad against the next digit. Fit the proximal
    # phalanges between parallel tangent planes, then taper through the curl.
    for s in range(2):
        u=(v*signs[s]-base[:])@basis
        for i,path in enumerate(paths[5*s+1:5*s+5]):
            for j,row in enumerate(path[1:],1):
                x=u[row,0]
                width=[0,22.85,22.4,22,21.7,21.2,20.7,20.1,19.6,19.3,19.2][j]
                bound=(i-2)*width
                a,b=(bound+.38,bound+width-.38)
                if j>=6:
                    a+=max(0,(b-a-np.ptp(x))*.5)
                    b=a+np.ptp(x)
                elif i==0:a=b-np.ptp(x)
                elif i==3:b=a+np.ptp(x)
                ids=row+[k for k,m in tips.items() if m in row]
                u[ids,0]=a+(u[ids,0]-x.min())*(b-a)/np.ptp(x)
        mask=(v[:,0]*signs[s][0]>0)
        v[mask]=(u[mask]@basis.T+base[:])*signs[s]
    tri=tri.copy()
    ob.modifiers.clear()
    for i,p in enumerate(v):ob.data.vertices[i].co=Vector(p)/1000
    ob.data.update()
    report={}
    for s in range(2):
        local_pos=(v*signs[s]-base[:])@basis
        t=tri[v[tri[:,0],0]*signs[s][0]>0]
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
        if cross:
            def digit(i):return next((k for k,g in enumerate(groups) if g[i]),-1)
            splits=Counter((digit(a),digit(b)) for a,b in cross)
            print('CLASH',splits)
            for pair in splits:
                a,b=next((a,b) for a,b in cross if pair==(digit(a),digit(b)))
                print(pair,local_pos[t[[a,b]]].mean(1).round(2).tolist())
    np.save(work/"fists.npy",v)
    return v,report

def isolate():
    # Keep the gauge free of contact shadows from the robe. Work on a disposable evaluated copy.
    mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj=bpy.data.objects.new('Detail',mesh)
    sc.collection.objects.link(obj)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if parts[f.index] not in
                     ('Cuff','Hand','Nail','Binding','Arm') or abs(f.calc_center_median().x)<.21],context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    ob.hide_render=True
    return obj

def study():
    if 'open' in args:detail=isolate()
    for s in range(2):
        if not args or 'open' in args:
            for name,d in [('back',(0,1,0)),('palm',(0,-1,0)),('thumb',(-1,-.12,0)),('little',(1,.1,0))]:
                closeup(s,'open_'+name,(-5,-9,89),.226,d)
    if 'open' in args:
        ob.hide_render=False
        detail.hide_render=True
    if set(args)<=set(['open','full']):return
    arm=fixture()
    trial={}
    v,trial['shaft']=solve(arm,radius)
    if not args or 'grip' in args:
        isolate()
        for i in range(2):
            pole=cylinder(i,radius)
            for name,d in [('back',(0,1,.35)),('palm',(0,-1,.3)),('thumb',(-1,-.57,.32)),('little',(1,-.52,.38))]:
                closeup(i,'fist_'+name,(0,-30,73),.19,d)
            pole.hide_render=True
    (work/'grip.json').write_text(json.dumps(trial,indent=2))
