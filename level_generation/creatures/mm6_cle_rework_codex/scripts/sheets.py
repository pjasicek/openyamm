"""Assemble the paired game and viewer captures without reframing either side."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def sheet(rows,target,width,height,columns=2):
    canvas=Image.new('RGB',(width*columns,(height+29)*((len(rows)+columns-1)//columns)), '#25262a')
    draw=ImageDraw.Draw(canvas)
    for i,(label,path) in enumerate(rows):
        im=Image.open(path).convert('RGB');im.thumbnail((width,height))
        x=i%columns*width;y=i//columns*(height+29)
        canvas.paste(im,(x+(width-im.width)//2,y+26+(height-im.height)//2))
        draw.text((x+10,y+3),label,fill='white',font=font)
    canvas.save(target)
game=p/'review/game/verified'
rows=[(label+'  ·  '+art, game/(place+'_'+art)/frame)
      for place,label,frame in [('exterior','Exterior, first view','clerics_abc.png'),
                                ('exterior','Exterior, reverse view','clerics_abc_front.png'),
                                ('interior','Interior','clerics_abc.png')]
      for art in ('before','model','sprite')]
if all(path.is_file() for name,path in rows):sheet(rows,game/'comparison.jpg',600,338,3)
shots=p/'review/shots'
if (shots/'captures.json').exists():
    table=json.loads((shots/'captures.json').read_text())
    for tier in ('Cleric A','Cleric B','Cleric C'):
        subset=[r for r in table if r['tier']==tier]
        assert len(subset)==15
        rows=[(r['file'].split('_',1)[1][:-4].replace('_',' ')+'  ·  '+r['view'],shots/r['file']) for r in subset]
        sheet(rows,shots/(tier.replace(' ','_')+'.jpg'),486,267)
