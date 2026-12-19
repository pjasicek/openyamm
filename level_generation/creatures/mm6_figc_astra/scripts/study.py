"""Disposable fit tests after saving the unposed master. Nothing here goes into the blend."""
from arms import tips,paths,base,across,normal,h
from render import *
from grip import targets,clearance,unit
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
        for k,(row,c,_,_) in enumerate(targets((rest*signs[s]-base[:])@basis,paths[5*s:],11.5)):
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
        if (dist<0).any():print("shaft",local_pos[t[dist<0]].round(1))
        if cross and not s:
            for a,b in cross[:4]:print('trial',local_pos[t[[a,b]]].round(1))
    if 'pose' in args:
        np.savez(work/'grasp.npz',v=v,faces=tri,base=base[:],basis=basis,
                 digits=np.array([np.array(r[-10:]) for r in paths]),signs=signs)
    return v,report

def study():
    if 'open' in args or 'full' in args:
        for i in range(2):
            if str(1-i) in args:continue
            for name,d in [('back',(0,1,0)),('palm',(0,-1,0)),('side',(-1,0,0))]:
                closeup(i,'open_'+name,(-5,-9,89),.226,d)
    arm=fixture()
    v,result=solve(arm,11.5)
    shaped=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tri=np.array([tuple(f.vertices) for f in shaped.loop_triangles if parts[f.polygon_index] in ('Hand','Nail')])
    test(v,result,tri)
    if set(args)&{'stand','pose','full'}:
        ob.modifiers.clear()
        result['standing']=standing(v)
    if 'batch' in args and 'stand' not in args:return
    (work/'trial.json').write_text(json.dumps(result,indent=2))


refs=np.load(work/'reference.npz')
def test(v,result,triangles):
    for s,name in enumerate(('Shield','Axe')):
        t=refs[name+'_f']
        if s:
            # +Z runs through the grip, the double bit lies almost along local X.
            R=np.array(Matrix.Rotation(radians(90),3,'X')@Matrix.Rotation(radians(47),3,'Z'))
            z=np.array([0,0,-1])
        else:
            R=np.array(Matrix.Rotation(radians(22.375),3,'Z'))
            z=np.array([0,-1.,-.12])
        x=-R@refs[name+'_axis']
        y=unit(np.cross(z,x))*signs[s][0]
        z=np.cross(x,y)*signs[s][0]
        frame=np.array([x,y,z]).T
        p=(refs[name]-refs[name+'_origin'])@R.T@frame+[0 if s else 12,-26.24 if s else -24.98,94.]
        local_pos=(v*signs[s]-base[:])@basis
        tri=triangles[np.abs(local_pos[triangles[:,0],0])<130]
        prop=BVHTree.FromPolygons(p,t,all_triangles=True)
        hand=BVHTree.FromPolygons(local_pos,tri,all_triangles=True)
        hits=hand.overlap(prop)
        palm=tri[~np.isin(tri,[k for path in paths for r in path[1:] for k in r]).any(1)]
        palm_tree=BVHTree.FromPolygons(local_pos,palm,all_triangles=True)
        touch=next((gap for gap in np.arange(0,4,.02)
                    if palm_tree.overlap(BVHTree.FromPolygons(p+[0,gap,0],t,all_triangles=True))),None)
        print(name,len(hits),'palm contact within',touch)
        result[sides[s]].update(prop=name,actual_hits=len(hits),palm_upper_bound_mm=touch)
        if ('grip' in args or 'full' in args) and str(1-s) not in args:
            # Show just the handle and its supports in the closeup. Collision always uses the complete prop.
            show=t if s else t[(p@frame.T)[t,1].min(1)>-125]
            prop_obj=geometry(name,(p@basis.T+base[:])*signs[s]/1000,show,'Trim')
            if 'revised' not in args:closeup(s,'fist_thumb',(0,-27,80),.18,(-.63,-1,-.38))
            closeup(s,'fist_knuckles',(0,-26,79),.185,(-.48,.9,.35))
            if 'revised' not in args:closeup(s,'fist_side',(0,-27,80),.18,(.78,-.63,-.25))
            prop_obj.hide_render=True
        if set(args)&{'stand','pose','full'}:np.savez(work/(name+'.npz'),frame=frame,local=p)

