"""Paired measurements of the same pixels on both finished shape sheets."""
import csv
from PIL import Image, ImageDraw, ImageFont
from view import P, OUT, np

hue = OUT.name=='stopB3'
stages = ('stopB2','stopB3') if hue else ('stopB','stopB2')
old, new = (Image.open(P/'review'/stage/'shape.jpg') for stage in stages)
assert old.size == new.size
boxes = [
    ('Thigh', (216,1278,259,1320), (210,348,248,390), [('Y',58,93)]),
    ('Face', (156,1085,220,1123), (156,163,201,200), [('R/B',2.21,1.55),('S',.55,.40)]),
    ('Helmet', (156,1043,210,1065), (152,122,208,151), [('Y',103,38)]),
    ('Club', (510,1197,598,1227), (510,252,598,282), [('S',.42,.29)]),
]
if hue:
    boxes = [
        ('Thigh', *boxes[0][1:3], [('R/G',1.36,1.40),('G/B',1.26,1.48),('R/B',1.71,2.07)]),
        ('Upper back',(1616,1064,1656,1096),(1664,177,1700,208),[('R/G','',''),('G/B',1.26,1.50)]),
        ('Face', *boxes[1][1:3], [('R/G',1.44,1.27),('G/B','','')]),
        ('Club', *boxes[3][1:3], [('R/G',1.22,1.12),('G/B',1.08,1.17)]),
        ('Bare oak',(515,1207,565,1225),(536,264,584,282),[('R/G','',''),('G/B','','')]),
    ]

def measure(crop):
    rgb = np.asarray(crop, float).reshape(-1,3)
    if hue:
        y = rgb@[.2126,.7152,.0722]
        r,g,b = rgb[y>=np.percentile(y,40)].T
        assert min(b.min(),g.min())>0
        return {'R/G':np.median(r/g),'G/B':np.median(g/b),'R/B':np.median(r/b),
                'Y mean':y.mean(),'Y sigma':y.std()}
    return {'Y':np.median(rgb@[.2126,.7152,.0722]), 'R/B':rgb[:,0].sum()/rgb[:,2].sum(),
            'S':np.mean(np.ptp(rgb,1)/np.maximum(rgb.max(1),1))}

page = Image.new('RGB',(1010,58+193*len(boxes)),'#202733')
draw = ImageDraw.Draw(page)
font = ImageFont.truetype('DejaVuSans.ttf',20)
for x, name in zip([20,154,440,726],['Shape',*[s.replace('stop','STOP ') for s in stages],'Sprite']):
    draw.text((x,14),name,'#ffce87',font)
with (OUT/'boxes.csv').open('w') as stream:
    writer = csv.writer(stream)
    writer.writerow(['part','metric',*stages,'sprite','model_xyxy','sprite_xyxy','lead_'+stages[0],'lead_sprite'])
    for row,(name,model,reference,items) in enumerate(boxes):
        y = 55+row*193
        draw.text((20,y+48),name,'white',font)
        crops = [old.crop(model), new.crop(model), new.crop(reference)]
        assert old.crop(reference).tobytes() == crops[-1].tobytes()
        stats = list(map(measure,crops))
        if hue:
            rg,gb = ((1.38,1.42),(1.42,1.48)) if row<2 else (
                ((1.32,1.36),(1.28,1.34)) if name=='Face' else ((1.13,1.17),(1.15,1.20)))
            for key,limits in [('R/G',rg),('G/B',gb)]:
                assert limits[0]<=stats[1][key]<=limits[1],(name,key,stats[1])
            for key in ('Y mean','Y sigma'):
                assert abs(stats[1][key]-stats[0][key])<.3
                writer.writerow([name,key,*[round(d[key],3) for d in stats],model,reference,'',''])
        for key,b,s in items:
            writer.writerow([name,key,*[round(d[key],3 if hue else 2) for d in stats],model,reference,b,s])
        for x,crop,d in zip([154,440,726],crops,stats):
            scale = min(260/crop.width,140/crop.height)
            page.paste(crop.resize(tuple(round(i*scale) for i in crop.size),Image.Resampling.NEAREST),(x,y))
            draw.text((x,y+145),'   '.join(f'{key} {d[key]:.2f}' for key,_,_ in items[:2]),'white',font)
page.save(OUT/'boxes.png')
