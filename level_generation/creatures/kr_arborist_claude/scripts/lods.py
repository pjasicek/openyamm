"""C-07 Arborist: skinned LODs (tools/build_actor_lods.py generate: LOD1 50 %, LOD2 25 %, LOD3 12 % of a 7,934-triangle
body of rigid pieces). Run through `kr_shared/bl.sh kr_arborist_claude lods.py`: work/final/prepared.glb ->
work/final/initial_lods.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from build_actor_lods import generate  # noqa: E402

work = PROJECT / 'work' / 'final'
generate(work / 'prepared.glb', work / 'initial_lods.glb', 'Arborist_Body', ratios=(0.5, 0.25, 0.12), max_influences=4)
