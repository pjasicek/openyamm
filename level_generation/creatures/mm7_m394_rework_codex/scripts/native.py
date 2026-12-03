"""Re-colour the original indexed profile with each installed MM7 palette and show the gill pixels."""
from PIL import Image,ImageDraw
import numpy as np
from common import C,P,REPO,save,sha

folder=REPO/'assets_legacy/sprites_monsters_remaining_20261021/assets_dev/engine/sprites'
bmp=folder/'m394sa2.bmp'
index=np.asarray(Image.open(bmp))
result=Image.new('RGB',(960,440),(33,37,44))
d=ImageDraw.Draw(result)
rows=[]
for i,(pal,name) in enumerate([(395,'Giant Shark'),(396,'Piranha Shark'),(397,'Dragon Shark')]):
    file=REPO/f'assets_dev/worlds/mm7/textures/pal{pal}.act'
    palette=np.frombuffer(file.read_bytes(),np.uint8).reshape(256,3)
    rgb=palette[index].copy()
    rgb[index==0]=(33,37,44)
    full=Image.fromarray(rgb)
    x0,y0,x1,y1=Image.fromarray((index!=0).astype(np.uint8)).getbbox()
    body=full.crop((x0,y0,x1,y1))
    body.thumbnail((300,100),Image.Resampling.NEAREST)
    result.paste(body,((300-body.width)//2,i*140+20))
    profile=full.crop((x0+int((x1-x0)*.62),y0+int((y1-y0)*.34),x0+int((x1-x0)*.86),y0+int((y1-y0)*.77)))
    profile=profile.resize((profile.width*4,profile.height*4),Image.Resampling.NEAREST)
    profile.thumbnail((355,115),Image.Resampling.NEAREST)
    result.paste(profile,(315,i*140+12))
    skin=rgb[(index>=80)&(index<=177)]
    median=np.median(skin,axis=0).astype(int).tolist()
    d.text((650,i*140+37),f'{name}   /   pal{pal}',fill='white')
    d.text((650,i*140+58),f'Skin median RGB {median}',fill='#bbbbbb')
    rows.append(dict(name=name,palette_file=str(file.relative_to(REPO)),palette_sha256=sha(file),skin_median=median))
d.text((24,418),'Native side profile and gill area  /  m394sa2.bmp  /  nearest pixel',fill='white')
result.save(P/'review/native-profiles.png')
save(P/'review/before/native.json',dict(sprite=str(bmp.relative_to(REPO)),sha256=sha(bmp),tiers=rows,
    selected_masters={f.name:sha(f) for f in sorted((C/'mm7_m394_claude/references_hd').glob('0*.png'))}))
