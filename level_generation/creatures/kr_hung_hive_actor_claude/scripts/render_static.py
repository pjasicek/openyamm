"""C-03: render the static copies (scripts/static_copies.py) for a look. Run through
`kr_shared/bl.sh kr_hung_hive_actor_claude render_static.py`; writes work/static/<name>_<view>.png."""
import sys
from pathlib import Path

import bpy

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid as R  # noqa: E402

for name in ('kr_hung_hive', 'kr_hung_hive_fallen'):
    R.reset()
    bpy.ops.import_scene.gltf(filepath=str(PROJECT / 'export' / f'{name}.glb'))
    R.render_views(str(PROJECT / 'work/static' / name), ('three_quarter', 'front', 'left'), (640, 640),
                   transparent=False)
