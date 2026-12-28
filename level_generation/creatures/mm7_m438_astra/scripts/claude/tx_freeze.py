"""tx_freeze.py: copies the finished meshes into work/f2 (body, club, detailed meshes) and writes the figures that belong together. From here on the mesh does not change; the UVs are bound to it by checksum."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import shutil, hashlib
F2 = W / 'f2'; F2.mkdir(exist_ok=True); assert not (F2 / 'uv_Body.npz').exists() or '--again' in sys.argv, 'UVs exist: the mesh is frozen'
for a, b in ((W / 'body.npz', 'body.npz'), (W / 'club.npz', 'club.npz'), (N / 'hi.npz', 'hi.npz'), (N / 'skin_hi.npz', 'skin_hi.npz'), (P / 'export/mm7_m438.glb', 'clay.glb')): shutil.copyfile(a, F2 / b)
print({x.name: hashlib.sha256(x.read_bytes()).hexdigest()[:12] for x in sorted(F2.iterdir())})
