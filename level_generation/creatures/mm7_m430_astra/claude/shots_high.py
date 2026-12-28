"""Blender: shots_high.py -- <shots.json>: the detailed mesh in the standing pose, grey. Same shot list as shots.py (glb, clip and frame are ignored)."""
import bpy,sys,json,math
import numpy as np
from mathutils import Vector
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/'
S=json.load(open(sys.argv[sys.argv.index('--')+1]))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(name,col,mp):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];b.inputs['Base Color'].default_value=(*[col]*3,1);b.inputs['Roughness'].default_value=.85
    t=nt.nodes.new('ShaderNodeBsdfTransparent');g=nt.nodes.new('ShaderNodeNewGeometry');x=nt.nodes.new('ShaderNodeMixShader');nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(b.outputs[0],x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],out.inputs[0])
    if mp:
        i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(P+f'claude/out/cut_{mp}.png',check_existing=True);i.extension='EXTEND' if mp!='hem' else 'EXTEND';th=nt.nodes.new('ShaderNodeMath');th.operation='GREATER_THAN';th.inputs[1].default_value=.5;nt.links.new(i.outputs['Alpha'],th.inputs[0]);nt.links.new(th.outputs[0],b.inputs['Alpha'])
    return m
def add(name,v,f,mt,uv=None):
    u,inv=np.unique(f,return_inverse=True);me=bpy.data.meshes.new(name);me.from_pydata(v[u].tolist(),[],inv.reshape(-1,3).tolist());me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None:l=me.uv_layers.new();q=uv[f.ravel()].copy();q[:,1]=1-q[:,1];l.data.foreach_set('uv',q.ravel().astype('f4'))
    me.materials.append(mt);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
q=np.load(P+'work/claude/high.npz');m,mp=q['m'],q['map']
for l in np.unique(m):
    for k in np.unique(mp[m==l]):
        c='' if k in ('rope','strand') else k;add(l+k,q['x'],q['f'][(m==l)&(mp==k)],mat(l+k,.17 if l in ('Lining','Underhair','LInside','RInside') else .05 if l in ('Socket','Nose','Mouth') else .42,c),q['uv'])
for n in ('Knife',):
    h=dict(np.load(P+f'work/{n}.npz'))
    if n=='Knife':x=h['v'];b=h['x'];lo=x[:,2]<-.0735;ax=b[abs(x[:,0])<1e-3].mean(0) if 0 else None;c=np.array([b[lo&(x[:,0]>.01)].mean(0)-b[lo&(x[:,0]<-.01)].mean(0)])[0];c/=np.linalg.norm(c);b=b.copy();b[lo]+=.30*x[lo,0:1]*c;h['x']=b
    add(n,h['x'],h['f'],mat(n,.42,''))
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=24;sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=6;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.13,.15,.18,1);w.node_tree.nodes['Background'].inputs[1].default_value=2.4
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;L={}
for n,e,s in (('key',2.6,.25),('rim',1.1,.4)):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.angle=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);L[n]=o
add('floor',np.array([(-9,-9,-.0005),(9,-9,-.0005),(9,9,-.0005),(-9,9,-.0005)]),np.array([(0,1,2),(0,2,3)]),mat('floor',.115,''))
for q in S:
    az,el=math.radians(q['az']),math.radians(q['el']);d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));cam.data.sensor_fit='VERTICAL'
    if q.get('persp'):cam.data.type='PERSP';cam.data.angle=2*math.atan(q['size']/2/q['persp']);dist=q['persp']
    else:cam.data.type='ORTHO';cam.data.ortho_scale=q['size'];dist=6
    at=Vector(q['at']);cam.location=at+d*dist;cam.rotation_euler=d.to_track_quat('Z','Y').to_euler();cam.data.clip_start=.02;r=Vector((math.cos(az),math.sin(az),0));u=d.cross(r)
    L['key'].rotation_euler=(-.55*r+.75*u+.6*d).to_track_quat('Z','Y').to_euler();L['rim'].rotation_euler=(.9*r+.35*u+.2*d).to_track_quat('Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=q['res'];sc.render.filepath=q['out'];bpy.ops.render.render(write_still=True)
