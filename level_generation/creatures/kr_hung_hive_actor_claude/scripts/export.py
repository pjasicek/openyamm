"""C-03 Hung Hive: export the composed body with its clips (kr_shared/rigid_export.py). Run through
`kr_shared/bl.sh kr_hung_hive_actor_claude export.py <layout>`; writes work/<layout>/lod0.glb."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid_export  # noqa: E402

layout = sys.argv[sys.argv.index('--') + 1]
rigid_export.main(PROJECT, layout, 'Hive_Mesh', 'Hive_Rig', 'Hive_Body', {}, PROJECT / 'work' / layout / 'lod0.glb')
