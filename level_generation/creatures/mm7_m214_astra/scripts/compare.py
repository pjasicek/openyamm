from pathlib import Path
from PIL import Image,ImageDraw
import sys
P=Path(__file__).resolve().parents[1]
A=P/'review/stop_a'
B=P/'review/stop_b'
B.mkdir(exist_ok=True)
for name,cells in dict(
    profile=[('head',0,0,800,820),('head',1600,0,800,820)],
    gear=[('back',620,20,620,560),('back',170,1480,420,360),('hands',0,0,386,388),('details',0,390,416,390)],
    cloth=[('details',0,0,832,390),('detailed_costume',0,470,452,470),('detailed',0,0,1080,620)]).items():
    rows=[]
    for src,x,y,w,h in cells:
        tile=Image.open(A/(src+'.png')).crop((x,y,x+w,y+h))
        rows.append(tile)
    if name=='profile':
        m=Image.new('RGB',(1600,820))
        for i,r in enumerate(rows):m.paste(r,(i*800,0))
    else:
        m=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(68,68,68))
        y=0
        for r in rows:
            m.paste(r,((m.width-r.width)//2,y))
            y+=r.height
    path=P/f'work/tmp/{name}.png'
    if 'before' in sys.argv:
        m.save(path)
        continue
    wide=name!='profile'
    both=Image.new('RGB',(m.width*(2 if wide else 1),m.height*(1 if wide else 2)))
    for i,im in enumerate([Image.open(path),m]):
        x=i*m.width if wide else 0
        y=0 if wide else i*m.height
        both.paste(im,(x,y))
        ImageDraw.Draw(both).text((x+10,y+8),['A2','B'][i],fill='white')
    both.save(B/f'compare_{name}.png')
