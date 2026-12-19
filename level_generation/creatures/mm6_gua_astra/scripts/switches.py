"""Compare the viewer captures in pairs at the three switch heights."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageStat

review = Path(__file__).resolve().parents[1]/'review'
boxes = {'helmet': (498,97,541,121), 'coif': (496,140,542,171),
         'chest': (481,212,559,299), 'sleeve': (589,257,615,277)}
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
    title(31,top+240,str(748+i))
    shots = [Image.open(review/f'shots/{tier}{j}.png').convert('RGB') for j in range(4)]
    assert all(im.size == (1036,763) for im in shots)
    for j,im in enumerate(shots):
        row = data[tier+str(j)] = {key: [round(c,1) for c in ImageStat.Stat(im.crop(box)).mean]
                                    for key,box in boxes.items()}
        assert row['sleeve'].index(max(row['sleeve'])) == 2-i
        assert min(row['chest']) > 30 and row['coif'][0] > 40 and row['helmet'][0] > 90
    for level,(x,width,height) in enumerate([(100,279,450),(695,110,180),(964,70,72)]):
        for j in (0,1):
            # Helmet to soles in the fixed frontal capture. Keep breathing room around the pole.
            crop = shots[level+j].crop((293,70,660,709))
            crop = crop.resize((round(crop.width*height/615),round(crop.height*height/615)),Image.Resampling.LANCZOS)
            page.paste(crop,(x+j*width+(width-crop.width)//2,top+(470-crop.height)//2))
    draw.line((28,top+476,page.width-28,top+476),fill='#484e56')
page.save(review/'lods/tiers.png')
(review/'lods/screen.json').write_text(json.dumps(dict(boxes=boxes,rgb=data),indent=2)+'\n')
