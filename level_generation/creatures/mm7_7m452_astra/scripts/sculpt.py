"""Blender sculpt of the bare upper body. Keep the welded shoulders, eyelid and lip margins."""
import bpy,bmesh,json
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P/'work/cage.blend'))
bpy.context.preferences.filepaths.save_version=0
o=bpy.data.objects['Body']
bpy.context.view_layer.objects.active=o
J=json.loads((P/'work/joints.json').read_text())
bm=bmesh.new()
bm.from_mesh(o.data)
def remove(f):
    x,y,z=f.calc_center_median()
    x=abs(x)
    return z<1.175 and x<.235 or x>.546 or z<.918
bmesh.ops.delete(bm,geom=[f for f in bm.faces if remove(f)],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(o.data)
bm.free()
m=o.data
v=np.array([p.co[:] for p in m.vertices])
x,y,z=abs(v[:,0]),v[:,1],v[:,2]
def S(a,b,X):
    t=np.clip((X-a)/(b-a),0,1)
    return t*t*(3-2*t)
a=S(.20,.29,x)*S(1.34,1.16,z)
v[:,0]*=1.145+.035*a
v[:,1]*=1.035
v[:,2]=1.345+1.15*(z-1.301)-a*.013
x,y,z=abs(v[:,0]),v[:,1],v[:,2]
# Bring the temples in. Tuck the old ear into the cranium below the separate pinna.
g=lambda x,w:np.exp(-(x/w)**2)
x,y,z=abs(v[:,0]),v[:,1].copy(),v[:,2].copy()
face=S(1.43,1.49,z)*S(-.058,-.126,y)
brow=g(z-1.641,.023)*face
ear=S(.077,.098,x)*S(-.117,-.063,y)*S(.045,-.012,y)*S(1.51,1.57,z)
v[:,0]=np.sign(v[:,0])*(x-.25*np.maximum(0,x-.041)*S(1.51,1.585,z)-.009*ear
                      +.009*face*g(z-1.489,.045)*S(0,.037,x)
                      +.009*face*g(z-1.532,.024)*g(x-.023,.019))
v[:,1]+=(-.014*g(z-1.530,.048)-.019*g(z-1.479,.046)+.013*g(z-1.57,.026)*g(x,.025)
          -.004*g(z-1.522,.008)-.003*g(z-1.54,.009))*face+.007*brow
v[:,2]+=brow*(-.019+.35*x)+face*(.004*g(z-1.535,.016)*S(.015,.038,x)
                              +.005*g(z-1.56,.017)*g(x,.022))
v[:,2]=np.where(z>1.635,1.635+(v[:,2]-1.635)*.74,v[:,2])
# Trapezius, sternomastoids and the broad clavicular insertion.
x,y,z=abs(v[:,0]),v[:,1].copy(),v[:,2].copy()
neck=S(1.345,1.415,z)*S(1.52,1.446,z)*S(.171,.068,x)
v[:,0]*=1+.205*neck
v[:,1]+=(y+.035)*neck*.35*S(-.143,-.09,y)-.012*g(x-.018-.5*(z-1.37),.012)*S(-.042,-.067,y)*g(z-1.421,.068)
v[:,2]+=.019*g(z-1.412,.04)*g(x-.085,.066)
# A separate bulge on each side of the humerus. Leave the elbow point exposed.
t=(x-.206)*.615-(z-1.345)*.79
r=(x-.206)*.79+(z-1.345)*.615
a=S(.15,.239,x)
front=S(.01,-.05,y)
pump=a*(.425*g(t-.031,.055)-.106*g(t-.105,.033)+.29*g(t-.176,.055)
        -.076*g(t-.264,.034)+.42*g(t-.35,.05))
v[:,0]+=np.sign(v[:,0])*r*pump*.79
v[:,2]+=r*pump*.615
v[:,1]+=(y+.02)*pump+a*(-.016*front*g(t-.16,.052)+.016*(1-front)*g(t-.215,.05)
                           +.013*(1-front)*g(t-.289,.018)-.011*front*g(t-.349,.051))
m.vertices.foreach_set('co',v.astype('f4').ravel())
m.update()
print(len(v),v.min(0),v.max(0))
for a in m.uv_layers[:]:m.uv_layers.remove(a)
for p in m.polygons:p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/sculpt.blend'))
group=o.vertex_groups.new(name='Reduce')
for p in m.vertices:
 x,y,z=p.co
 group.add([p.index],.10 if z>1.46 and y<-.10 else .78 if z>1.46 else .31,'REPLACE')
dec=o.modifiers.new('Game','DECIMATE')
triangles = sum(len(p.vertices) - 2 for p in m.polygons)
dec.ratio = 3870.0 / triangles
dec.use_collapse_triangulate=True
dec.vertex_group=group.name
dec.vertex_group_factor=.36
dec.use_symmetry=True
bpy.ops.object.modifier_apply(modifier=dec.name)
m=o.data
bm=bmesh.new()
bm.from_mesh(m)
boundary=[e for e in bm.edges if e.is_boundary]
print('Closing the cuff and underarm cuts',len(boundary))
bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('Remaining boundaries',sum(e.is_boundary for e in bm.edges))
bm.to_mesh(m)
bm.free()
m.calc_loop_triangles()
V=np.array([p.co[:] for p in m.vertices])
F=np.array([p.vertices[:] for p in m.loop_triangles])
np.savez(P/'work/skin.npz',v=V,f=F)
print(V.shape,F.shape)

