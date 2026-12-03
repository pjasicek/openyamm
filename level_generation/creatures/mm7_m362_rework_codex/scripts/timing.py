"""Measure foot contact and movement at the staged binding rates, using the dense skin traces."""
from common import *
import csv,json,yaml
from PIL import Image,ImageDraw
dest=P/'review/motion';dest.mkdir(exist_ok=True)
dur=json.loads((P/'integration/timings.json').read_text())
dense=json.loads((P/'review/gates/dense.json').read_text())
rules=json.loads((P/'review/gates/rulesets.json').read_text())
speed_values={}
for mode,rr in rules.items():
    for row in rr:
        assert not row['flagged']
        speed_values[mode]=row['rows']
timings={}
for label in dense:
    rs={}
    for clip in ['Walking','Jog']:
        r=dense[label][clip]
        csvdata=np.genfromtxt(P/f'review/gates/{label}-{clip}.csv',delimiter=',',names=True)
        phase=np.arange(960)/960;src=csvdata['phase'];period=r['period_at_game_speed_s']
        def series(k): return np.interp(phase,src,csvdata[k])
        def changes(x): return np.where(x & ~np.roll(x,1))[0]/len(x)
        row={}
        for side in ['left','right']:
            h=series(side+'_sole')
            # Also compare raw source controls, whose absolute floor can carry a bind/clip offset.
            floor=.003 if label in ['candidate','cook'] else h.min()+.003
            touch=h<floor
            row[side]=dict(land_phase=changes(touch).round(5).tolist(),leave_phase=changes(~touch).round(5).tolist(),loaded_pct=round(float(touch.mean()*100),2))
            if label=='candidate':
                dur[clip].setdefault('measured_sole_contacts',{})[side]=dict(threshold_mm=3,enter_seconds=(changes(touch)*r['duration_s']).round(5).tolist(),leave_seconds=(changes(~touch)*r['duration_s']).round(5).tolist())
        crown=series('crown');step=1/(48*period)
        prev=np.interp(phase-step,phase,crown,period=1);after=np.interp(phase+step,phase,crown,period=1)
        row.update(crown_peak_step_mm_48Hz=float(np.max(abs(after-crown))*1000),crown_peak_second_difference_mm_48Hz=float(np.max(abs(prev+after-2*crown))*1000),real_period_s=period)
        rs[clip]=row
    timings[label]=rs
(P/'integration/timings.json').write_text(json.dumps(dur,indent=2))
(dest/'contact-timing.json').write_text(json.dumps(dict(gaits=speed_values,surfaces=timings),indent=2))
# Original held sprite phases, including the native palette.
root=ROOT/'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites'
native=json.loads((P/'work/native_frames.json').read_text())
out=Image.new('RGB',(960,9*135),'#363a3c');draw=ImageDraw.Draw(out)
descriptors=(ROOT/'assets_dev/engine/data_tables/monster_descriptors.txt').read_text(encoding='latin1').splitlines()
rows=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
for i,(pal,groups) in enumerate(native.items()):
    row=next(l.split('\t') for l in descriptors if l.startswith(str(367+i)+'\t'))
    assert row[1]==rows[i]['descriptor'] and row[12:15]==[f'm{pal}w']*3
    assert len(groups['w'])==8 and all(x[1]==2 for x in groups['w'])
    palette=(ROOT/f'assets_dev/worlds/mm7/textures/pal{pal}.act').read_bytes()[:768]
    for k,(frame,_) in enumerate(groups['w']):
        im=Image.open(root/(frame+'2.bmp'));mask=Image.fromarray(((np.asarray(im)!=0)*255).astype('uint8'))
        im.putpalette(palette);rgb=im.convert('RGB');rgb.putalpha(mask);rgb=rgb.crop(mask.getbbox());rgb.thumbnail((112,105))
        x=k*120+(120-rgb.width)//2;y=i*135+109-rgb.height;out.paste(rgb,(x,y),rgb)
        draw.text((k*120+9,i*135+113),f'{367+i}  {k*125}ms')
out.save(dest/'native-walk.jpg',quality=94)
