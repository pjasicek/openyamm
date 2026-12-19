"""Compare the viewer captures in pairs at the three switch heights."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageStat

review = Path(__file__).resolve().parents[1]/'review'
boxes = {'hair': (508,86,528,94), 'face': (508,123,528,136),
         'chest': (480,207,555,252), 'hand': (415,383,423,404)}
page = Image.new('RGB',(1164,1510),'#1c2026')
draw = ImageDraw.Draw(page)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
def title(x, y, text):
    draw.text((x,y),text,fill='#ebd5af',font=font)
for x, label in [(28,'Tier'),(119,'LOD 0  /  1     ·     450 px'),(700,'LOD 1  /  2     ·     180 px'),(946,'LOD 2  /  3   ·   72 px')]:
    title(x,16,label)
data = {}
for i, tier in enumerate('abc'):
    top = 52+485*i
    title(42,top+215,tier.upper())
    title(31,top+240,str(798+i))
    shots = [Image.open(review/f'shots/{tier}{j}.png').convert('RGB') for j in range(4)]
    assert all(im.size == (1036,763) for im in shots)
    for j,im in enumerate(shots):
        row = data[tier+str(j)] = {key: [round(c,1) for c in ImageStat.Stat(im.crop(box)).mean]
                                    for key,box in boxes.items()}
        r,g,b = row['chest']
        assert min(r,g,b) > 30 and row['face'][0] > 80 and row['hair'][0] > 30
        assert (g > max(r,b)+5, max(r,g,b)-min(r,g,b) < 15, r > max(g,b)+25)[i], row
    for level,(x,width,height) in enumerate([(100,279,450),(695,110,180),(964,70,72)]):
        for j in (0,1):
            # The fixed frontal capture measures 612 px from hair to soles.
            crop = shots[level+j].crop((351,70,685,702))
            crop = crop.resize((round(crop.width*height/612),round(crop.height*height/612)),Image.Resampling.LANCZOS)
            page.paste(crop,(x+j*width+(width-crop.width)//2,top+(470-crop.height)//2))
    draw.line((28,top+476,page.width-28,top+476),fill='#484e56')
page.save(review/'lods/tiers.png')
(review/'lods/screen.json').write_text(json.dumps(dict(boxes=boxes,rgb=data),indent=2)+'\n')
