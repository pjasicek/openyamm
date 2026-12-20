"""Crop native tour screenshots. Frame numbers are selected visually within a single strike."""
from photos import sheet, Image, ImageDraw, ImageFont, P
import sys
run,box,keys,output=sys.argv[1:5]
shoulders='s6' in sys.argv
def crop(k,title):
    src=P/'review/ingame'/run/f'strike_{k:03}.png'
    with Image.open(src) as image:
        assert image.size==(1600,900)
        c=image.crop(tuple(map(int,box.split(',')))).convert('RGB')
    w,h=c.size
    panel=Image.new('RGB',(2*w+8,2*h+68),'#191e25')
    panel.paste(c.resize((2*w,2*h),Image.Resampling.NEAREST),(4,64))
    draw=ImageDraw.Draw(panel)
    draw.text((24,13),title,fill='#e8f1fa',font=ImageFont.truetype('DejaVuSans-Bold.ttf',28))
    draw.text((2*w-18,19),f'2×   /   {src.stem}',anchor='ra',fill='#abcdd8',font=ImageFont.truetype('DejaVuSans.ttf',20))
    return panel
titles=['Follow-through']*3 if shoulders else ['Wind-up','Impact','Follow-through']
cells=[crop(k,label) for k,label in zip(map(int,keys.split(',')),titles,strict=True)]
sheet(cells,1 if shoulders else 3).save(P/'review'/('s6' if shoulders else 's5b')/output)
