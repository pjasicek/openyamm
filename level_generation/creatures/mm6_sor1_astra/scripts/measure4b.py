"""Use the lead's fixed boxes for every same-pose in-game comparison."""
import colorsys,json,runpy,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
review=Path(__file__).resolve().parents[1]/'review'
game=review/'ingame'
sys.argv[1:]=['after2']
lead=runpy.run_path(str(review/'inputs/luma_new.py'))
boxes,box=lead['C'],lead['box']
# Separate checks on the centre of the engraving and the first left leaf below it.
# The lead's original boxes, including B on the beard, stay in the results.
for t,neck,wing,leaf,beard in [
    ('A olive',(1277,499),(1195,486),(1268,510),(1279,477)),
    ('B red',(800,499),(739,493),(788,510),(800,475)),
    ('C purple',(323,484),(399,477),(308,495),(323,460))]:
    boxes[t].update(necklace=box(*neck,10,4),rim=box(*wing,4,4),
                    leaf=box(*leaf,4,6),beard=box(*beard,6,4))
boxes['B red']['cheek']=(811,448,817,456)
def measure(image,box):
    rgb=np.array(image.crop(box),float).reshape(-1,3).mean(0)
    hue,sat,_=colorsys.rgb_to_hsv(*rgb)
    return dict(rgb=rgb.round(1).tolist(),Y=round(rgb@[.2126,.7152,.0722],2),S=round(sat,4),H=round(360*hue,2))
results={}
for run in ['after']+sorted(f.name for f in game.glob('after2_round*'))+['after2']:
    im=Image.open(game/run/'01-close.png').convert('RGB')
    assert im.size==(1600,900)
    results[run]={t[0]:{key:measure(im,b) for key,b in crop.items()} for t,crop in boxes.items()}
for t in 'ABC':
    for k,q in results['after2'][t].items():
        old=results['after'][t][k]
        print(t,f"{k:7} {q['Y']:5.1f} {q['S']:.3f} {q['H']:6.2f} {q['H']-old['H']:+5.2f}   {q['rgb']}")
out=review/'s4b'
(out/'colour.json').write_text(json.dumps(results,indent=2)+'\n')
(out/'boxes.json').write_text(json.dumps(boxes,indent=2)+'\n')
marks=ImageDraw.Draw(im)
for row in boxes.values():
    for k,(x,y,u,v) in row.items():
        marks.rectangle((x-1,y-1,u,v),outline='yellow' if k in ('necklace','rim','leaf','beard','cheek') else 'cyan')
im.crop((120,370,1390,725)).resize((2540,710),Image.Resampling.NEAREST).save(out/'samples.png')
for tier,row in results['after2'].items():
    for fields,lo,hi,h1,h2 in [
        ('necklace rim leaf bracer belt claw',.62,.72,36,42),
        ('face hand',.40,.46,18,23),('hair beard',.38,.48,22,30),('shaft',.58,.66,0,360)]:
        for key in fields.split():
            v=row[key]
            assert lo<=v['S']<=hi and h1<=v['H']<=h2,(tier,key,v)
    for k in ('chest','skirt','sleeve'):
        old=results['after'][tier][k]
        if tier=='C':assert 3<=row[k]['H']-old['H']<=5
        else:assert old==row[k]
    if tier in 'AB':
        assert all(125<=row[k]['Y']<=150 for k in ('bracer','belt'))
        assert abs(row['hand']['Y']/row.get('cheek',row['face'])['Y']-1)<.10
    assert row['shaft']['Y']<row['claw']['Y'] and row['shaft']['H']<row['claw']['H']
a,b,c=[results['after2'][k] for k in 'ABC']
assert 138<=a['face']['Y']<=150 and 112<=c['face']['Y']<=124
assert 120<=a['claw']['Y']<=145 and 45<=b['hair']['Y']<=55
print('Game colour checks passed.')
