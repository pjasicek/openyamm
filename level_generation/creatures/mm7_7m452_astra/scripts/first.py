"""Game tour crops registered by crown and chin. One uniform scale per view."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
out=Image.new("RGB",(1320,864),'#25272c')
draw=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
for i,title in enumerate(['Installed  /  439','A4  /  flat materials','Native  /  7m452']):
    draw.text((i*440+21,13),title,font=font,fill='white')
for j,(x,top,base) in enumerate([(811,363,534),(809,370,612),(830,363,530),(861,371,600),(712,90,390),(1537,90,390)]):
    file=P/'review/lead_native/head.png' if j>3 else P/'work/tmp'/f'0{j+1}-guard.png'
    h=(base-top)/189
    im=Image.open(file).convert('RGB')
    box=(x-220*h,top-83*h,x+220*h,top+327*h)
    if j>3:
        # Keep the second native row out of the crop.
        im=im.crop((0,0,im.width,565))
    im=im.transform((440,410),Image.Transform.EXTENT,box,Image.Resampling.NEAREST if j>3 else Image.Resampling.BICUBIC,fillcolor=(105,105,105))
    out.paste(im,((j%2 if j<4 else 2)*440,44+(j//2 if j<4 else j-4)*410))
out.save(P/'review/stop_a/first.png')
