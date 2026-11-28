"""Prepare both animated masters from the frozen Hound chart layout, then bake and verify their nine clips."""
from pathlib import Path
import runpy
import sys

scripts = Path(__file__).resolve().parent
for name, arguments in [
    ('repack_hound.py', []),
    ('dump_uv3d.py', ['work/uv.blend']),
    ('build_cerberus.py', ['work/uv.blend', 'work/cerberus.blend']),
    ('bake_ao.py', []),
    ('clip_gates.py', ['work/uv.blend', 'Hound', 'review/hound_gates.json']),
    ('clip_gates.py', ['work/cerberus.blend', 'Cerberus', 'review/cerberus_gates.json']),
]:
    sys.argv = ['blender', '--', *arguments]
    print('MASTER_STEP', name, flush=True)
    runpy.run_path(str(scripts / name), run_name='__main__')
