"""C-20 Decanting Bank: UV layout of a build version's bind pose (kr_shared/rigid_layout.py: cut_closed, and pieces under 24
triangles sample the paint of the surface beneath them). The eye and the side lights (Bank_Eye)
stay out of the paint. Run through `kr_shared/bl.sh kr_decanting_bank_actor_claude layout.py <build version> <layout name>`; never
re-run a layout a paint used."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_layout  # noqa: E402

version, layout = sys.argv[sys.argv.index('--') + 1:][:2]
rigid_layout.main(PROJECT, PROJECT / 'work' / version / 'rigged.blend', layout, 'Bank_Mesh', ('Bank_Body',),
                  {'cut_closed': True, 'sample_small': 24})
