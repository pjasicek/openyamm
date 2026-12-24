"""The base body with its build but without face targets, for facefit.py: work/neutral.npz (vertices in metres before scaling, faces)."""
import bpy, json
from pathlib import Path
import numpy as np
import addon_utils
P = Path(__file__).resolve().parents[1]; T = json.loads((P / 'scripts/shape.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
h = HumanService.create_human(macro_detail_dict=T['macro']); bpy.context.view_layer.update()
kb = h.data.shape_keys.key_blocks; print('keys', [(k.name, round(k.value, 3)) for k in kb]); n = len(h.data.vertices); b = np.empty(n * 3); kb[0].data.foreach_get('co', b); b = b.reshape(-1, 3); v = b.copy()
for k in kb[1:]: q = np.empty(n * 3); k.data.foreach_get('co', q); v += (q.reshape(-1, 3) - b) * k.value
print('scale of the object', h.scale[:], h.matrix_world.translation[:], 'z', v[:13380, 2].min(), v[:13380, 2].max())
np.savez(P / 'work/neutral.npz', v=v, f=np.array([(list(p.vertices) + [-1])[:4] for p in h.data.polygons]))
