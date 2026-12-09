"""C-10 Archivist: export the composed body with its clips (kr_shared/rigid_export.py). Run through
`kr_shared/bl.sh kr_archivist_claude export.py <layout>`; writes work/<layout>/lod0.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_export  # noqa: E402

layout = sys.argv[sys.argv.index('--') + 1]
# The eye: signal cyan #5ee0e6 (linear 0.11, 0.75, 0.79), self-lit. The hanger mast: plain verdigris bronze, unpainted
# (a thin rod up to the rail; the Hatch Warden's mast is the same).
rigid_export.main(PROJECT, layout, 'Archivist_Mesh', 'Archivist_Rig', 'Archivist_Body',
                  {'Archivist_Eye': ((0.11, 0.75, 0.79), 2.0), 'Archivist_Mast': ((0.13, 0.20, 0.15), 0.0)},
                  PROJECT / 'work' / layout / 'lod0.glb')
