"""Keep a local editable material master with the frozen meshes, skeleton and actions."""
import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from shader import material
tex=P/'textures'
bpy.ops.wm.open_mainfile(filepath=str(P/'work/s3a/uv.blend'))
mage=bpy.data.objects['Mage']
staff=bpy.data.objects['Ash staff']
for m in list(mage.data.materials)+list(staff.data.materials):m.name='Unpainted '+m.name
for ob in (mage,staff):
    print(ob.name,ob.parent.name,ob.hide_render,[m.name for m in ob.data.materials])
    ob.hide_render=False
dyes=json.loads((tex/'pmn2_ramps.json').read_text())['materials'][0]['ramps']
for name in 'ABCD':
    m=material('Mage_'+name,dyes['pmn2_'+name.lower()],'pmn2',tex)
    if name=='A':mage.data.materials[0]=m
mage.data.materials[1]=material('MageHead',[],'pmn2_head',tex)
staff.data.materials[0]=material('Ash',[],'pmn2_staff',tex)
assert len(bpy.data.actions)==10 and len(mage.data.polygons)==11988
arm=mage.parent
arm.animation_data.action=bpy.data.actions['Standing']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
arm.data.pose_position='POSE'
bpy.context.scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/s3b/stage3.blend'))
