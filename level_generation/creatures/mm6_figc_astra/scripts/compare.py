"""Show both packed masters at matched magnification and at the 3 m review camera."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw

P=Path(__file__).resolve().parents[1]
# Match all three close-ups at 1.92 px per mm. Leave the game-scale view at one pixel per pixel.
panels=[('Shoulder','ashoulder',(155,40,795,626),640),
        ('Helmet','aface',(74,62,842,843),576),
        ('Greave','agreave',(149,120,524,730),360),
        ('Game size    /    3 m','a3',(68,146,410,732),342)]
page=Image.new('RGB',(sum(w+4 for *_,w in panels)+4,2*638+4),'#161a20')
draw=ImageDraw.Draw(page)
label=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
text=ImageFont.truetype('DejaVuSans.ttf',18)
for i,(stage,folder) in enumerate([('4b',P/'work/s4b/work/lit'),('4c',P/'work/lit')]):
    x,y=4,i*638+4
    for title,key,bounds,width in panels:
        path=folder/(key+'.png')
        if not i and key=='agreave':
            path=P/'work/lit/4b_agreave.png'
        image=Image.open(path).convert('RGBA')
        if key=='a3':
            l,t,r,b=image.getbbox()
            assert bounds[0]<l<r<bounds[2] and bounds[1]<t<b<bounds[3]
        crop=image.crop(bounds).resize((width,586),Image.Resampling.LANCZOS)
        draw.text((x+15,y+10),stage,font=label,fill='#efbd78' if not i else '#9dddc9')
        draw.text((x+61,y+10),title,font=text,fill='#e8ebee')
        draw.rectangle((x,y+44,x+width-1,y+629),fill='#2b3038')
        page.paste(crop,(x,y+44),crop)
        x+=width+4
page.save(P/'review/s4c/steel.png')
