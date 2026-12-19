"""Compare the viewer captures in pairs at the three switch sizes."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageStat

review = Path(__file__).resolve().parents[1]/'review'
boxes = {'helmet': (500,125,535,140), 'collar': (495,199,541,231),
         'right': (479,292,511,319), 'left': (526,290,546,319), 'sleeve': (421,266,451,303)}
page = Image.new('RGB',(1164,2000),'#1c2026')
draw = ImageDraw.Draw(page)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
def title(x, y, text):
    draw.text((x,y),text,fill='#ebd5af',font=font)
for x, label in [(28,'Tier'),(119,'LOD 0  /  1     ·     450 px'),(700,'LOD 1  /  2     ·     180 px'),(946,'LOD 2  /  3   ·   72 px')]:
    title(x,16,label)
data = {}
for i, tier in enumerate('abcw'):
    top = 52+485*i
    title(42,top+215,tier.upper())
    title(31,top+240,'walk' if tier=='w' else str(212-i))
    names = ['walk','walk1','walk2','walk3'] if tier=='w' else [tier+str(j) for j in range(4)]
    shots = [Image.open(review/f'shots/{name}.png').convert('RGB') for name in names]
    assert all(im.size == (1036,763) for im in shots)
    for j,im in enumerate(shots if tier!="w" else []):
        row = data[tier+str(j)] = {key: [round(c,1) for c in ImageStat.Stat(im.crop(box)).mean]
                                    for key,box in boxes.items()}
        right,left = row['right'],row['left']
        assert right[0]>right[2] and left[0]>left[1],(tier,j,row)
        assert abs(right[0]-left[0])+abs(right[1]-left[1])+abs(right[2]-left[2]) > 12,(tier,j,row)
    for level,(x,width,height) in enumerate([(100,279,450),(695,110,180),(964,70,72)]):
        for j in (0,1):
            # Fixed camera, same pixels per metre for both sides of each switch.
            rect,height0 = ((384,111,741,728),590) if tier=='w' else ((338,98,694,708),581)
            # Match lod_render.py's 15 percent framing margin around the posed actor.
            height0 *= 1.15
            crop = shots[level+j].crop(rect)
            crop = crop.resize((round(crop.width*height/height0),round(crop.height*height/height0)),Image.Resampling.LANCZOS)
            page.paste(crop,(x+j*width+(width-crop.width)//2,top+(470-crop.height)//2))
    draw.line((28,top+476,page.width-28,top+476),fill='#484e56')
page.save(review/'lods/tiers.png')
(review/'lods/screen.json').write_text(json.dumps(dict(boxes=boxes,rgb=data),indent=2)+'\n')
