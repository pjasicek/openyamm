"""C-03 Hung Hive: stand Socket_Tag upright in a frozen layout's rigged.blend.

The socket was made in the Tag bone's frame (kr_shared/rigid.add_socket before 2026-12-05), so the fault tag hung on
it lay on its side: its up axis pointed along the model's +Z. add_socket now cancels the bone's rest rotation; layout_v2
is paid and frozen, so this sets the same rotation on the socket in place (location and scale kept) and marks it so
it runs once. Run through `kr_shared/bl.sh kr_hung_hive_actor_claude fix_socket.py layout_v2`; then export.py and
scripts/runtime.sh.
"""
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Euler

TURN = Euler((0.0, 0.0, 1.5707963), 'XYZ').to_quaternion()

PROJECT = Path(__file__).resolve().parents[1]
layout = sys.argv[sys.argv.index('--') + 1]
blend = PROJECT / 'work' / layout / 'rigged.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend))
socket = bpy.data.objects['Socket_Tag']
if socket.get('upright') == 2:
    print('SOCKET already upright and turned')
    sys.exit(0)
if not blend.with_name('rigged_before_socket.blend').exists():
    shutil.copy2(blend, blend.with_name('rigged_before_socket.blend'))
rig = socket.parent
bone_rest = rig.data.bones[socket.parent_bone].matrix_local
socket.rotation_mode = 'QUATERNION'
# Upright, then a quarter turn about the up axis: the plate's face (its own -Y in Blender, +Z in glTF) turns to the
# model's +X, so it faces the way the actor faces instead of showing its edge (in game, 2026-12-05).
socket.rotation_quaternion = bone_rest.to_3x3().inverted().to_quaternion() @ TURN
socket['upright'] = 2
bpy.context.view_layer.update()
up = socket.matrix_world.to_3x3().normalized() @ __import__('mathutils').Vector((0, 0, 1))
print(f'SOCKET upright: local +Z -> world {tuple(round(c, 3) for c in up)}, scale {tuple(socket.matrix_world.to_scale())}')
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
