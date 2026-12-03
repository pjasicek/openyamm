"""Create paired phase plates and reproduce the archived native walk's frame holds."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw
import yaml

P=Path(__file__).resolve().parents[1]
R=P/'review/walk_revision1'
root=P.parents[2]
native=root/'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites'
table=yaml.safe_load((root/'assets_dev/engine/rendering/sprite_frames/monsters/m353.yml').read_text())
rows=next(v for v in table.values() if isinstance(v,list))
seq=next(row for row in rows if row['sprite_name']=='m353w')
assert [e['frame_length_raw'] for e in seq['frames']]==[2]*8
canvas=Image.new('RGB',(4*270,2*212),'#303638')
native_strip=Image.new('RGB',(8*117,156),'#303638')
temp=P/'work/native_walk_frames'
temp.mkdir(exist_ok=True)
for k,frame in enumerate(seq['frames']):
    f=Image.open(P/f'work/walk_frames/{6*k:02}.png').convert('RGB')
    f.thumbnail((270,187))
    x=k%4*270;y=k//4*212
    canvas.paste(f,(x,y+21))
    ImageDraw.Draw(canvas).text((x+4,y+3),f'{k*125} ms  |  pilot / revised',fill='white')
    im=Image.open(native/(frame['texture_name']+'2.bmp'))
    assert im.mode=='P'
    alpha=Image.fromarray((np.asarray(im)!=0).astype('uint8')*255)
    palette=root/f"assets_dev/worlds/mm7/textures/pal{frame['palette_id']:03d}.act"
    im.putpalette(palette.read_bytes()[:768])
    rgb=Image.new('RGB',im.size,'#303638');rgb.paste(im.convert('RGB'),mask=alpha)
    rgb.save(temp/f'{k}.png')
    box=alpha.getbbox()
    sprite=rgb.crop(box);sprite.thumbnail((115,130))
    native_strip.paste(sprite,(117*k+(117-sprite.width)//2,130-sprite.height))
    ImageDraw.Draw(native_strip).text((117*k+6,137),f'{frame["texture_name"]}  {k}/8',fill='white')
canvas.save(R/'walk_eighths.jpg',quality=95)
native_strip.save(R/'native_eighths.png')
# Start and end are the same rendered phase. The measured clock includes any dropped display frames.
timing=json.loads((R/'viewer_timing.json').read_text());frames=np.array(timing['frames'])
dt=np.diff(frames[:,0])/1000
assert dt.max()<1 and len(dt)>40
progress=np.diff(frames[:,1])%1; rate=progress.sum()/dt.sum()
assert abs(rate-1)<.025 and np.max(np.abs(progress-dt))<.08
timing['measurement']=dict(wall_seconds=dt.sum(),cycles=progress.sum(),cycles_per_s=rate,
    frames=len(frames),median_frame_ms=1000*np.median(dt),max_frame_ms=1000*dt.max())
(R/'viewer_timing.json').write_text(json.dumps(timing,indent=1)+'\n')
