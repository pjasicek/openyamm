"""C-17 Mister: skinned LODs (tools/build_actor_lods.py generate: LOD1 50 %, LOD2 25 %, LOD3 12 % of the 5,447-triangle
dome; the 40-triangle lens stays whole). Run through `kr_shared/bl.sh kr_mister_claude lods.py`:
work/final/prepared.glb -> work/final/initial_lods.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from build_actor_lods import generate  # noqa: E402

work = PROJECT / 'work' / 'final'
generate(work / 'prepared.glb', work / 'initial_lods.glb', 'Mister', ratios=(0.5, 0.25, 0.12), max_influences=4,
         material_ratios={'Mister_Eye': (0.999, 0.998, 0.997)})
