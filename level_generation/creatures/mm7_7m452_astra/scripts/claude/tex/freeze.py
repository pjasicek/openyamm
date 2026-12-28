"""freeze.py: the accepted grey shape is copied to work/tex/frozen (rig, bill, dense meshes, checksums). From here on no vertex moves; everything of the paint reads only these files."""
import hashlib, shutil, sys
from pathlib import Path
P = Path(__file__).resolve().parents[3]; W = P / 'work/claude'; O = P / 'work/tex/frozen'; O.mkdir(parents=True, exist_ok=True)
if (O / 'geo_Body.npz').exists() and 'again' not in sys.argv: sys.exit('frozen already')
for n in ('rig', 'bill', 'high', 'bill_high'): shutil.copyfile(W / f'{n}.npz', O / f'{n}.npz'); print(n, hashlib.sha256((O / f'{n}.npz').read_bytes()).hexdigest()[:16])
