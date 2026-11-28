"""Bake contact shadows on a painted Derelict rig's locked bind pose."""

from pathlib import Path
import runpy
import sys
import bpy

p = Path(__file__).resolve().parents[1]
layout, mesh, reach = sys.argv[sys.argv.index('--') + 1 :]
work = p / 'work' / layout
bpy.ops.wm.open_mainfile(filepath=str(work / 'rigged.blend'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigged_paint import set_uv

set_uv(bpy.data.objects[mesh].data, work / 'layout.npz')
sys.argv = ['blender', '--', mesh, str(work / 'ao.png'), reach, '2048']
runpy.run_path(str(p.parent / 'claude_shared/bake_creature_ao.py'), run_name='__main__')
