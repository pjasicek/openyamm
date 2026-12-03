"""Mount the archived indexed Cleric frames and the original body in a private game control."""
from pathlib import Path
import shutil
import subprocess
p=Path(__file__).resolve().parents[1]
repo=p.parents[2]
control=p/'work/control_assets'
control.mkdir(exist_ok=True)
if not (control/'engine').exists():
    subprocess.run(['cp','-al',str(repo/'assets_dev')+'/.',str(control)],check=True)
source=repo/'assets_source/creatures/mm6/backups/20261004/native_runtime_retired/engine/sprites'
frames=sorted(source.glob('cle*.bmp'))
assert len(frames)==59
for frame in frames:
    dest=control/'engine/sprites'/frame.name
    tmp=dest.with_suffix('.private');shutil.copyfile(frame,tmp);tmp.replace(dest)
rel=Path('engine/rendering/sprite_frame_data_common.yml')
table=(repo/'assets_dev'/rel).read_text()
assert 'atlas:mm6_cle/cle' in table
dest=control/rel
tmp=dest.with_suffix('.private');tmp.write_text(table.replace('atlas:mm6_cle/cle','cle'));tmp.replace(dest)
