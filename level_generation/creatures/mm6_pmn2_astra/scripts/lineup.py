"""Evaluate the mage and his prop at Standing zero, with the original LOD0 comparisons."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import bpy,parts,np
bpy.ops.wm.open_mainfile(filepath=str(P/'work/stage2.blend'))
arm=bpy.data.objects['Astra']
arm.animation_data.action=bpy.data.actions['Standing']
arm.animation_data.action_slot=arm.animation_data.action.slots[0]
bpy.context.scene.frame_set(0)
ob=bpy.data.objects['Mage']
bpy.context.view_layer.objects.active=ob
parts.extend(ob.data.materials[f.material_index].name for f in ob.data.polygons)
pole=bpy.data.objects['Ash staff']
pole.name='Staff'
from trials import lineup
np.save(P/'work/clay_values.npy',np.array([x.color[0] for x in ob.data.color_attributes['Clay'].data]))
pole.hide_render=False
lineup()
