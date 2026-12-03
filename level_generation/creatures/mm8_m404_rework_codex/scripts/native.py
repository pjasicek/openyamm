"""Private read-through mount with only m404's 160 original BMPs restored for the native renderer."""
from common import *
import subprocess,shutil,hashlib
st=ROOT/'work/stage/roots-mounted';dst=st/'native'
if not dst.exists():subprocess.run(['cp','-al',st/'before',dst],check=True)
archive=REPO/'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
files=sorted(archive.glob('m404*.bmp'));assert len(files)==160
dest=dst/'engine/sprites';out={}
for f in files:
    d=dest/f.name.lower()
    if not d.exists():shutil.copyfile(f,d)
    assert d.read_bytes()==f.read_bytes()
    out[f.name]=hashlib.sha256(d.read_bytes()).hexdigest()
save(ROOT/'review/native-bmp-hashes.json',out)
