"""Sample the same exposed surfaces on all three guards at the original close camera."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import json, colorsys, sys

P = Path(__file__).resolve().parents[1]
src = P/'review/ingame'
dst = P/'review/s4b'
# Sword side. Keep the two existing greave and knee interiors from surface_luma.py.
new = {
    'red':dict(greave=(306,813,325,852), cuisse=(289,699,332,725),
               vambrace=(217,587,244,603), knee=(286,740,314,757)),
    'blue':dict(greave=(743,813,764,852), cuisse=(744,699,782,725),
                vambrace=(692,586,723,612), knee=(740,738,777,755)),
    'green':dict(greave=(1187,810,1200,848), cuisse=(1194,699,1230,725),
                 vambrace=(1167,589,1196,605), knee=(1193,742,1217,757))}
old = {
    'red':dict(greave=(292,800,320,850), cuisse=(285,707,328,729),
               vambrace=(220,602,242,622), knee=(290,735,320,760)),
    'blue':dict(greave=(729,809,750,850), cuisse=(741,707,779,731),
                vambrace=(690,602,701,625), knee=(740,739,770,757)),
    'green':dict(greave=(1166,810,1188,848), cuisse=(1194,704,1231,728),
                 vambrace=(1165,602,1188,623), knee=(1192,740,1220,757))}
fixed = dict(greave=(292,800,320,850),knee=(290,735,320,760))
def read(run):
    return Image.open(src/run/'01-close.png').convert('RGB')

def measure(image,boxes):
    results = {}
    for key,box in boxes.items():
        rgb = np.asarray(image.crop(box),float)
        y = rgb@[.2126,.7152,.0722]
        h,s,_ = colorsys.rgb_to_hsv(*(rgb.mean((0,1))/255))
        results[key]=list(map(float,[round(y.mean(),2),round(y.std(),2),round(s,3),round(h*360,2)]))
    return results

def collect(run):
    image = read(run)
    boxes = old if run=='before_clear' else new
    results = {tier:measure(image,box) for tier,box in boxes.items()}
    results['fixed'] = measure(image,fixed)
    for k,row in results.items():
        print(k,' '.join(str(key)+' '+str(data if key=='knee' else data[:2]) for key,data in row.items()))
    return results

def panel(run):
    models = [('Before','before_clear'),('Stage 4','s4_clear'),('Stage 4b',run)]
    font = ImageFont.truetype('DejaVuSans.ttf',20)
    colors = ['#fae09b','#bcd1dd','#c2e6d5']
    for tier,x in zip(new,[329,800,1269]):
        sheet = Image.new('RGB',(3*700,780),'#141a20')
        draw = ImageDraw.Draw(sheet)
        for i,(name,shot) in enumerate(models):
            tile = read(shot).crop((x-174,534,x+174,900))
            draw.text((i*700+12,10),name+'   /   '+tier+'   /   2×',fill=colors[i],font=font)
            sheet.paste(tile.resize((696,732),Image.Resampling.NEAREST),(i*700+2,46))
        sheet.save(dst/f'{tier}.png')
    marks=Image.new('RGB',(1400,3*374))
    for i,(_,shot) in enumerate(models):
        image=read(shot)
        draw=ImageDraw.Draw(image)
        for group in (old if not i else new).values():
            for box in group.values():
                draw.rectangle(box,outline='#ffff46')
        if i:
            for box in fixed.values(): draw.rectangle(box,outline='#28ebff')
        marks.paste(image.crop((100,526,1500,900)),(0,i*374))
    marks.save(dst/'boxes.png')
    feet=Image.new('RGB',(1400,3*340),'#141a20')
    for i,(name,shot) in enumerate(models):
        tile=Image.open(src/shot/'02-near.png').crop((450,520,1150,670))
        ImageDraw.Draw(feet).text((12,i*340+8),name+'   /   2×',fill=colors[i],font=font)
        feet.paste(tile.resize((1400,300),Image.Resampling.NEAREST),(0,i*340+40))
    feet.save(dst/'feet.png')

def report(run):
    sys.path.insert(0,str(P/'review/inputs'))
    from surface_luma import measure as surfaces, rounded
    clear = run+'_clear'
    panel(clear)
    stats = {k:collect(k) for k in ('before_clear','s4_clear',clear)}
    for k in new:
        for field in ['greave','cuisse','vambrace','knee']:
            y,sd,s,h = stats[clear][k][field]
            if field=='knee':
                assert 105<=y<=130 and sd>=15 and .55<=s<=.70 and 36<=h<=44
            else:
                margin = 0 if field=='greave' else .1
                assert 95*(1-margin)<=y<=115*(1+margin) and 10*(1-margin)<=sd<=18*(1+margin)
    baseline = surfaces('s4review')
    final = surfaces(run)
    for key,table in [('s4review',baseline),(run,final)]:
        assert rounded(table)==json.loads((src/key/'surface.json').read_text())
    # Compare before rounding, especially for the barely tinted steel of the helmet.
    delta = {tier:{field:(abs(final[tier][field]/values-1)*100).round(4).tolist()
                   for field,values in row.items() if field not in fixed} for tier,row in baseline.items()}
    peak = np.max([values for tier in delta.values() for values in tier.values()],axis=0)
    print('Maximum changes (%)',peak)
    # The fixed box intersects the left silhouette. Count only the contiguous unchanged
    # ground from the left edge. At any given mean, constant remaining pixels minimise variance.
    a,b = [np.asarray(read(k).crop(fixed['greave'])) for k in ('s4review',run)]
    ground = np.logical_and.accumulate((a==b).all(2),axis=1)
    y = b@[.2126,.7152,.0722]
    best = (95-(y*ground).mean())/(1-ground.mean())
    bound = np.where(ground,y,best).std()
    print('Ground',ground.sum(),y[ground].mean(),y[ground].std(),'minimum SD',bound)
    mask=Image.fromarray(np.where(ground[:,:,None],[0,218,244],b).astype('uint8'))
    mask.resize((280,500),Image.Resampling.NEAREST).save(dst/'ground.png')
    assert measure(read(run),fixed)==stats[clear]['fixed']
    record = dict(order=['Y','SD','S','H'],shots=stats,old_boxes=old,boxes=new,fixed=fixed,
                  ground_pixels=int(ground.sum()),min_sd=float(bound),
                  delta_order=['Y','S','H','SD','grain'],percent_changes=delta)
    (dst/'measurements.json').write_text(json.dumps(record,indent=2))
    assert (peak<=3).all()

if __name__=='__main__':
    if sys.argv[1]=='report':
        report(sys.argv[2])
    elif sys.argv[1]=='panel':
        panel(sys.argv[2])
    else:
        for run in sys.argv[1:]:
            print(run)
            collect(run)
