"""Blender: shots.py -- <shots.json>. Pictures of a GLB as the game draws it (back faces invisible, alpha cut out), grey or textured.
[{glb, knife?, clip, frame, az, el, at:[x,y,z], size, res:[w,h], persp?, clay?, out}] ; az 0 = from the front (-Y), 90 = his left side; size = metres of the picture's height."""
import bpy,sys,json,math
from mathutils import Vector,Matrix
S=json.load(open(sys.argv[sys.argv.index('--')+1]))
state={}
def load(glb,knife,clay):
    if state.get('k')==(glb,knife,clay):return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=glb)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    for o in list(sc.objects):
        if o.type=='MESH' and ('LOD' in o.name or 'Icosphere' in o.name):bpy.data.objects.remove(o)
    if knife:
        had=set(sc.objects)
        bpy.ops.import_scene.gltf(filepath=knife)
        for o in [o for o in sc.objects if o not in had]:
            if o.type!='MESH' or 'LOD' in o.name:bpy.data.objects.remove(o);continue
            o.parent=None;state['m']=o.matrix_world.copy();state['knife']=o
    else:state['knife']=None
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nt=m.node_tree;b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        if not b:continue
        a=b.inputs['Alpha'].links[0].from_socket if b.inputs['Alpha'].links else None
        if clay:
            for k in ('Base Color','Metallic','Roughness','Normal' if clay=='flat' else 'Metallic'):
                for l in list(b.inputs[k].links):nt.links.remove(l)
            dark=any(k in m.name for k in ('Lining','Inside','Socket','Nose','Underhair'))
            b.inputs['Base Color'].default_value=(.17,.17,.17,1) if dark else (.42,.42,.42,1);b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.85
        t=nt.nodes.new('ShaderNodeBsdfTransparent');g=nt.nodes.new('ShaderNodeNewGeometry');x=nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(b.outputs[0],x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],out.inputs[0])
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=24;sc.cycles.max_bounces=3
    sc.render.threads_mode='FIXED';sc.render.threads=6
    sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.13,.15,.18,1);w.node_tree.nodes['Background'].inputs[1].default_value=2.4 
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
    for n,e,s in (('key',2.6,.25),('rim',1.1,.4)):
        l=bpy.data.lights.new(n,'SUN');l.energy=e;l.angle=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);state[n]=o
    pl=bpy.data.meshes.new('floor');pl.from_pydata([(-9,-9,-.0005),(9,-9,-.0005),(9,9,-.0005),(-9,9,-.0005)],[],[(0,1,2,3)]);fo=bpy.data.objects.new('floor',pl);sc.collection.objects.link(fo)
    mt=bpy.data.materials.new('floor');mt.use_nodes=True;mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.115,.135,1);pl.materials.append(mt);state['floor']=fo
    state.update(k=(glb,knife,clay),rig=rig)
for q in S:
    load(q['glb'],q.get('knife'),q.get('clay'))
    sc=bpy.context.scene;rig=state['rig']
    act=next(a for a in bpy.data.actions if a.name.split('_Armature')[0]==q['clip'] or a.name==q['clip'])
    if not rig.animation_data:rig.animation_data_create()
    for t in rig.animation_data.nla_tracks:t.mute=True
    # bones without a track go back to the rest pose, as in the game: they kept the pose of the clip shown before (hem of the corpse 26 mm off, arms up to 170 mm)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.location=(0,0,0);pb.rotation_quaternion=(1,0,0,0);pb.scale=(1,1,1)
    rig.animation_data.action=act
    if hasattr(act,'slots') and act.slots:rig.animation_data.action_slot=act.slots[0]
    fps=sc.render.fps/sc.render.fps_base;f=q['frame']/30*fps
    sc.frame_set(int(f),subframe=f-int(f))
    if state['knife']:
        pb=rig.pose.bones['Dagger'];rest=pb.bone.matrix_local
        nd=pb.matrix  # glTF joint frame = Blender bone frame * correction, constant per bone
        corr=rest.inverted()@Matrix.Translation(rest.translation)
        state['knife'].matrix_world=rig.matrix_world@nd@corr@state['m']
    az,el=math.radians(q['az']),math.radians(q['el']);d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
    cam=sc.camera;w,h=q['res'];cam.data.sensor_fit='VERTICAL'
    if q.get('persp'):
        cam.data.type='PERSP';cam.data.angle=2*math.atan(q['size']/2/q['persp']);dist=q['persp']
    else:cam.data.type='ORTHO';cam.data.ortho_scale=q['size'];dist=6
    at=Vector(q['at']);cam.location=at+d*dist;cam.rotation_euler=d.to_track_quat('Z','Y').to_euler();cam.data.clip_start=.02
    r=Vector((math.cos(az),math.sin(az),0));u=d.cross(r)
    state['key'].rotation_euler=(-.55*r+.75*u+.6*d).to_track_quat('Z','Y').to_euler();state['rim'].rotation_euler=(.9*r+.35*u+.2*d).to_track_quat('Z','Y').to_euler()
    state['floor'].hide_render=el<0
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=q['out'];sc.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
