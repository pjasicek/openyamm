"""freeze.py: the accepted mesh and clips -> work/frozen, once; UVs, bakes, paint and export read only from there. freeze.py force: after a change of the mesh ordered by the lead (UVs and pictures are then void)."""
import hashlib, shutil, sys
from common import *
if (F_ / 'rig.npz').exists() and sys.argv[1:] != ['force']: sys.exit('already frozen')
F_.mkdir(parents=True, exist_ok=True); g = np.load(P / 'work/rig.npz', allow_pickle=True); assert 'tall' in g.files, 'run cr/stop_a.sh first'; shutil.copy2(P / 'work/rig.npz', F_ / 'rig.npz'); shutil.copy2(P / 'work/cr/clips.npz', F_ / 'clips.npz'); s = ''.join(f'{hashlib.sha256((F_ / n).read_bytes()).hexdigest()}  {n}\n' for n in ('rig.npz', 'clips.npz')); (F_ / 'sums.txt').write_text(s); print(s, len(g['f']), 'triangles')
