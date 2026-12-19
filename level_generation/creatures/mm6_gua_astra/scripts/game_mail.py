"""Measure the lead's New Sorpigal tour without resampling or removing dark texels."""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parents[1] / 'review/ingame'
# Stay below the broadside spike as well as the neckline, above the belt in all tours.
boxes = dict(A=(1260,500,1300,552), B=(780,500,820,552), C=(317,486,357,538))
targets = dict(A=58, B=52, C=40)

def measure(run):
    frame = Image.open(out/run/'01-close.png').convert('RGB')
    assert frame.size == (1600,900)
    row = {}
    for tier, box in boxes.items():
        rgb = np.asarray(frame.crop(box)).reshape(-1,3)
        y = rgb @ [.2126,.7152,.0722]
        row[tier] = dict(rgb=rgb.mean(0).round(2).tolist(), mean=y.mean().round(3),
                         p10=np.percentile(y,10).round(3), sd=y.std().round(3))
    print(run,row)
    return row

if __name__ == '__main__':
    runs = sys.argv[1:]
    rows = {r:measure(r) for r in runs}
    if len(runs) != 3:
        sys.exit()
    near, second, third = rows.values()
    for tier, target in targets.items():
        base = near[tier]
        assert abs(base['mean']/target-1) <= .10 and base['p10'] >= 10, tier
        for far in [second[tier],third[tier]]:
            assert abs(far['mean']/base['mean']-1) <= .08 and far['sd'] <= .5*base['sd'], tier
    rows.update({r:measure(r) for r in ('before','after','lod2','lod3')})
    (out/'mail.json').write_text(json.dumps(dict(boxes=boxes, runs=rows),indent=2)+'\n')

    sheet = Image.new('RGB',(1496,1376),'#181c22')
    draw = ImageDraw.Draw(sheet)
    def title(x,y,msg,size=17):
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
        draw.text((x,y),msg,font=font,fill='#ebd5af')
    title(24,16,'NEW SORPIGAL    /    GUARD     •     Morning light',23)
    title(968,19,'First Stage 4 export and revised guard     ·     1×')
    for j,(tier,x) in enumerate(zip('CBA',(280,751,1239))):
        left = 144+450*j
        title(left,62,dict(C='C    Dark red copper',B='B    Rose copper',A='A    Golden bronze')[tier])
        for i,run in enumerate(['after', runs[0]]):
            top = 96+347*i
            if j==0:title(24,top+145,('Before','After')[i])
            frame = Image.open(out/run/'01-close.png')
            sheet.paste(frame.crop((x-220,335,x+220,670)),(left,top))
        for i,run in enumerate(('lod2',runs[1],'lod3',runs[2])):
            top = 805+i*99
            if j==0:title(24,top+32,('LOD2 first','LOD2 final','LOD3 first','LOD3 final')[i])
            l,t,r,b = boxes[tier]
            tile = Image.open(out/run/'01-close.png').crop((l-33,t-18,r+33,b+18))
            sheet.paste(tile,(left,top))
            draw.rectangle((left+32,top+17,left+73,top+70),outline='#ebd5af')
            stats = rows[run][tier]
            title(left+130,top+30,f"Y′  {stats['mean']:.1f}     σ  {stats['sd']:.1f}")
    title(24,1268,'Mid range')
    for x,label,run in [(160,'Before','after'), (823,'After',runs[0])]:
        title(x,1268,label)
        sheet.paste(Image.open(out/run/'03-mid.png').crop((560,376,1040,524)),(x+90,1212))
    sheet.save(out/'before_after.png')
