"""One uniform magnification per exposure. Register crown to sole or crown to chin."""
from paint import B,bitmap,Image
from PIL import ImageDraw,ImageFont
# Frame centre x, first y, y just below chin or toes. Measured from the raw tours.
old=[(657,57,653),(670,186,528),(714,197,512),(703,208,488)]
new=[(631,68,656),(559,201,482),(522,182,495),(570,155,496)]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
for i,tier in enumerate('abc'):
    for j,key in enumerate(['body','front','angle','profile']):
        name=f'{4*i+j+1:02}-{tier}-{key}.png'
        w=520 if j==0 else 728
        row=Image.new('RGB',(3*w+12,776),(53,61,72))
        pen=ImageDraw.Draw(row)
        for col,what in enumerate(['Installed','Candidate','Sprite']):
            x0=col*(w+6)
            if col<2:
                with Image.open(B/'game'/('old_portraits' if not col else 'portraits')/name) as im:
                    x,top,bottom=(old if not col else new)[j]
                    assert 0<top<bottom<im.height
                    scale=(bottom-top)/700
                    left=x-w*.5*scale
                    assert left>=0 and left+w*scale<im.width
                    part=im.transform((w,736),Image.Transform.AFFINE,(scale,0,left,0,scale,top-18*scale),Image.Resampling.BICUBIC)
                row.paste(part,(x0,40))
            else:
                native=bitmap(215+i,max(0,j-1))
                native=native.crop(native.getbbox())
                if j:
                    x=[0,32,38,46][j]
                    native=native.crop((x-15,0,x+15,29))
                part=native.resize((round(700*native.width/native.height),700),Image.Resampling.NEAREST)
                row.paste(part,(x0+(w-part.width)//2,58),part)
            pen.text((x0+14,9),f'{what}   /   {tier.upper()}   /   {key}',font=font,fill='white')
        row.save(B/f'{tier}_{key}.png')
