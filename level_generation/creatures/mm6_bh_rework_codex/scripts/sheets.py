from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1];r=P/'review';shots=r/'shots'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def table(rows,target,w,h):
    sheet=Image.new('RGB',(len(rows[0])*w,len(rows)*(h+36)),(30,34,40));d=ImageDraw.Draw(sheet)
    for i,row in enumerate(rows):
        for j,(label,path) in enumerate(row):
            im=Image.open(path).convert('RGB');im.thumbnail((w,h),Image.Resampling.LANCZOS)
            x,y=j*w,i*(h+36);sheet.paste(im,(x+(w-im.width)//2,y+36+(h-im.height)//2))
            d.text((x+12,y+5),label,font=font,fill='white')
    sheet.save(r/target,quality=91)
names=['Flying Eye','Terrible Eye','Maddening Eye']
for title,items in [('roles',[('Standing','standing_three-quarter'),('Walking','walking_side'),('Attack at contact','attack_melee_three-quarter'),('Hit','hit_three-quarter')]),
                    ('details',[('Cast at release','cast_head-close-up'),('Chin and tendrils','standing_underside'),('Jaw and teeth','attack_melee_head-close-up')])]:
    table([[(names[i]+'  ·  '+name,next(shots.glob(f'bh_{tier}_{key}_*.png'))) for name,key in items] for i,tier in enumerate('abc')],title+'.jpg',640,390)
table([[(desc.replace('_',' ')+'  ·  '+label,next(shots.glob(desc+'_socket_'+key+'_*'))) for key,label in [('attack_ranged','Ranged release'),('cast','Cast')]] for desc in ['BBeholder_A','BBeholder_B','BBeholder_C','Xeen_Eye_A','Xeen_Eye_B']],'pupil.jpg',640,390)
table([[(w.upper()+'  ·  '+v,r/f'game/{w}_{v}/01-tiers.png') for v in ('before','after')] for w in ('mm6','xeen')],'game/consumers.jpg',900,507)
table([[(w.upper()+'  ·  '+label,r/f'game/{w}/death/{name}.png') for label,name in [('Living','living'),('Disintegration','breakup'),('After landing','settled')]] for w in ('mm6','xeen')],'game/death.jpg',640,360)
release=[('MM6  ·  Maddening Eye','mm6',[12,16,20]),('Xeen  ·  standard attacks','xeen',[16,21,24]),('Xeen B  ·  spell fixture','xeen_cast_fixture',[16,21,22])]
import re
release_rows=[]
for label,world,frames in release:
    folder=r/f'game/{world}/release'
    times=dict(re.findall(r'(frame_\d+.png) \(trace t=([\d.]+)\)',(folder/'frames.log').read_text()))
    release_rows.append([(label+'  ·  '+times[name]+' s',folder/name) for name in (f'frame_{j:03}.png' for j in frames)])
table(release_rows,'game/releases.jpg',640,360)
