"""Use the lead's original sample boxes, supplementing luma.py with HSV hue and differences."""
from pathlib import Path
import colorsys,sys,json
import numpy as np
from PIL import Image
review=Path(__file__).resolve().parents[1]/'review'
pre=sys.argv[1]
def parse(path):
    table={}
    for line in path.read_text().splitlines()[1:]:
        name,*values=line.replace('/',' ').split()
        table[name]=np.array(values,float).reshape(-1,3)
    assert len(table)==9
    return table
old=parse(review/'inputs/luma_before.txt')
rows=parse(review/f's4/luma_{pre}.txt')
result={}
from PIL import ImageDraw
sheet=Image.new('RGB',(3*276,3*284),(25,32,40))
labels=ImageDraw.Draw(sheet)
for run in 'abc':
    a=np.asarray(Image.open(review/f'ingame/{pre}_{run}/01-close.png').convert('RGB'))
    for i,x in zip('cba',[344,799,1261]):
        name=run+i
        col,row='abc'.index(i),'abc'.index(run)
        sheet.paste(Image.fromarray(a[420:682,x-138:x+138]),(276*col,284*row+22))
        labels.text((276*col+7,284*row+4),f'm342_{name}     pal{343+3*row+col}',fill='#efe9dd')
        cheek=a[482:494,x-6:x+6].mean((0,1))
        hue,sat,_=colorsys.rgb_to_hsv(*(cheek/255))
        lum=cheek@[.2126,.7152,.0722]
        dress,sleeve=rows[name][:2]
        dl=100*(dress[0]/old[name][0,0]-1)
        ds=dress[1]-old[name][0,1]
        ok=abs(dl)<=10 and abs(ds)<=.08001 and 4<=dress[2]<=8 and 175<=sleeve[0]<=205
        ok=ok and 110<=lum<=125 and .38<=sat<=.46 and 18<=360*hue<=23
        result[name]=dict(dress_difference_pct=round(dl,3),saturation_change=round(ds,3),
            dress_grain_pct=dress[2],sleeve=sleeve[0],cheek_luma=round(lum,3),cheek_hue=round(360*hue,3),
            cheek_saturation=round(sat,4),passed=bool(ok))
(review/f's4/brightness_{pre}.json').write_text(json.dumps(result,indent=2))
assert all(d['passed'] for d in result.values()),result
sheet.save(review/f's4/nine_{pre}.png')
print('9/9 brightness checks passed')
