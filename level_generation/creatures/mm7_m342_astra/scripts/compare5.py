"""Pair the two in-engine captures at their original pixel scale."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

review=Path(__file__).resolve().parents[1]/'review'
font=ImageFont.truetype('DejaVuSans.ttf',16)
s6=sys.argv[1:]==['s6']
runs=[('wax','Stage 5'),('reduce','Stage 6')] if s6 else [('after','Installed'),('wax','Stage 5')]
def compare(name,shot,box,looks):
    x,y,r,b=box
    w,h=r-x,b-y
    pair=Image.new('RGB',(2*w+8,h+36),'#19212b')
    labels=ImageDraw.Draw(pair)
    for i,(prefix,title) in enumerate(runs):
        image=Image.open(review/'ingame'/f'{prefix}_{shot}')
        assert image.size==(1600,900)
        offset=i*(w+8)
        pair.paste(image.crop(box),(offset,36))
        labels.text((offset+12,8),title+'    /    '+looks,font=font,fill='#f1ebdf')
    pair.save(review/('s6' if s6 else 's5')/name)

if s6:
    compare('heads.png','look/look_02.png',(322,504,1278,706),'cc     bb     aa')
    for group in 'abc':
        compare(f'close_{group}.png',f'{group}/01-close.png',(206,414,1396,703),
                '     '.join(group+k for k in 'cba'))
    sys.exit()
compare('wax_before_after.png','look/look_02.png',(322,504,1278,706),'cc     bb     aa')
compare('close_before_after.png','a/01-close.png',(206,414,1396,703),'ac     ab     aa')
