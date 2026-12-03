from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
P=Path(__file__).resolve().parents[1]
sheets=P/'review/sheets';shots=P/'review/shots'
def make(rows,dest,size):
    tw,th=size
    sheet=Image.new('RGB',(tw*len(rows[0]),(th+23)*len(rows)),'#151c25');draw=ImageDraw.Draw(sheet)
    for i,row in enumerate(rows):
        for j,(label,item) in enumerate(row):
            im=Image.open(item).convert('RGB') if isinstance(item,Path) else item
            a=ImageOps.contain(im,(tw,th))
            x=j*tw;y=i*(th+23);sheet.paste(a,(x+(tw-a.width)//2,y+(th-a.height)//2))
            draw.text((x+8,y+th+4),label,fill='white')
    sheet.save(sheets/dest,quality=92)
roles=['standing','walking','attack_melee','hit']
make([[ (f'Tier {tier.upper()}   {role}   |   December / candidate',next(x for x in sorted(shots.glob(f'hrp_{tier}_{role}_*.png')) if 'three-quarter' in x.name)) for role in roles] for tier in 'abc'],'tiers.jpg',(510,283))
details=[]
for view,role in [('head-close-up','attack_melee'),('wing','standing'),('palm','cast'),('talons','attack_melee'),('corpse','dying')]:
    x=sorted(shots.glob(f'hrp_a_{role}_{view}_*.png'))[-1]
    details.append((f'{view}   {role}   |   December / candidate',x))
make([details[:3],[*details[3:],('Left palm',next(shots.glob('hrp_a_cast_left-palm_*.png')))]],'details.jpg',(650,360))
rows=[]
for place in ('indoor','outdoor'):
    for v in ('before','after'):
        cells=[]
        for n in (556,557,558):
            file=P/f'review/game/{place}_{v}/{n}-Standing.png'
            if not file.exists(): continue
            im=Image.open(file).convert('RGB');w,h=im.size
            cells.append((f'{place}   {v}   {n}',im.crop((w*.24,h*.09,w*.76,h*.91))))
        if cells:rows.append(cells)
if rows:make(rows,'game.jpg',(445,396))
native=P.parent/'mm6_hrp/native_variants'
make([[(f'{pal}   {action}',native/f'{action}_{pal}.png') for action in ['hrpflyb0','hrpatkc0','hrpdthf0']] for pal in (751,752,753)],'palettes.jpg',(310,260))
out=P/'review/game/outdoor_after'
if (out/'558-folded-lod3.png').exists():
    rows=[]
    for n in (556,557,558):
        for label in ('flight','folded'):
            cells=[]
            for lod in range(4):
                im=Image.open(out/f'{n}-{label}-lod{lod}.png');w,h=im.size
                box=(w*.35,h*.63,w*.65,h*.995) if label=='folded' else (w*.32,h*.36,w*.68,h*.97)
                cells.append((f'{n}   {label}   LOD {lod}',im.crop(box)))
            rows.append(cells)
    make(rows,'far.jpg',(345,255))
