"""C-08 Hatch Warden: skinned LODs (tools/build_actor_lods.py generate: LOD1 50 %, LOD2 25 %, LOD3 12 % of the
7,736-triangle pod and its 48-triangle mast). Run through `kr_shared/bl.sh kr_rail_turret_claude lods.py`:
work/final/prepared.glb -> work/final/initial_lods.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from build_actor_lods import generate  # noqa: E402

work = PROJECT / 'work' / 'final'
# The mast (a 48-triangle tube) stays whole: halved it came out inverted (check_winding, 2026-12-05).
generate(work / 'prepared.glb', work / 'initial_lods.glb', 'RailTurret', ratios=(0.5, 0.25, 0.12), max_influences=4,
         material_ratios={'Turret_Mast': (0.999, 0.998, 0.997)})
