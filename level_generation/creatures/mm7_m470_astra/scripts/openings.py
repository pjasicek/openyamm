"""Openings of the clothes from above and below in the clips, on magenta, back faces cut away as in the game (lesson 14 of BATCH7_NOTES.md). blender -b --python openings.py -- <glb> <out folder>"""
import bpy,sys,math
from mathutils import Vector
glb,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); S=bpy.context.scene
rig=next(o for o in S.objects if o.type=='ARMATURE'); mesh=[o for o in S.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
for o in S.objects:
    if o.type=='MESH' and (o not in mesh or 'LOD' in o.name and not o.name.endswith('LOD0')): o.hide_render=True
for m in bpy.data.materials:        # base colour with a little shading, nothing behind a back face
    if not m.use_nodes: continue
    t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None; em=t.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.; geo=t.nodes.new('ShaderNodeNewGeometry'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mix=t.nodes.new('ShaderNodeMixShader')
    if src: t.links.new(src,em.inputs['Color'])
    t.links.new(geo.outputs['Backfacing'],mix.inputs[0]); t.links.new(em.outputs[0],mix.inputs[1]); t.links.new(tr.outputs[0],mix.inputs[2]); o_=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); t.links.new(mix.outputs[0],o_.inputs['Surface'])
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,0,1,1)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=6; S.cycles.use_denoising=False; S.cycles.transparent_max_bounces=32; S.render.resolution_x=S.render.resolution_y=420; S.view_settings.view_transform='Standard'; S.render.threads_mode='FIXED'; S.render.threads=6
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.lens=60; cam.data.clip_start=.01
acts={a.name.split('|')[-1]:a for a in bpy.data.actions}; print('ACTIONS',sorted(acts))
fps=S.render.fps; bones=rig.data.bones; name=lambda n: next(b.name for b in bones if b.name.endswith(n))
if len(sys.argv[sys.argv.index('--')+1:])>2:        # a third word: only the head, close, to look for gaps in the mesh
    a=next(v for k,v in acts.items() if k.startswith('Standing')); rig.animation_data_create(); rig.animation_data.action=a
    if hasattr(rig.animation_data,'action_slot') and a.slots: rig.animation_data.action_slot=a.slots[0]
    S.frame_set(int(a.frame_range[0])); S.render.resolution_x=S.render.resolution_y=1400; at=rig.matrix_world@rig.pose.bones[name('Head')].head+Vector((0,-.06,.13)); d=Vector((-.55,-1,.05)).normalized(); cam.location=at+d*.9; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=out+'/head_close.png'; bpy.ops.render.render(write_still=True); sys.exit(0)
SHOTS=[('Standing',0.),('Attack',.35),('Attack',.63),('Fidget',1.25)]
for clip,t in SHOTS:
    a=next(v for k,v in acts.items() if k.startswith(clip)); rig.animation_data_create(); rig.animation_data.action=a
    if hasattr(rig.animation_data,'action_slot') and a.slots: rig.animation_data.action_slot=a.slots[0]
    f=a.frame_range[0]+t*fps; S.frame_set(int(f),subframe=f-int(f)); M=rig.matrix_world
    head=lambda n: M@rig.pose.bones[name(n)].head
    for key,at,axis in [('cuffR_top',head('R_Forearm'),head('R_Forearm')-head('R_Hand')),('cuffL_top',head('L_Forearm'),head('L_Forearm')-head('L_Hand')),('cuffR_hand',head('R_Hand'),head('R_Hand')-head('R_Forearm')),('cuffL_hand',head('L_Hand'),head('L_Hand')-head('L_Forearm')),('neck_above',head('Neck'),Vector((0,-.35,1))),('neck_back',head('Neck'),Vector((0,.8,1))),('chin_below',head('Head'),Vector((0,-1,-.7))),('ankle_front',head('R_Foot'),Vector((0,-1,.9)))]:
        d=axis.normalized(); d=(d+Vector((0,-.75,0) if 'cuff' in key else (0,0,0))).normalized(); r=.62 if 'cuff' in key else .9
        cam.location=at+d*r; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{out}/{clip}_{t:.2f}_{key}.png'; bpy.ops.render.render(write_still=True)
