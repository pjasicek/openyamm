"""Make the contact sheets for inspecting the real game and fixed-camera viewer captures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
root=Path(__file__).resolve().parents[1]
rev=root/'review';out=rev/'sheets';out.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def sheet(name,rows,cols,w,h):
    pic=Image.new('RGB',(cols*w,((len(rows)+cols-1)//cols)*(h+28)),(29,32,34))
    pen=ImageDraw.Draw(pic)
    for i,(label,path,side) in enumerate(rows):
        im=Image.open(path).convert('RGB')
        if side=='right':im=im.crop((im.width//2,0,im.width,im.height))
        if side=='centre':
            y=int(im.height*.1); im=im.crop((int(im.width*.08),y,int(im.width*.92),int(im.height*.91)))
        im.thumbnail((w-3,h-2),Image.Resampling.LANCZOS)
        x=i%cols*w;y=i//cols*(h+28)
        pic.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2));pen.text((x+7,y+h+1),label,font=font,fill='white')
    pic.save(out/(name+'.jpg'),quality=92,optimize=True)
roles=['Standing','Walking','Running','Jog','Sprint','Attack','Hit','Fidget','Death','Dead']
views=['front','side','back','three-quarter']
for t in 'abc':
    sheet('poses-'+t,[(r+' · '+v,rev/'shots'/f'{t}_{r}-{v}.png','right') for r in roles for v in views],4,220,220)
sheet('grips',[(t.upper()+' · '+r,rev/'shots'/f'{t}_grip-{r}.png','right') for r in roles for t in 'abc'],3,290,226)
sheet('tiers',[(t.upper()+' · '+r,rev/'shots'/f'{t}_{r}.png','right') for r in ('standing','face','grip','attack','hit') for t in 'abc'],3,350,285)
for place in ('out','in'):
    sheet('game-'+place,[(v.title()+' · '+r,rev/'game'/v/place/(r+'.png'),'centre')
             for r in ('standing','walking','attack_melee','attack_ranged','hit','dead') for v in ('before','candidate')],2,660,350)
for dist in (505,2500):
    sheet('lod-'+str(dist),[(v.title()+' · LOD '+str(j),rev/'game'/v/'out'/f'distance-{dist}-lod{j}.png','centre')
          for j in range(4) for v in ('before','candidate')],2,660,350)
for role in ('Attack','Walking','Running','Jog','Sprint'):
    frames=sorted((root/'work/frames'/role).glob('*.jpg'))
    if frames:sheet('motion-'+role,[(f'{i/24:.2f} s',frames[i],None) for i in range(0,len(frames),5)],3,420,190)
