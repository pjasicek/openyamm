"""C-17 Mister: the UV layout of the body (the rig's primitives 0, the body, and 1, the lens; the lens takes a flat
material, collapsed to one UV point). kr_shared/glb_layout.py. The dome carries 240 moss strands of under 24 triangles
(1,252 triangles): they sample the dome's paint beneath them (rigid_layout's sample_small 24), the fix for
C-07's fragment failures.

    kr_shared/bl.sh kr_mister_claude layout.py <rig glb> <layout name>

Never re-run a layout a paint used.
"""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import glb_layout  # noqa: E402

rig_glb, layout = sys.argv[sys.argv.index('--') + 1:][:2]
glb_layout.main(PROJECT, rig_glb, layout, 'Mister', ('Mister_Body',), (0, 1), {'cut_closed': True, 'sample_small': 24})
