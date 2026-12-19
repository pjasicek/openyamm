from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'rig.blend'))
ob=bpy.data.objects['Guard']
bpy.context.view_layer.objects.active=ob
import render
render.work=w/'prepaint'
render.work.mkdir(exist_ok=True)
render.figures()
if 'hands' in render.args:
    from mathutils import Vector
    arm=ob.parent
    act=bpy.data.actions['Standing']
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    bpy.context.scene.frame_set(0)
    for k,s in enumerate(['L','R']):
        centre=arm.pose.bones['Bip01 '+s+' Hand'].head
        centre=centre+Vector((.008 if k==0 else -.022,-.028,-.081 if k==0 else -.046))
        render.view('hand_'+s,58 if k==0 else -52,centre,.26,800)
