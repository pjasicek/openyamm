"""Close cuts inside the clothing and reduce one piece at a time from the fitted CC0 control skin."""
from __main__ import bpy,bmesh,bones,bone,np,parts,cages,P,json,loft,ring,sin,cos,pi
from mathutils.bvhtree import BVHTree
from mathutils import Vector

fit=json.loads((P/'work/fitted.json').read_text())
for key,(pt,parent) in fit['bones'].items():
    bone(key,pt,parent)
def surface(key,target):
    v,f,weights=fit[key]
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(v,[],f)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    edge=[e for e in bm.edges if e.is_boundary]
    if edge:
        # Project the wrist and collar cuts to a plane inside the garment before closing.
        for e in edge:
            for a in e.verts:
                if key!='Face':a.co.z=1027
                else:a.co.z=1372
        bmesh.ops.holes_fill(bm,edges=edge,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),key
    bm.to_mesh(mesh)
    bm.free()
    cages[key]=([list(p.co) for p in mesh.vertices],[list(poly.vertices) for poly in mesh.polygons])
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(key,mesh)
    bpy.context.collection.objects.link(obj)
    for i,ws in enumerate(weights):
        for k,r in ws.items():
            (obj.vertex_groups.get(k) or obj.vertex_groups.new(name=k)).add([i],r,'REPLACE')
    mod=obj.modifiers.new('Fitted skin','DECIMATE')
    mod.use_collapse_triangulate=True
    count=sum(len(q.vertices)-2 for q in mesh.polygons)
    mod.ratio=min(.9999,target/count)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    z,d=(1398,-1) if key=='Face' else (1006,1)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,
                           plane_co=(0,0,z),plane_no=(0,0,d),clear_outer=True)
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    assert all(v.is_manifold for v in bm.verts),key
    assert all(e.is_manifold for e in bm.edges),key
    bm.to_mesh(mesh)
    bm.free()
    gv=[g.name for g in obj.vertex_groups]
    rows=[]
    for p in mesh.vertices:
        ws=sorted(((gv[g.group],g.weight) for g in p.groups if g.weight>.0001),key=lambda q:-q[1])[:4]
        assert ws
        total=sum(q for k,q in ws)
        rows.append({k:q/total for k,q in ws})
    V=np.array([p.co[:] for p in mesh.vertices])
    F=[list(poly.vertices) for poly in mesh.polygons]
    for poly in mesh.polygons:poly.use_smooth=True
    labels=[]
    for a,b,c in F:
        x,y,z=V[[a,b,c]].mean(0)
        label='Skin'
        if key=='Face':
            if abs(x)<18 and y<-121 and abs(z-1555)<8.6*(1-(x/22)**2):label='Lips'
            if abs(x)<16 and y<-122 and abs(z-1555)<.51:label='Mouth'
        else:
            local=np.array([x,y,z])
            near=[name for name in rows[a] if name.endswith('2') and 'Hand' not in name]
            if near:
                k=near[0]
                dx,dy,dz=local-np.array(bones[k][0])
                if abs(x)>391+4 and abs(dy)<8 and -21<dz<-6: label='Nail'
        labels.append(label)
    for p in mesh.vertices:p.co*=.001
    mesh.update()
    print('Skin',key,len(V),len(F),labels.count('Nail'))
    parts.append((key,V.tolist(),F,labels,rows))
    return V,F

def hand(s,b,wr):
    surface(b+'Palm',1120)
def portrait():
    v,f=surface('Face',2860)
    bvh=BVHTree.FromPolygons(v.tolist(),f)
    for s in (-1,1):
        lab='R' if s<0 else 'L'
        x,y,z=fit[lab+'Eye']
        # One eye, including a slightly convex cornea. Polar axis points towards the viewer.
        rows=[]
        for r in [.045,.16,.19,.35,.40,.48,.84,1.31,1.88,2.52,3.04]:
            rows.append([[x+17.45*sin(r)*cos(a),y-16*cos(r),z+16*sin(r)*sin(a)] for a in np.arange(12)*pi/6])
        loft(lab+'Eye','White',rows,'Head',{0:'Pupil',1:'Pupil',2:'Iris',3:'Iris',4:'Iris'})
        brow=[]
        for t in range(10):
            u=13+t*4.25
            h=z+18.6+3.1*sin(t*pi/10)-t*.28
            pt=bvh.ray_cast(Vector([s*u,-260,h]),Vector([0,1,0]))[0]
            brow.append([[s*u,pt[1]+cos(a)*1.5,h+sin(a)*(1.25+1.7*sin((t+1)*pi/11))] for a in np.arange(4)*pi/2])
        loft(lab+'Brow','Brow',brow,'Head')
    return bvh
