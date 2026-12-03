"""Record the claimed inputs, native palettes and cooked counterparts without touching the runtime."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
files={}
for name in ('mm6_cle.glb','mm6_cle_staff.glb'):
    paths=[P/'work/before_rework'/name,repo/'assets_source/worlds/mm6/models'/name,repo/'assets_dev/worlds/mm6/models'/name]
    vals=[sha(f) for f in paths]
    assert vals[0]==vals[1]
    files.update({str(f.relative_to(repo)):v for f,v in zip(paths,vals)})
for f in [*(P.parent/'mm6_cle_claude/references_hd').glob('0*.png'),*(P.parent/'mm6_cle_claude/references_head').glob('0*.png'),
          repo/'mm9/extracted/MODELS/MODELS/EVILSORCERER.abc',P.parent/'mm9_evilsorcerer_claude/export/mm9_evilsorcerer.glb',
          P.parent/'mm6_cle_reduce_claude/hands/mpfb_hands.blend',P/'work/before_rework/actors.yml',
          repo/'assets_source/worlds/xeen/models/xeen_cle.glb']:
    files[str(f.relative_to(repo))]=sha(f)
frames=(repo/'assets_dev/engine/rendering/sprite_frame_data_common.yml').read_text()
swatches=Image.new('RGB',(3*256,286),'#292929')
palette={}
for i,tier in enumerate('ABC'):
    m=re.search(r'sprite_name: "cl'+str(i+1)+r'sta".*?palette_id: (\d+)',frames,re.S);pal=int(m[1])
    bmp=repo/'assets_source/creatures/mm6/backups/20261004/native_runtime_retired/engine/sprites/clesta0.bmp'
    colors=np.fromfile(repo/f'assets_dev/worlds/mm6/textures/pal{pal}.act',dtype=np.uint8)[:768].reshape(256,3)
    idx=np.array(Image.open(bmp));pic=colors[idx];pic[idx==0]=[41,41,41]
    palette[tier]=dict(sprite=f'cl{i+1}sta',palette=pal,tunic_median=np.median(pic[(idx>=39)&(idx<=80)],axis=0).tolist())
    im=Image.fromarray(pic); swatches.paste(im,(i*256,28))
    ImageDraw.Draw(swatches).text((i*256+8,8),f'Cleric {tier}   pal{pal}',fill='white')
swatches.save(P/'review/native_tiers.png')
(P/'work/inputs.json').write_text(json.dumps({'sha256':files,'native_tiers':palette},indent=2))

