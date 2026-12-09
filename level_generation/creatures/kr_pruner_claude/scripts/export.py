"""C-02 Pruner: export the composed body with its clips (kr_shared/rigid_export.py). Run through
`kr_shared/bl.sh kr_pruner_claude export.py <layout>`; writes work/<layout>/lod0.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_export  # noqa: E402

layout = sys.argv[sys.argv.index('--') + 1]
# The lens: signal cyan #5ee0e6 (linear 0.11, 0.75, 0.79), self-lit.
rigid_export.main(PROJECT, layout, 'Pruner_Mesh', 'Pruner_Rig', 'Pruner_Body',
                  {'Pruner_Eye': ((0.11, 0.75, 0.79), 2.0)}, PROJECT / 'work' / layout / 'lod0.glb')
