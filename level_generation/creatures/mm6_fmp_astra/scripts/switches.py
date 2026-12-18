"""Compare the viewer captures in pairs at the three switch heights."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageStat

review = Path(__file__).resolve().parents[1]/'review'
boxes = {'cap': (505,87,532,95), 'apron': (502,337,533,465), 'face': (503,127,532,140),
         'bodice': (485,218,553,265), 'hair': (486,115,493,126), 'hand': (420,386,425,400)}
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
    title(31,top+240,str(789+i))
    shots = [Image.open(review/f'shots/{tier}{j}.png').convert('RGB') for j in range(4)]
    assert all(im.size == (1036,763) for im in shots)
    for j,im in enumerate(shots):
        row = data[tier+str(j)] = {key: [round(c,1) for c in ImageStat.Stat(im.crop(box)).mean]
                                    for key,box in boxes.items()}
        assert row['face'][0] > 110 and row['hair'][0] < row['face'][0]*.6, row
        for part in ('cap','apron'):
            r,g,b = row[part]
            assert min(r,g,b)>35 and (max(r,g,b)-min(r,g,b)<27, b>r+30, r>b+50)[i], row
    for level,(x,width,height) in enumerate([(100,279,450),(695,110,180),(964,70,72)]):
        for j in (0,1):
            # The fixed frontal capture measures 614 px from cap to soles.
            crop = shots[level+j].crop((351,70,685,702))
            crop = crop.resize((round(crop.width*height/614),round(crop.height*height/614)),Image.Resampling.LANCZOS)
            page.paste(crop,(x+j*width+(width-crop.width)//2,top+(470-crop.height)//2))
    draw.line((28,top+476,page.width-28,top+476),fill='#484e56')
page.save(review/'lods/tiers.png')
rear = Image.new('RGB',(page.width,526),'#1c2026')
draw = ImageDraw.Draw(rear)
title(28,16,'A    /    Ponytail and bow at 450, 180 and 72 px')
for level,(x,width,height) in enumerate([(100,279,450),(695,110,180),(964,70,72)]):
    for j in (0,1):
        im = Image.open(review/f'shots/rear{level+j}.png').convert('RGB')
        crop = im.crop((345,52,691,703))
        crop = crop.resize((round(crop.width*height/614),round(crop.height*height/614)),Image.Resampling.LANCZOS)
        rear.paste(crop,(x+j*width+(width-crop.width)//2,44+(480-crop.height)//2))
rear.save(review/'lods/rear.png')
(review/'lods/screen.json').write_text(json.dumps(dict(boxes=boxes,rgb=data),indent=2)+'\n')
