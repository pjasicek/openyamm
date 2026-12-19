"""Pair the two masters in the same fixed player camera."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
src=p/'work/s8/crops'
w,h=612,802
page=Image.new('RGB',(4*(w+8)+44,3*(h+65)+12),'#141a21')
pen=ImageDraw.Draw(page)
font=ImageFont.truetype('DejaVuSans-Bold.ttf',24)
for i,f in enumerate((48,51,54,58,63,72)):
    for j,(prefix,title,color) in enumerate([('7','Installed Stage 7','#a1cce3'),('new','Stage 8','#ffca72')]):
        x=10+(2*(i%2)+j)*(w+8)+(i%2)*30
        y=8+(i//2)*(h+65)
        tile=Image.open(src/f'{prefix}{f}.png').convert('RGBA')
        l,t,r,b=tile.getbbox()
        assert l>0 and t>0 and r<tile.width and b<tile.height
        tile=tile.resize((w,h),Image.Resampling.LANCZOS)
        pen.rectangle((x,y+52,x+w,y+52+h),fill='#48525c')
        page.paste(tile,(x,y+52),tile)
        pen.text((x+12,y+10),f'{f/60:.2f} s     {title}',font=font,fill=color)
page.save(p/'review/s8/player.png')
