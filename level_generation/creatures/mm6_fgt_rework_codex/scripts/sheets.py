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
names=('Thug','Ruffian','Brigand')
sheet([(names[i]+'  ·  '+role,root/f'shots/{t}_{a}.png') for a,role in [('standing','Standing'),('walk','Walking'),('attack','Attack'),('hit','Hit')] for i,t in enumerate('abc')],root/'tiers.jpg',(600,350),3)
sheet([(names[i]+'  ·  '+a,root/f'shots/{t}_{a}.png') for a in ('face','shoulders','grip') for i,t in enumerate('abc')],root/'details.jpg',(650,365),3)
sheet([(role,root/f'shots/a_{role}.png') for role in ['offhand','feet','sprint','attack_front','attack_side','attack_back','fall','corpse','fidget']],root/'motion.jpg',(680,385),2)
for place in ['out','in']:
    rows=[(state.title()+'  ·  '+voice,root/f'game/{v}/{place}/{state}.png') for state in ['standing','walking','attack','hit','death','dead'] for v,voice in [('before','December 2 baseline'),('candidate','Highwayman candidate')]]
    if all(path.is_file() for name,path in rows): sheet(rows,root/f'game/{place}.jpg',(670,380),2)

clips=('Standing','Walking','Running','Sprint','Attack','Hit','Fidget','Death','Dead')
for role,title in [('socket','mace and glove'),('outfit','body and equipment')]:
    sheet([(clip+'  ·  '+title,root/f'shots/a_{role}_{clip.lower()}.png') for clip in clips],root/f'{role}.jpg',(610,345),3)
sheet([(f'LOD{level}  ·  '+label,root/f'game/{version}/out/lod/lod{level}.png') for level in range(4) for version,label in [('before','baseline'),('candidate','candidate')]],root/'game/lods.jpg',(680,385),2)
# Keep the solo actor at the same pixel scale and give the released mace room on either side.
if (root/'game/candidate/out_shadow3/run.txt').exists():
    board=Image.new('RGB',(960,3*368),(27,30,34));draw=ImageDraw.Draw(board)
    for row,clip in enumerate(('standing','death','dead')):
        for col,q in enumerate((1,3)):
            im=Image.open(root/f'game/candidate/out_shadow{q}/{clip}.png')
            w,h=im.size;im=im.crop((int(w*.30),int(h*.12),int(w*.71),int(h*.84)))
            im.thumbnail((480,335),Image.Resampling.LANCZOS)
            x=480*col;y=row*368
            draw.text((x+12,y+4),f'{clip.title()}  ·  shadow quality {q}',fill='white',font=font)
            board.paste(im,(x+(480-im.width)//2,y+32))
    board.save(root/'game/shadows.jpg',quality=92)
