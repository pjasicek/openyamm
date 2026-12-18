"""One orthographic camera for all four LOD0 bodies, at Standing frame zero."""
import sys,bpy
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
bpy.ops.wm.open_mainfile(filepath=str(P/'work/stage2.blend'))
arm=bpy.data.objects['Astra']
arm.animation_data.action=bpy.data.actions['Standing']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
bpy.context.scene.frame_set(0)
bpy.context.view_layer.objects.active=bpy.data.objects['PeasantF2']
from trials import comparison
comparison(True)
assert [o.name for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]==['PeasantF2']

from render import view
for a in (0,35,90,180):
    view('head_game_'+str(a),a,(0,-.015,1.427),.684,770,890)
