"""C-08 Hatch Warden: the UV layout of the pod (the rig's primitives 0, the pod, and 1, the eye lens; the mast is
built geometry with a flat material and stays out). kr_shared/glb_layout.py.

    kr_shared/bl.sh kr_rail_turret_claude layout.py <rig glb> <layout name>

Never re-run a layout a paint used.
"""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import glb_layout  # noqa: E402

rig_glb, layout = sys.argv[sys.argv.index('--') + 1:][:2]
glb_layout.main(PROJECT, rig_glb, layout, 'RailTurret', ('Turret_Pod',), (0, 1), {'cut_closed': True})
