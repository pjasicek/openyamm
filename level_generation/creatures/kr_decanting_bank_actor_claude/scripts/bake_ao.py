"""C-20 Decanting Bank: contact AO on a layout's bind pose (claude_shared/bake_creature_ao.py, Cycles CPU), and the mesh's
vertex-group names for the compose step. Run through `kr_shared/bl.sh kr_decanting_bank_actor_claude bake_ao.py <layout> [reach]`.
Writes work/<layout>/ao.png and groups.json."""
import json
import runpy
import sys
from pathlib import Path

import bpy

PROJECT = Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index('--') + 1:]
layout, reach = args[0], (args[1] if len(args) > 1 else '0.03')
work = PROJECT / 'work' / layout
bpy.ops.wm.open_mainfile(filepath=str(work / 'rigged.blend'))
mesh = 'Bank_Mesh'
(work / 'groups.json').write_text(json.dumps([g.name for g in bpy.data.objects[mesh].vertex_groups]) + '\n')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != mesh:
        bpy.data.objects.remove(o, do_unlink=True)
sys.argv = ['blender', '--', mesh, str(work / 'ao.png'), reach, '2048']
runpy.run_path(str(PROJECT.parent / 'claude_shared/bake_creature_ao.py'), run_name='__main__')
