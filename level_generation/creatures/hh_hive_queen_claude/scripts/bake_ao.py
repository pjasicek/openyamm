"""Open a blend and bake claude_shared/bake_creature_ao.py on one mesh: bake_ao.py <blend> <mesh> <out png> <reach> [size]"""
import os
import sys
import bpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
sys.argv = [sys.argv[0], '--', a[1], os.path.join(HERE, a[2]), a[3], a[4] if len(a) > 4 else '2048']
exec(open(os.path.join(HERE, '..', 'claude_shared', 'bake_creature_ao.py')).read())
print('OUT AO', a[2], flush=True)
