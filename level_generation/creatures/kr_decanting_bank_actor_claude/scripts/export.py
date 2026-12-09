"""C-20 Decanting Bank: export the composed cabinet with its clips (kr_shared/rigid_export.py). Run through
`kr_shared/bl.sh kr_decanting_bank_actor_claude export.py <layout>`; writes work/<layout>/lod0.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_export  # noqa: E402

layout = sys.argv[sys.argv.index('--') + 1]
# The eye and the four side lights: signal cyan #5ee0e6 (linear 0.11, 0.75, 0.79), self-lit.
rigid_export.main(PROJECT, layout, 'Bank_Mesh', 'Bank_Rig', 'Bank_Body', {'Bank_Eye': ((0.11, 0.75, 0.79), 2.0)},
                  PROJECT / 'work' / layout / 'lod0.glb')
