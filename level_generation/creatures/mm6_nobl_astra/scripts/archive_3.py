"""Preserve the accepted stage 2b rig, takes and clay comparisons once."""
from pathlib import Path
import shutil
p=Path(__file__).resolve().parents[1]
for directory in (p/'work',p/'review'):
    dest=directory/'before_3'
    if dest.exists():continue
    dest.mkdir()
    for path in directory.iterdir():
        if path.suffix in ('.glb','.npz','.json','.blend','.png','.csv','.txt'):
            shutil.copy2(path,dest/path.name)
    if directory.name=='work':shutil.copytree(p/'scripts',dest/'scripts')
assert (p/'work/before_3/candidate.glb').is_file()
