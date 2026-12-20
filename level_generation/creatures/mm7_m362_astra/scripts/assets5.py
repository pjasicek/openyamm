"""Only replace private directory entries. Leave installed inodes unchanged."""
from pathlib import Path
import os,shutil,sys
p=Path(__file__).resolve().parents[1]
src=p.parents[2]/'assets_dev'
stage_name='s6' if '--s6' in sys.argv else 's5'
root=p/'work'/stage_name/'play/work/s4/game/assets_dev'
model=Path('worlds/mm7/models')
if not root.exists():
    root.parent.mkdir(parents=True,exist_ok=True)
    stage=root.with_name('cloning')
    shutil.copytree(src,stage,symlinks=True,copy_function=os.link)
    stage.rename(root)
assert (root/model).resolve().is_relative_to(root)
def put(path,contents):
    tmp=path.with_suffix(path.suffix+'.new')
    with tmp.open('xb') as f:f.write(contents)
    tmp.replace(path)
cooked=Path(sys.argv[1])
assert (cooked/model/'mm7_m362.glb').is_file()
for f in cooked.rglob('*'):
    if f.is_file():
        path=root/f.relative_to(cooked)
        assert path.parent.resolve().is_relative_to(root)
        path.parent.mkdir(parents=True,exist_ok=True)
        put(path,f.read_bytes())
