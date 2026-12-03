from PIL import Image,ImageDraw,ImageFont
from common import *
from pathlib import Path
import math
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
dest=P/'review/sheets';dest.mkdir(exist_ok=True)
def sheet(path,items,tile,cols,process=None):
    w,h=tile
    out=Image.new('RGB',(cols*w,math.ceil(len(items)/cols)*(h+28)),'#282d30')
    draw=ImageDraw.Draw(out)
    for i,(name,file) in enumerate(items):
        with Image.open(file) as img:
            im=img.convert('RGB')
        if process: im=process(im)
        im.thumbnail(tile,Image.Resampling.LANCZOS)
        x=i%cols*w;y=i//cols*(h+28)
        out.paste(im,(x+(w-im.width)//2,y+26));draw.text((x+7,y+3),name,font=font,fill='white')
    out.save(dest/path,quality=94)
def trim_pair(im):
    w,h=im.size
    # Keep both full-height camera subjects, removing empty outer margins of the two viewports.
    rect=(int(w*.085),int(h*.03),int(w*.415),int(h*.965))
    a=im.crop(rect);b=im.crop((rect[0]+w//2,rect[1],rect[2]+w//2,rect[3]))
    out=Image.new('RGB',(a.width+b.width,a.height));out.paste(a);out.paste(b,(a.width,0))
    return out
for start in (367,370,373):
    for name,roles in [('looks',['face','chest','standing']),('gaits',['walking','attack_melee','attack_ranged','hit'])]:
        items=[(f'{i}   {r.replace("_"," ")}',P/f'review/matched/{i}_{r}.png') for i in range(start,start+3) for r in roles]
        sheet(f'{name}-{start}.jpg',items,(430,325),len(roles),trim_pair)
for label in ['in','out']:
    for start in [367,370,373]:
        items=[(f'{start}–{start+2}   {v}   {r}',P/f'review/game/{v}/{label}/{start}_{r}.png') for r in ['standing','walking','attack_melee','attack_ranged','hit'] for v in ['before','candidate']]
        sheet(f'{label}-{start}.jpg',items,(570,265),2,lambda im: im.crop((405,373,1195,835)))
items=[(f'{i}–{i+2}   LOD {l}',P/f'review/game/candidate/out/{i}_lod{l}.png') for i in [367,370,373] for l in range(4)]
sheet('game-lods.jpg',items,(470,258),4,lambda im:im.crop((405,373,1195,835)))
items=[(f'{i}   {d} units',next((P/'review/game/distance').glob(f'*-{i}_{d}.png'))) for d in [290,720,1800] for i in range(367,376)]
sheet('game-distance.jpg', items,(205,245),9,lambda im:im.crop((620,235,980,780)))

items=[(f'{i}   {tag}',P/f'review/matched/{i}_{tag}.png') for i in (367,371,375) for tag in ('belt','boots','fidget','death','jog')]
sheet('hands-boots-reactions.jpg',items,(465,315),5)
