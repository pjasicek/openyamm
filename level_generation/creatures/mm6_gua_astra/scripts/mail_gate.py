"""Central chest, below the V and above the belt. Original sprite pixels, no resizing."""
import numpy as np,json
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def measure(path,box):
    a=np.asarray(Image.open(path).convert('RGBA').crop(box),float)
    assert a[:,:,3].min()>250
    rgb=a[:,:,:3].reshape(-1,3)
    y=rgb@[.2126,.7152,.0722]
    return dict(rgb=rgb.mean(0).round(1).tolist(),Y10_Y90=np.percentile(y,[10,90]).round(1).tolist(),box=box)
data={'01':measure(P/'references_hd/01_front.png',(415,343,615,560))}
for n,tier in enumerate('abc',748):
    data[tier]=dict(native=measure(P.parent/f'mm6_gua/native_variants/guastaa0_{n}.png',(158,101,193,138)))
    for k in ['before','after']:
        path=P/f'work/lit/{k}{tier}3.png'
        data[tier][k]=measure(path,(278,375,381,481))
    def span(k):
        lo,hi=data[tier][k]['Y10_Y90']
        return hi-lo
    assert span('after')>1.65*span('before')
from PIL import ImageDraw,ImageFont
page=Image.new('RGB',(1416,1190),(29,33,40))
draw=ImageDraw.Draw(page)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
for j,tier in enumerate('abc'):
    for i,k in enumerate(['before','after']):
        frame=Image.open(P/f'work/lit/{k}{tier}3.png').convert('RGBA').crop((114,176,568,746))
        x,y=12+j*467,35+i*578
        page.paste(frame,(x,y),frame)
        draw.text((x+10,y+8),tier.upper()+' · '+k,font=font,fill=(229,205,172))
page.save(P/'review/s4/even.png')
print(data)
(P/'review/s4/mail.json').write_text(json.dumps(data,indent=2))
