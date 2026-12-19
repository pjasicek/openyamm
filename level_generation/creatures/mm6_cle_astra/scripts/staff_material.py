from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'staff_layout.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Staff']
ob.data.materials.append(material('cle_staff',[],'cle_staff',P/'textures'))
path=str(w/'staff_stage3.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
ob=bpy.data.objects['Staff']
assert len(ob.data.loop_triangles)==894 and len(ob.data.materials)==1
for im in bpy.data.images:
    if im.packed_file:assert im.packed_file.data==(P/'textures'/im.name).read_bytes()
assert np.array_equal(np.load(w/'staff_uv.npz')['uv'].reshape(-1,2),[i.uv[:] for i in ob.data.uv_layers.active.data])
bpy.ops.export_scene.gltf(filepath=str(w/'staff_paint.glb'),export_format='GLB',export_animations=False,export_skins=False)
