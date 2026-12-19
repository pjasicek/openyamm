"""One-time snapshot before the local review corrections."""
from pathlib import Path
import shutil
p=Path(__file__).resolve().parents[1]
for name in ['work','review']:
    folder=p/name
    out=folder/'before_3b'
    out.mkdir()
    for f in folder.iterdir():
        if f.is_file() and f.suffix not in ('.so',):shutil.copy2(f,out/f.name)
    if name=='work':
        for k in ['scripts','textures']:shutil.copytree(p/k,out/k)
    else:shutil.copytree(folder/'s3',out/'s3')
assert (p/'review/before_3b/tier_A.png').exists()
