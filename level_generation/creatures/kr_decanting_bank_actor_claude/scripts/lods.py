"""C-20 Decanting Bank: skinned LODs (tools/build_actor_lods.py generate: LOD1 50 %, LOD2 25 %, LOD3 12 % of a 3,704-triangle body;
no far-LOD repair for a body this simple, guidelines section 7). Run through
`kr_shared/bl.sh kr_decanting_bank_actor_claude lods.py <layout>`: work/<layout>/prepared.glb -> initial_lods.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from build_actor_lods import generate  # noqa: E402

layout = sys.argv[sys.argv.index('--') + 1]
work = PROJECT / 'work' / layout
generate(work / 'prepared.glb', work / 'initial_lods.glb', 'Bank_Mesh', ratios=(0.5, 0.25, 0.12), max_influences=4)
