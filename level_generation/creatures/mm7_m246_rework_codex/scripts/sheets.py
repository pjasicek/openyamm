"""Assemble atlas-free comparisons, preserving original screen pixels on the range sheets."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import uniform_filter
p=Path(__file__).resolve().parents[1]/'review';folder=p/'shots';meta=json.loads((folder/'index.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
def label(im,xy,s):ImageDraw.Draw(im).text(xy,s,font=font,fill='#f0f3f5')
def center(im,pos,w,h):
    im.thumbnail((w,h),Image.Resampling.LANCZOS);x,y=pos
    return (x+(w-im.width)//2,y+(h-im.height)//2)
def sideimg(row,side):
    im=Image.open(folder/row['file']).convert('RGB');w,h=im.size
    return im.crop((w//2*side+2,38,w//2*(side+1)-2,h-34))
for tier,name in enumerate(['Goblin','Hobgoblin','Goblin Lord']):
    rows=[r for r in meta['rows'] if r['tier']==tier and 'tag' in r];assert len(rows)==11
    im=Image.new('RGB',(822,44+len(rows)*307),'#24292c');label(im,(10,10),f'{name}    ·    Native palette {247+tier}             Installed MM7                       LoMM fit')
    for i,row in enumerate(rows):
        y=44+307*i;phase=row['phase'];label(im,(10,y),f'{row["tag"].title()}   ·   {row["clip"]}   {phase:.3f}')
        sprite=Image.open(p/'viewer'/row['native']).convert('RGBA');sprite=sprite.crop(sprite.getbbox())
        sprite.thumbnail((154,204),Image.Resampling.NEAREST);im.paste(sprite,(8+(154-sprite.width)//2,y+40+(204-sprite.height)//2),sprite)
        for side in [0,1]:
            crop=sideimg(row,side);xy=center(crop,(165+side*326,y+22),326,278);im.paste(crop,xy)
    im.save(p/('tier-'+str(271+tier)+'.jpg'),quality=89)
range_rows={(r['level'],r['clip'],r['pixels']):r for r in meta['rows'] if 'level' in r}
assert len(range_rows)==48
def window(im,w,h):
    x,y=im.width//2,im.height//2
    return im.crop((x-w//2,y-h//2,x+w//2,y+h//2))
def mask(im):
    a=np.asarray(im).astype(float);return a.max(2)<36
def ssim(x,y,region):
    x=x.mean(2);y=y.mean(2)
    a=uniform_filter(x,7);b=uniform_filter(y,7)
    vx=uniform_filter(x*x,7)-a*a;vy=uniform_filter(y*y,7)-b*b;cov=uniform_filter(x*y,7)-a*b
    s=(2*a*b+6.5025)*(2*cov+58.5225)/((a*a+b*b+6.5025)*(vx+vy+58.5225))
    return float(s[region].mean())
scores=[]
for clip in ['Standing','Attack']:
    for shadow in [False,True]:
        im=Image.new('RGB',(1680,4*580+50),'#24292c')
        label(im,(12,10),f'Hobgoblin · {clip} · '+('shadow' if shadow else 'colour')+'   |   Installed / fit at each range')
        for lod in range(4):
            x=0;y=50+580*lod
            for px,w in [(450,480),(180,225),(72,125)]:
                row=range_rows[(lod+4*shadow,clip,px)]
                label(im,(x+6,y),f'LOD {lod}    {px} px')
                for side in [0,1]:
                    height=min(int(px*1.22)+20,546);v=window(sideimg(row,side),w,height)
                    im.paste(v,(x+side*w,y+28));ImageDraw.Draw(im).text((x+side*w+4,y+29),'fit' if side else 'installed',font=small,fill='white')
                    if shadow:
                        m=mask(v);base=mask(window(sideimg(range_rows[(4,clip,px)],side),w,height))
                        colour=np.array(window(sideimg(range_rows[(lod,clip,px)],side),w,height),dtype=float)
                        full=np.array(window(sideimg(range_rows[(0,clip,px)],side),w,height),dtype=float)
                        scores.append(dict(clip=clip,lod=lod,pixels=px,revision=['before','candidate'][side],mask_pixels=int(m.sum()),silhouette_iou=float((m&base).sum()/(m|base).sum()),foreground_ssim=ssim(colour,full,m|base)))
                x+=2*w+4
        im.save(p/(('shadow-' if shadow else 'lod-')+clip.lower()+'.jpg'),quality=87)
(p/'after/lod-images.json').write_text(json.dumps(dict(body=meta['sha'],method='Same side versus its own LOD0. Shadow foreground <36 RGB after JPEG. Colour 7px box SSIM over union of silhouettes. Nominal height from 1.706 m frontal plane.',rows=scores),indent=2))
