"""Lay out unscaled perspective renders of the exported tiers and their own staff LODs."""
from inputs import *
from PIL import ImageDraw,ImageFont
src=P/'work/s4/shots'
dest=P/'review/s4'
ink='#f3e7d0'
def label(x,y,t,size=17):
    d.text((x,y),t,font=ImageFont.truetype('DejaVuSans-Bold.ttf',size),fill=ink)
def tile(key,x,y):
    image=Image.open(src/f'{key}.png')
    a,b,c,e=image.getbbox()
    assert a>0 and b>0 and c<image.width and e<image.height
    page.paste(image,(x,y),image.getchannel('A'))
def new(w,h):
    global page,d
    page=Image.new('RGB',(w,h),'#20252c')
    d=ImageDraw.Draw(page)

for i in [0,2]:
    new(1460,1164)
    for r,tier in enumerate('abcd'[i:i+2]):
        y=10+r*577
        label(12,y,f'{tier.upper()}     ·     4.43 m     /     450 px')
        label(808,y,'11.07 m     /     180 px')
        label(1180,y,'27.68 m     /     72 px')
        for x,level,size in [(12,0,450),(405,1,450),(805,1,180),(964,2,180),(1182,2,72),(1282,3,72)]:
            label(x,y+24,f'LOD {level}',14)
            tile(f'{tier}{level}_{size}',x,y+50+(513-round(size*1.14))//2)
    page.save(dest/f'switches_{"ab" if i==0 else "cd"}.png')
    new(1136,792)
    for x,tier in zip([12,579],'abcd'[i:i+2]):
        label(x,18,f'Mage {tier.upper()}    ·    LOD 0    /    3.16 m')
        tile(f'{tier}0_630',x,53)
    page.save(dest/f'near_{"ab" if i==0 else "cd"}.png')
times=dict(Standing=0,Walking=.28,Jog=.19,Running=.07,Fidget=1.25,Attack=.98,Cast=.98,Hit=.24,Death=.72,Dead=0)
for i in (0,5):
    new(1776,535)
    for j,key in enumerate(list(times)[i:i+5]):
        x=12+j*353
        label(x,16,f'{key}   /   {times[key]:.2f} s')
        image=Image.open(src/f'{key}.png')
        a,b,c,e=image.getbbox()
        assert a>0 and b>0 and c<image.width and e<image.height and c-a<330
        region=image.crop((a,0,c,image.height))
        page.paste(region,(x+(338-c+a)//2,47),region.getchannel('A'))
    page.save(dest/('actions.png' if i else 'movement.png'))
