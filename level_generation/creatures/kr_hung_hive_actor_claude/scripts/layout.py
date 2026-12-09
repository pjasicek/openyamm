"""C-03 Hung Hive: UV layout of a build version's bind pose (kr_shared/rigid_layout.py). Run through
`kr_shared/bl.sh kr_hung_hive_actor_claude layout.py <build version> <layout name>`; never re-run a layout a paint used."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_layout  # noqa: E402

version, layout = sys.argv[sys.argv.index('--') + 1:][:2]
# layout_v1 (cut_closed, merge_below 12) failed the fragment bar (3.9 % on islands under 8 triangles); v2 merges more.
OPTIONS = {'layout_v1': {'cut_closed': True}}
rigid_layout.main(PROJECT, PROJECT / 'work' / version / 'rigged.blend', layout, 'Hive_Mesh', ('Hive_Body',),
                  OPTIONS.get(layout, {'cut_closed': True, 'merge_below': 24}))
