"""Publish paired game crops and tier sheets from the untouched full-resolution captures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];r=P/'review'; src=r/'matched'; arena=r/'arena_mm7'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
roles=['standing','walking','attack_melee','attack_ranged','hit','face']
def tile(path,box=None):
    im=Image.open(path).convert('RGB');return im.crop(box) if box else im
for tier in range(358,367):
    sheet=Image.new('RGB',(1260,3*344),(34,35,38));draw=ImageDraw.Draw(sheet)
    for k,role in enumerate(roles):
        im=tile(src/f'{tier}_{role}.png');im.thumbnail((628,315))
        x=(k%2)*630;y=(k//2)*344
        sheet.paste(im,(x+(630-im.width)//2,y+26));draw.text((x+12,y+4),str(tier)+'  '+role.replace('_',' '),font=font)
    (r/'sheets').mkdir(exist_ok=True);sheet.save(r/f'sheets/tier_{tier}.jpg',quality=92)
for i in range(3):
    sheet=Image.new('RGB',(3*2*218,520),(34,35,38));d=ImageDraw.Draw(sheet)
    for k in range(3):
        tier=358+i*3+k
        for side,ver in enumerate(['before','after']):
            im=tile(next((arena/ver).glob(f'*-tier_{tier}.png')),(691,210,909,700))
            x=(2*k+side)*218;sheet.paste(im,(x,30));d.text((x+5,4),f'{tier}  {ver}',font=font)
    sheet.save(r/f'sheets/arena_{358+i*3}_{360+i*3}.jpg',quality=96)
