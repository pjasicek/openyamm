"""Blender: film.py -- <glb> <out prefix> <view[,view]> <clip:first-last:step>...   views: eye (the victim's eye 1.65 m high, 2.6 m ahead, perspective), front, ql, qr (three-quarters), side (his left), sider, back, or az:el.
One labelled sheet per clip and view (<prefix><clip>_<view>.jpg): cells 420 px high (H), 8 (COLS) in a row, camera fixed for the clip. Knife attached; the alpha cut is honoured; floor at 0. HIT=<frame> is written red."""
import bpy,math,os,sys
import numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
P=Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra');a=sys.argv[sys.argv.index('--')+1:];glb,out,views=a[:3];jobs=a[3:]
V=dict(eye=(0,0),front=(0,0),ql=(40,6),qr=(-40,6),side=(90,3),sider=(-90,3),back=(180,8))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30
bpy.ops.import_scene.gltf(filepath=glb);arm=next(o for o in S.objects if o.type=='ARMATURE');body=[]
for o in list(S.objects):
    if o.type=='MESH':
        if o.name.startswith('Icosphere') or any(k in o.name.upper() for k in ('LOD1','LOD2','LOD3','SHADOW')):o.hide_render=True
        else:body.append(o)
old=set(S.objects);bpy.ops.import_scene.gltf(filepath=str(P/'work/claude/mm7_m430_dagger_astra.glb'))
e=bpy.data.objects.new('hold',None);S.collection.objects.link(e);c=e.constraints.new('COPY_TRANSFORMS');c.target=arm;c.subtarget='Dagger'
for o in [o for o in S.objects if o not in old and o is not e]:
    if o.type=='MESH' and any(k in o.name.upper() for k in ('LOD1','LOD2','LOD3','SHADOW')):o.hide_render=True
    if o.parent is None:
        r=bpy.data.objects.new('turn',None);S.collection.objects.link(r);r.parent=e;r.matrix_local=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));m=o.matrix_world.copy();o.parent=r;o.matrix_local=m
S.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in {i.identifier for i in S.render.bl_rna.properties['engine'].enum_items} else S.render.engine
S.render.engine='BLENDER_WORKBENCH';sh=S.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE' if os.environ.get('TEX') else 'MATERIAL';sh.show_cavity=True;sh.show_backface_culling=True;S.display.render_aa='8'
for m in bpy.data.materials:
    n=next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type=='BSDF_PRINCIPLED'),None)
    if n:m.diffuse_color=n.inputs[0].default_value[:]
w=bpy.data.worlds.new('w');S.world=w;w.color=(.32,.36,.42);S.view_settings.view_transform='Standard';cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0015));fl=bpy.context.object;fm=bpy.data.materials.new('floor');fm.diffuse_color=(.20,.23,.27,1);fl.data.materials.append(fm)
H=int(os.environ.get('H','420'));COLS=int(os.environ.get('COLS','8'));acts={x.name.split('_'+arm.name)[0]:x for x in bpy.data.actions};arm.animation_data_create()
for t in arm.animation_data.nla_tracks:t.mute=True
def cloud():
    dg=bpy.context.evaluated_depsgraph_get();Q=[]
    for o in body:e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);M=np.array(e.matrix_world);Q.append(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]);e.to_mesh_clear()
    return np.concatenate(Q)[::5]
S.render.image_settings.file_format='PNG'
for job in jobs:
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)   # a clip without tracks for a joint must not keep the pose of the clip before
    n,*r=job.split(':');act=acts[n];arm.animation_data.action=act
    if hasattr(arm.animation_data,'action_slot') and act.slots:arm.animation_data.action_slot=act.slots[0]
    f0,f1=map(int,r[0].split('-')) if r else map(int,act.frame_range);fr=list(range(f0,f1+1,int(r[1]) if len(r)>1 else 1));pts=[]
    for f in fr:S.frame_set(f);pts.append(cloud())
    pts=np.concatenate(pts)
    for vw in views.split(','):
        az,el=V[vw] if vw in V else map(float,vw.split('_'));A,E=math.radians(az),math.radians(el);q=Vector((math.sin(A)*math.cos(E),-math.cos(A)*math.cos(E),math.sin(E)));cam.rotation_euler=q.to_track_quat('Z','Y').to_euler();R=np.array(cam.rotation_euler.to_matrix());k=pts@R;lo,hi=k.min(0),k.max(0);cw,ch=(hi-lo)[:2]*1.06;W=int(np.clip(H*cw/ch,H*.6,H*1.7));cam.data.sensor_fit='VERTICAL';fl.hide_render=el<1 and vw!='eye'
        if vw=='eye':cam.data.type='PERSP';cam.data.angle=math.radians(58);d=Vector((0,-2.6,1.65));at=Vector((0,-.2,1.0));cam.location=d;cam.rotation_euler=(d-at).to_track_quat('Z','Y').to_euler();W=int(H*1.05)
        else:cam.data.type='ORTHO';cam.data.ortho_scale=float(max(ch,cw*H/W));cam.location=Vector(R@np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+8]))
        S.render.resolution_x,S.render.resolution_y=W,H
        for i,f in enumerate(fr):S.frame_set(f);S.render.filepath=f'{out}cell_{n}_{vw}_{f:03d}.png';bpy.ops.render.render(write_still=True)
print('FILMED')
