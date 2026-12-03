"""Generate the forced-level game tour and its fixed-camera strips, reading the arena's nine actual placements."""
from pathlib import Path
import sys
import yaml
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
arena=p/'review/arena_mm7'
actors=yaml.safe_load((arena/'arena.yml').read_text())['monsters']
shots=[]
bands=[('near',290,range(4)),('middle',720,[1,2]),('far',1800,[2,3])]
for band,distance,levels in bands:
    for actor in actors:
        x,y,z=actor['position']
        # At 1,800 units the straight camera is behind the 7d05 arena wall. Use a clear diagonal of equal length.
        position=[x,y-distance,z];yaw=1.5708
        if band=='far':
            right=actor['monster_id'] in [358,359,363,364]
            position=[x+(1250 if right else -1250),y-1295,z]
            yaw=2.33874 if right else .80285
        for level in levels:
            shots.append(dict(name=f"{band}_{actor['monster_id']}_lod{level}",position=position,
                              pitch=round(-.2*290/distance,5),yaw=yaw,commands=[f'render lod {level}']))
assert len(shots)==72
if '--sheets' not in sys.argv:
    (arena/'forced_lods.yml').write_text(yaml.safe_dump(dict(output_dir='forced_lods',settle_seconds=.24,exit=True,shots=shots),sort_keys=False))
else:
    files={f.stem.split('-',1)[1]:f for f in (arena/'forced_lods').glob('*.png')}
    assert set(files)=={r['name'] for r in shots}
    bounds={'near':(691,215,909,700),'middle':(738,339,862,585),'far':(762,353,838,545)}
    for band,_,levels in bands:
        box=bounds[band];width=box[2]-box[0];height=box[3]-box[1];width=max(80,width)
        for group in range(3):
            strip=Image.new('RGB',(width*len(levels),3*(height+18)),'#242529');d=ImageDraw.Draw(strip)
            for k,actor in enumerate(actors[group*3:group*3+3]):
                for j,level in enumerate(levels):
                    name=f"{band}_{actor['monster_id']}_lod{level}"
                    with Image.open(files[name]) as im:
                        assert im.size==(1600,900)
                        strip.paste(im.crop(box),(j*width,k*(height+18)+18))
                    d.text((j*width+2,k*(height+18)+1),f"{actor['monster_id']} LOD{level}",fill='white')
            strip.save(arena/f'forced_{band}_{group+1}.jpg',quality=96)
