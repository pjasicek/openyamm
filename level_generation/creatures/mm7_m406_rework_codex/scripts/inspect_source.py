from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[1]
bpy.ops.import_scene.gltf(filepath=str(root / 'work/before_rework/mm7_m406.glb'))
print("Inspection", [(o.name, o.type) for o in bpy.context.scene.objects])
