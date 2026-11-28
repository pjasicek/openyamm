"""Bake contact AO on a machine's locked layout (rest pose). -- <model> <layout>"""
from pathlib import Path
import runpy
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machines import MODELS, PROJECT
from rigged_paint import set_uv

model, layout = sys.argv[sys.argv.index('--') + 1:][:2]
work = PROJECT / 'work' / layout
bpy.ops.wm.open_mainfile(filepath=str(work / 'rigged.blend'))
mesh = MODELS[model]['mesh']
set_uv(bpy.data.objects[mesh].data, work / 'layout.npz')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != mesh:
        bpy.data.objects.remove(o, do_unlink=True)
sys.argv = ['blender', '--', mesh, str(work / 'ao.png'), str(MODELS[model]['reach']), '2048']
runpy.run_path(str(PROJECT.parent / 'claude_shared/bake_creature_ao.py'), run_name='__main__')
