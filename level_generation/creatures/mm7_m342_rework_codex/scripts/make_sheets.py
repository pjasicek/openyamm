"""Publish paired game crops and tier sheets from the untouched full-resolution captures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];r=P/'review'; src=r/'matched'; arena=r/'arena'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
roles=['standing','walking','attack_melee','attack_ranged','hit','face']
def tile(path,box=None):
    im=Image.open(path).convert('RGB');return im.crop(box) if box else im
import sys
(r/'sheets').mkdir(exist_ok=True)
for tier in ([] if '--arena-only' in sys.argv else range(349,358)):
    sheet=Image.new('RGB',(1260,3*344),(34,35,38));draw=ImageDraw.Draw(sheet)
    for k,role in enumerate(roles):
        im=tile(src/f'{tier}_{role}.png');im.thumbnail((628,315))
        x=(k%2)*630;y=(k//2)*344
        sheet.paste(im,(x+(630-im.width)//2,y+26));draw.text((x+12,y+4),str(tier)+'  '+role.replace('_',' '),font=font)
    (r/'sheets').mkdir(exist_ok=True);sheet.save(r/f'sheets/tier_{tier}.jpg',quality=92)
for i in range(3):
    sheet=Image.new('RGB',(3*2*218,520),(34,35,38));d=ImageDraw.Draw(sheet)
    for k in range(3):
        tier=349+i*3+k
        for side,ver in enumerate(['before','after']):
            im=tile(next((arena/ver).glob(f'*-tier_{tier}.png')),(691,210,909,700))
            x=(2*k+side)*218;sheet.paste(im,(x,30));d.text((x+5,4),f'{tier}  {ver}',font=font)
    sheet.save(r/f'sheets/arena_{349+i*3}_{351+i*3}.jpg',quality=96)
if '--arena-only' not in sys.argv:
    details=Image.new('RGB',(1040,580),'#25272a');draw=ImageDraw.Draw(details)
    for i,tag in enumerate(['look_left','look_right','look_up','look_down','left_hand','right_hand','left_foot','right_foot']):
        im=tile(src/f'349_{tag}.png');w,h=im.size
        crop=im.crop((w*.55,65,w*.93,h*.72)) if i<4 else im.crop((w*.52,0,w*.99,h))
        crop.thumbnail((258,263));x=i%4*260;y=i//4*290
        details.paste(crop,(x+(260-crop.width)//2,y+20));draw.text((x+5,y+4),tag)
    details.save(r/'sheets/349_look_hands_feet.jpg',quality=96)
