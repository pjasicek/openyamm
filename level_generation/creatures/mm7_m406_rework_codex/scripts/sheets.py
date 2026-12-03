"""Contact sheets of the unmodified browser and game captures. Both sides use the same framing."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]/'review'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def sheet(rows,output,size,columns):
    cw,ch=size; out=Image.new('RGB',(columns*cw,((len(rows)+columns-1)//columns)*(ch+32)),(27,30,34)); draw=ImageDraw.Draw(out)
    for i,(name,path) in enumerate(rows):
        im=Image.open(path).convert('RGB'); im.thumbnail(size,Image.Resampling.LANCZOS)
        x=i%columns*cw;y=i//columns*(ch+32); draw.text((x+10,y+5),name,fill='white',font=font)
        out.paste(im,(x+(cw-im.width)//2,y+32+(ch-im.height)//2))
    out.save(output,quality=91)
names=('Swordsman','Guard','Adventurer')
sheet([(names[i]+'  ·  '+role,root/f'shots/{t}_{a}.png') for a,role in [('standing','Standing'),('walk','Walking'),('attack','Attack'),('hit','Hit')] for i,t in enumerate('abc')],root/'tiers.jpg',(600,350),3)
sheet([(names[i]+'  ·  '+a,root/f'shots/{t}_{a}.png') for a in ('face','grip') for i,t in enumerate('abc')],root/'details.jpg',(650,365),3)
sheet([(role,root/f'shots/a_{role}.png') for role in ['offhand','feet','sprint','attack_front','attack_side','attack_back','corpse','fidget']],root/'motion.jpg',(680,385),2)
for place in ['out','in']:
    rows=[(state.title()+'  ·  '+voice,root/f'game/{v}/{place}/{state}.png') for state in ['standing','walking','attack','hit','dead'] for v,voice in [('before','December 2 baseline'),('candidate','Clan Soldier candidate')]]
    if all(path.is_file() for name,path in rows): sheet(rows,root/f'game/{place}.jpg',(670,380),2)
