"""C-13 Bloomstag: the UV layout of the body (kr_shared/glb_layout.py on the Blender rig's GLB, its one primitive).
The deer core is laid out; the 429 ruff and moss cards (pieces under 24 triangles, 4,360 triangles) sample the paint
of the surface beneath them (rigid_layout's sample_small 24), as C-17's moss strands do.

    kr_shared/bl.sh kr_bloomstag_claude layout.py <rig glb> <layout name>

Never re-run a layout a paint used.
"""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import glb_layout  # noqa: E402

rig_glb, layout = sys.argv[sys.argv.index('--') + 1:][:2]
glb_layout.main(PROJECT, rig_glb, layout, 'Bloomstag', ('Bloomstag_Body',), (0,), {'cut_closed': True,
                                                                                  'sample_small': 24})
