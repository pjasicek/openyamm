"""High surface of the same form. Subdivide the fitted MPFB quads and untriangulated cloth patterns."""
import bpy,bmesh,json
import numpy as np
from pathlib import Path
from numpy import exp,sin,cos,pi
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def g(x,centre,width):
    return exp(-((x-centre)/width)**2)
def detail(key,v,n):
    x,y,z=v.T
    a=np.arctan2(x,-y-23)
    d=np.zeros_like(x)
    if key=='Face':
        u=abs(x)
        front=np.clip(-n[:,1]*1.7,0,1)
        d+=front*(1.9*g(u,44,22)*g(z,1573,27)+1.2*g(z,1610+.009*(u-31)**2,4.7)*g(u,35,18)
                  -.41*g(z,1604+.012*(u-30)**2,1.8)*g(u,36,14))
    elif key.endswith('Palm'):
        u=(abs(x)-391)
        b=y+93
        h=884-z
        for center in (-34,-11,12,34):
            d-=1.4*g(b,center,5.6)*g(h,75,7)*np.clip(u/12,0,1)
        d-=.64*g(h,54+.32*b+.012*b*b,1.6)*np.clip(-u/9,0,1)
        d-=.74*g(h,12-.51*b+.015*b*b,1.9)*np.clip(-u/10,0,1)
        d-=.61*(g(h,111-.13*b,1.7)+g(h,136-.19*b,1.4))*g(u,0,16)
    elif key=='Doublet':
        # Folds pull from the armholes, and collect at the low belt. A second shallower set rides the back.
        shoulder=abs(x)+.64*(1347-z)
        d+=g(shoulder,229,68)*g(z,1312,78)*(5.2*sin(.123*shoulder+.008*y)+2.4*sin(.215*shoulder))
        h=z-970-36*(1-cos(a))-17*cos(3*a+.3)
        d+=g(h,50,78)*(1.9*sin(.089*h+.6*sin(3*a))+1.1*sin(.16*h+.8*sin(7*a)))*(.78+.31*sin(3*a))
        d+=g(z,1180,180)*(1.6*sin(13*a+.008*z)+1.4*cos(16*a-.014*z))
        d-=g(abs(a),1.58, .013)*1.7
        s=abs(x)
        el=z-1089-.42*(s-371)+.16*y
        d+=np.clip((s-258)/44,0,1)*(g(el,0,92)*(2.6*sin(.108*el+.018*y+.54*sin(.062*y))+
                       1.8*sin(.17*el-.035*y+.038*s)))
        d+=np.clip((s-258)/44,0,1)*(1.5*sin(.10*y+.018*el)*g(el,0,177))
        d+=np.clip((s-258)/44,0,1)*(g(el,-151,3)*2.1-g(el,-142,4)*2)
    elif key=='Robe':
        d+=g(z,749,123)*(3*sin(16*a+.008*z)+1.7*sin(20*a+.02*z))
        d+=g(z,557,210)*(2.1*sin(17*a-.005*z)+2.1*cos(11*a+.005*z))
        edge=z-11*sin(4*a-.48)-6*cos(7*a)-3*sin(13*a)
        d+=1.65*g(edge,377,3.8)-1.13*g(edge,383,2.7)+1.2*g(edge,302,4.3)
    elif key.endswith('Boot'):
        phase=z-.25*y-.24*abs(x)+5*sin(x*.085)
        d+=g(z,144,61)*(2*sin(.17*phase)+1.1*sin(.27*phase))
        d+=g(y,-126,35)*g(z,65,21)*sin(.28*y+.09*x)*1.4
        d+=g(z,28,2.6)*1.4
    elif key in ('Crop','Cap'):
        d=(.54*sin(86*a+.12*z)+.27*sin(121*a-.077*z)+.47*sin(31*a+.085*z)) if key=='Crop' else 1.33*sin(15*a+.02*z)*g(z,1707,28)
    elif key in ('Belt','Flap','Purse','Tail','Tab1','Tab-1'):
        d+=.84*sin(.12*x+.109*z)+.52*cos(.084*y-.175*z)
    elif key=='Club':
        d+=g(z,343,112)*(1.23*sin(a*12+.038*z)+1.7*sin(6*a-.046*z))
    if key in ('Cap','Doublet','Robe','Collar','Binding') or key.endswith('Sleeve'):
        d+=.16*sin(.91*x+.89*y+.58*z)*sin(1.05*z+.12*y)
    return v+n*d[:,None]
cages=json.loads((P/'work/cages.json').read_text())
fit=json.loads((P/'work/fitted.json').read_text())
bones=list(json.loads((P/'work/mesh.json').read_text())[0])
raw={}
for key,(v,faces) in cages.items():
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata((np.array(v)*.001).tolist(),[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(key,mesh)
    bpy.context.collection.objects.link(obj)
    if key.endswith('Palm'):
        for i,groups in enumerate(fit[key][2]):
            for tag,weight in groups.items():
                group=obj.vertex_groups.get(tag) or obj.vertex_groups.new(name=tag)
                group.add([i],weight,'REPLACE')
    sub=obj.modifiers.new('Sculpt','SUBSURF')
    sub.levels=3 if key in ('Face','Doublet','Robe','Cap','Crop','Club') or key.endswith(('Boot','Sleeve','Palm')) else 2
    deps=bpy.context.evaluated_depsgraph_get()
    m=bpy.data.meshes.new_from_object(obj.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    if key.endswith('Palm'):
        joints=[bones.index(group.name) for group in obj.vertex_groups]
        w=np.zeros((len(m.vertices),len(joints)),np.float32)
        for vert in m.vertices:
            for g0 in vert.groups:
                w[vert.index,g0.group]=g0.weight
        assert np.min(w.sum(1))>.99
        raw[key+'_bones']=joints
        raw[key+'_weights']=w/w.sum(1,keepdims=True)
    obj.modifiers.clear()
    obj.data=m
    bpy.data.meshes.remove(mesh)
    v,n=[np.empty(len(m.vertices)*3,np.float32) for i in range(2)]
    m.vertices.foreach_get('co',v)
    m.vertices.foreach_get('normal',n)
    xyz=detail(key,v.reshape(-1,3)*1000,n.reshape(-1,3))
    assert np.isfinite(xyz).all()
    m.vertices.foreach_set('co',(xyz*.001).astype(np.float32).ravel())
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
    m.update()
    f=np.empty(len(m.loop_triangles)*3,np.int32)
    m.loop_triangles.foreach_get('vertices',f)
    raw[key+'_v']=xyz
    raw[key+'_f']=f.reshape(-1,3)
    print(key,len(xyz),len(f)//3)
assert sum(len(v) for k,v in raw.items() if k.startswith(('Face','R_Palm','L_Palm')) and k.endswith('_v'))>=50000
np.savez(P/'work/sculpt.npz',**raw)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/sculpt.blend'),compress=True)
