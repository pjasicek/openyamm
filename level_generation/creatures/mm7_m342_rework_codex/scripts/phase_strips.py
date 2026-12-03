"""Publish every candidate walk phase in order, and the crossing from the last cycle into the next."""
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
for name,indices in [(f'walk_phases_{g+1}',list(range(g*12,(g+1)*12))) for g in range(4)]+[('walk_wrap',list(range(42,48))+list(range(6)))]:
    out=Image.new('RGB',(6*166,2*312),'#242529');dr=ImageDraw.Draw(out)
    for k,j in enumerate(indices):
        im=Image.open(p/f'work/walk_frames/{j:02}.png').convert('RGB');w,h=im.size
        # The right viewport is the candidate. Keep the whole actor, including shoes, on the same fixed crop.
        im=im.crop((w*.75-h*.24,0,w*.75+h*.24,h));im.thumbnail((166,286))
        x=k%6*166;y=k//6*312;out.paste(im,(x+(166-im.width)//2,y+20));dr.text((x+4,y+3),f'{j:02}/48',fill='white')
    out.save(p/f'review/walk/{name}.jpg',quality=95)
