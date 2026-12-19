"""Close and full-figure checks on the actual three local GLB trials."""
from reels6 import Player, P, Image, ImageDraw, font, np
from pathlib import Path
w=P/'work/s7'
cases=[('Face','Standing',0,8,(.005,-.05,1.66,.35)),
       ('Shoulder + elbow','Attack',.45,-128,(-.13,.24,1.4,.58)),
       ('Knees','Cast',.8,-12,(.0,-.4,.36,.78))]
cases.extend((k,'Standing',0,angle,(-.055,-.05,.94,2.1)) for k,angle in [('Front',0),('Side',90),('Back',180)])
width,height=450,535
sheet=Image.new('RGB',(width*6+147,4*height+131),'#101a24')
d=ImageDraw.Draw(sheet)
d.text((24,12),'FREE HAVEN    /    MAGE     •     07     /     Close mesh trials',font=font(31,True))
d.text((1670,19),'Same base maps and animation    /    Staff hidden to expose the grip',font=font(22))
for j,(label,role,t,*_) in enumerate(cases):
    x=147+j*width
    d.rectangle((x,65,x+width-7,124),fill='#1d4050')
    d.text((x+15,83),label+(f'  /  {role} {t:.2f} s' if t else ''),font=font(21,True))
for i,n in enumerate([11988,10000,9000,8000]):
    a=Player(P/'export/mm6_pmn2_astra.glb' if not i else w/f'trial{n}.glb')
    y=131+i*height
    d.rectangle((0,y,140,y+height-7),fill='#234e49' if i else '#344050')
    d.text((13,y+height//2-39),'TRIAL' if i else 'SOURCE',font=font(18,True))
    d.text((13,y+height//2-5),f'{len(a.tri):,}',font=font(27,True))
    for j,(_,role,t,angle,camera) in enumerate(cases):
        tile=a.render(a.pose(role,t),angle,camera,(width-7,height-7),2,3.2)
        sheet.paste(tile,(147+j*width,y))
sheet.save(P/'review/s7/lod0.png')
