"""Apply the anatomy and tension strokes to the dense MPFB surface before game reduction."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from rig import *
import bpy
import bmesh
import suit

bpy.ops.wm.read_factory_settings(use_empty=True)
data=np.load(W/'cage.npz')
mesh=bpy.data.meshes.new('Continuous skin')
mesh.from_pydata((data['v']*.001).tolist(),[],[list(dict.fromkeys(t)) for t in data['f']])
mesh.update()
bm=bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_contiguous for e in bm.edges)
bm.free()
obj=bpy.data.objects.new('Skin',mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
mats,mi=np.unique(data['mat'],return_inverse=True)
for mat in mats: mesh.materials.append(bpy.data.materials.new(str(mat)))
mesh.polygons.foreach_set('material_index',mi.astype('i4'))
for k,col in zip(names,data['skin'].T):
    group=obj.vertex_groups.new(name=k)
    for i in np.flatnonzero(col>.0001):
        group.add([int(i)],float(col[i]),'REPLACE')

def modifier(name,**settings):
    mod=obj.modifiers.new(name,name)
    for k,v in settings.items(): setattr(mod,k,v)
    bpy.ops.object.modifier_apply(modifier=mod.name)
def save(tag):
    mesh=obj.data
    mesh.calc_loop_triangles()
    v=np.empty((len(mesh.vertices),3),'f4')
    mesh.vertices.foreach_get('co',v.ravel())
    f=np.empty((len(mesh.loop_triangles),3),'i4')
    mesh.loop_triangles.foreach_get('vertices',f.ravel())
    mid=np.empty(len(f),'i4')
    mesh.loop_triangles.foreach_get('material_index',mid)
    # Take the small, pinched triangles off the crown of the deltoid.
    edges=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
    i,j=edges.T
    mask=g(abs(v[:,0])-226,54)*g(v[:,1]-1320,68)
    for _ in range(3 if tag=='low' else 6):
        mean=np.stack([np.bincount(i,col[j])/np.bincount(i) for col in v.T],axis=1)
        v+=.56*mask[:,None]*(mean-v)
    sw=np.zeros((len(v),len(names)),'f4')
    for u in mesh.vertices:
        for b in u.groups:
            if b.group<len(names): sw[u.index,b.group]=b.weight
    sw/=sw.sum(1,keepdims=True)
    assert np.isfinite(sw).all()
    np.savez(W/(tag+'.npz'),v=v*1000,f=f,mat=mats[mid],skin=sw)
    print(tag,len(v),len(f),flush=True)

def g(x,s):return np.exp(-(x/s)**2)
def ramp(a,b,t):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
def detail(fine):
    mesh=obj.data
    v=np.empty((len(mesh.vertices),3),'f4')
    n=np.empty_like(v)
    mesh.vertices.foreach_get('co',v.ravel())
    mesh.vertices.foreach_get('normal',n.ravel())
    v*=1000
    xx,y,z=v.T
    x=abs(xx)
    d=np.zeros(len(v))
    front=ramp(5,60,z)
    back=ramp(-10,-65,z)
    tr=ramp(185,138,x)
    if not fine:
        # Collar, sternum, ribs, trapezius, scapulae, vertebrae.
        d+=tr*front*(7*g(y-1374-.17*x,10)*g(x-69,70)-5*g(x,11)*g(y-1305,87)
            +8*g(x-72,53)*g(y-1303,49)-6*g(y-1243-.001*(x-70)**2,10)*g(x-76,58))
        d+=tr*back*(10*g(x-95,42)*g(y-1310-.27*x,56)-6*g(x,14)*g(y-1280,148)
            +6*g(x-22,15)*g(y-1280,150)-4*g(x-50-.35*(1320-y),10)*g(y-1290,60))
        d+=tr*g(y-1430,56)*(front*(6*g(x-29-.46*(y-1425),10)+3*g(x,13))+back*4*g(x-30,18))
        for i in range(4):
            d+=4*g(y-1150-29*i-.5*(x-110),10)*g(x-122,40)*front
        # Folds of the leather: single strokes that start where it is held (scripts/suit.py). Claude round.
        d+=suit.folds(v[:,:].astype(float)).astype('f4')*ramp(202,186,x*(y>900))
        d+=2.9*g(y-285,142)*g(x-145,14)*front
        d+=4*g(y-701,98)*g(x-116,41)*front
    else:
        d+=tr*front*(1.0*g(y-1363-.17*x,8)*g(x-66,46)-.8*g(x-13-.03*(y-1315),7)*g(y-1315,48))
        d+=back*g(y-1240,148)*g(x,9)*2*np.cos(.23*y)
        d+=g(y-1424,51)*front*(2*g(x-40-.44*(y-1425),5)+1.4*np.sin(.25*y)*g(x,15))
        d+=ramp(90,125,z)*ramp(1450,1510,y)*(
            -1.6*g(x-8-.19*(y-1600),2.6)*g(y-1612,17)+2.5*g(y-1595-.38*x,5)*g(x-27,23)
            -2.1*g(y-1566-.12*x,3.8)*g(x-37,16)+2.1*g(y-1559-.2*x,8)*g(x-46,14)
            -1.7*g(x-21-.7*(1548-y),3)*g(y-1535,17)-1.4*g(y-1471,4)*g(x,27)
            +1.4*g(x-21,8)*g(y-1463,11)-.85*g(y-1631-.16*x-1.6*np.sin(.19*x),2)*g(x,40)
            -.8*g(y-1638-.16*x,2.4)*g(x,36)+1.1*g(y-1534,4)*np.cos(xx*.73)*g(x,41))
    # Arm strokes in local coordinates so the furrows turn around the bent elbow.
    for side,s in SIDES:
        j='B_'+side+'_'
        sh,e,w=[joints[j+k] for k in ('UpperArm','Forearm','Hand')]
        a=unit(e-sh)
        lateral=unit(np.cross(a,Z))*(-s)
        up=np.cross(a,lateral)*s
        t=(v-sh)@a
        u=(v-sh)@lateral
        p=(v-sh)@up
        mask=g(u,88)*g(p,90)*ramp(125,201,xx*s)*ramp(-70,4,t)*ramp(326,246,t)
        if not fine:
            d+=mask*(12*g(t-43,66)*g(u-56,40)+15*g(t-153,57)*g(p-45,26)
                  +10*g(t-136,69)*g(p+53,30)-3*g(t-102+.65*u,20)*g(p-37,32)
                  -6*g(p+6,10)*g(t-165,76)+9*g(t-261,31)*g(p+32,23))
        else:
            d+=mask*(-2*g(t-107+.57*u,11)*g(p-45,32)-4*g(t-89+.6*u,8)*g(p+52,28)
                   +5*g(p-19+.15*(t-130),10)*g(u-41,25)*g(t-155,58)-3*g(t-239,7)*g(p-30,22))
        palm=(xx-w[0])*s
        hand=g(y-899,42)*g(palm-21,16)
        for i in range(4):
            finger=j+'Finger'+str(i+1)
            _,base_y,base_z=joints[finger]
            d+=hand*g(z-4-(1.5-i)*(16+.16*(933-y)),4 if fine else 8)*(2.2 if fine else 3.6)
            # Tendons fan out to raised metacarpal heads and the two distal knuckles.
            strip=g(z-base_z,12)*g(palm-9,19)
            d+=strip*g(y-base_y,10)*(1.6 if fine else 3.7)
            for k in ('1','2'):
                h=joints[finger+k][1]
                if fine:
                    d+=strip*(1.1*g(y-h,5)-1.4*g(y-h-4,2.1)*g(palm+4,10))
                else:
                    d+=strip*(2.3*g(y-h,7)-1.6*g(y-h-16,11))
        pad=g(palm+11,17)
        d+=g(y-900,30)*pad*(g(z-31,20)+g(z+36,17))*(2.1 if fine else 5.2)
        d+=g(y-915,18)*g(palm+21,17)*g(z-37,16)*(1.9 if fine else 3.)
        if fine:
            d-=pad*(1.3*g(y-893+.28*z,2.1)*g(z,36)+1.4*g(z-11-.014*(y-909)**2,3)*g(y-906,24))
        d+=g(y-43,20)*g(z-113,59)*1.8*np.cos((xx*s-173)*.27)
    # Thin the folds toward the floor.
    v+=n*(d*ramp(0,20,y))[:,None]
    v[:,1]=np.maximum(0,v[:,1]-.7*ramp(14,2,v[:,1]))
    mesh.vertices.foreach_set('co',(v*.001).ravel())
    mesh.update()

modifier('SUBSURF',levels=1)
detail(False)
dense=obj.copy()
dense.data=obj.data.copy()
bpy.context.scene.collection.objects.link(dense)
modifier('DECIMATE',ratio=7610/(len(obj.data.polygons)*2),use_collapse_triangulate=True)
# Second pass: triangles from the flat suit, the feet and what hair, cuffs and straps hide. Face, ears, hands, shoulders stay as the first pass left them.
import os
def free_faces(target):
    mesh=obj.data; v=np.empty((len(mesh.vertices),3),'f4'); mesh.vertices.foreach_get('co',v.ravel()); x,y,z=v.T*1000; x=abs(x); w=np.zeros(len(v))
    w=np.maximum(w,.55*(y<1165)*(y>150)*(x<215)); w=np.maximum(w,.42*(y<=150)*(y>60)); w=np.maximum(w,.16*(x>280)*(y>690)*(y<940))                  # suit, feet
    w=np.maximum(w,.9*(y<78)*(z>125)*(y<14)); w=np.maximum(w,.95*(x>205)*(y>975)*(y<1125)*1.)        # soles, forearm in the cuff
    w=np.maximum(w,.95*(x<42)*(((y>1690)&(z<100))|((y>1450)&(z<-62)))*1.); w=np.maximum(w,.4*(x<150)*(y>1165)*(y<1330))
    group=obj.vertex_groups.new(name='Free'); [group.add([int(i)],float(w[i]),'REPLACE') for i in np.flatnonzero(w>0)]
    modifier('DECIMATE',ratio=target/len(mesh.polygons),use_collapse_triangulate=True,vertex_group='Free',vertex_group_factor=.35)
    obj.vertex_groups.remove(obj.vertex_groups['Free'])
free_faces(int(os.environ.get('SKIN_TRIS','6140')))
save('low')
obj=dense
bpy.context.view_layer.objects.active=obj
modifier('SUBSURF',levels=1)
detail(True)
assert len(obj.data.vertices)>50000
save('high')