def standing(v):
    from arms import regions,elbow,wrists
    # Hold the gripped hand and prop rigidly together. Distribute the elbow turn over the mail.
    props=[]
    report={}
    for s,name in enumerate(('Shield','Axe')):
        data=np.load(work/(name+'.npz'))
        tilt=Matrix.Rotation(radians(-3 if not s else -11),3,'X')
        yaw=Matrix.Rotation(radians(-7 if not s else -16),3,'Z')
        frame=np.array(yaw@tilt)@data['frame']
        joint=np.array([296,-55,1141] if not s else [-284,-12,1129])
        wrist=np.array([300,-288,1088] if not s else [-310,-64,896])
        q=frame@basis.T
        origin=np.array(elbow)
        # Forearm roll follows the fist. Allow slight wrist flexion.
        bend=Vector(q@(base[:]-origin)).rotation_difference(Vector(wrist-joint))
        lower=np.array(bend.to_matrix())@q
        idx=np.array(regions[s])
        nodes=v[idx]*signs[s]
        low=(nodes-base[:])@lower.T+wrist
        grip=(nodes-base[:])@q.T+wrist
        upper=(nodes-origin)*signs[s]+joint
        # The sleeve head stays under the plate. Make room on the inside of the elbow.
        for j in range(8):
            r=slice(12*j,12*(j+1))
            amount=[0,.02,.08,.28,.49,.73,.92,1][j]
            delta=upper[r]-nodes[r]*signs[s]
            delta[:,0]*=np.clip((nodes[r,0]-144)/100,.10,1) if j<5 else 1
            high=nodes[r]*signs[s]+delta*amount
            mix=[0,0,0,.03,.19,.4,.7,1][j]
            low[r]=high*(1-mix)+low[r]*mix
        # The fastening vertices follow the bracer. They precede the wrist loop.
        first=regions[s].index(wrists[s])
        low[first:]=grip[first:]
        v[idx]=low
        p=data['local']@frame.T+wrist
        props.append((name,p,refs[name+'_f']))
        report[name+'_wrist_mm']=wrist.tolist()
    for a,pos in zip(ob.data.vertices,v):a.co=Vector(pos)/1000
    me=ob.data
    me.update()
    me.calc_loop_triangles()
    tri=[tuple(t.vertices) for t in me.loop_triangles]
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    hits=[(a,b) for a,b in tree.overlap(tree) if a<b and set(tri[a]).isdisjoint(tri[b])]
    def tag(a):return parts[me.loop_triangles[a].polygon_index]
    report['self_hits']=len(hits)
    if hits:
        print(Counter((tag(a),tag(b)) for a,b in hits))
        for a,b in hits[:3]:print(tag(a),v[list(tri[a])].mean(0),tag(b),v[list(tri[b])].mean(0))
    gear=[]
    for name,p,t in props:
        prop=BVHTree.FromPolygons(p,t,all_triangles=True)
        hits=tree.overlap(prop)
        report[name+'_hits']=len(hits)
        report[name+'_bounds_mm']=[p.min(0).tolist(),p.max(0).tolist()]
        if hits:print(name,Counter(tag(a) for a,b in hits))
        gear.append(geometry(name,p/1000,t,'Steel'))
    print('Standing',report,flush=True)
    if 'pose' in args:return report
    def shot(name):
        view(name,0,(0,0,.95),1.98,1050 if preview else 1536,700 if preview else 1024)
    shot('standing')
    ob.hide_render=True
    for o in gear:o.hide_render=True
    if "single" in args:return report
    for actor in ('gua','pfem','figc'):
        floor=np.array([0,0,refs[actor][:,2].min()])
        keys=[actor]+(['Axe','Shield'] if actor=='figc' else [])
        items=[]
        for key in keys:
            p=refs[key if key==actor else key+'_old']-floor
            items.append(geometry(key,p/1000,refs[key+'_f'],'Steel' if key!=actor else 'Tabard'))
        shot(actor)
        for o in items:o.hide_render=True
    return report
