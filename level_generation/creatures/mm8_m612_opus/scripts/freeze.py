"""freeze.py go: rig, clips, skin and detailed parts -> work/frozen/ (once; the UVs and the paint hang on it). high_parts.npz: every detailed part."""
import shutil, sys
from geo import *
assert sys.argv[1:] == ['go']; D = P / 'work/frozen'; assert not (D / 'geo_Body.npz').exists(), 'frozen already'; D.mkdir(exist_ok=True)
for f in ('rig.npz', 'clips.npz', 'skin.npz', 'high.npz', 'parts.json'): shutil.copy2(P / 'work' / f, D / f)
print('FROZEN', [x.name for x in D.iterdir()])
