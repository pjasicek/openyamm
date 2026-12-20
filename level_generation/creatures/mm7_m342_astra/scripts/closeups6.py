"""Use the chart review cameras on selected changed surfaces even when there are no escaping faces."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import reduction_uv_closeups as close
out=P/'review/s6'
report=json.loads((out/'uv_audit.json').read_text())
assert sum(r['escaping'] for r in report['nodes']['M342'][0])==0
dest=out/'charts'
specs=[
    ('Hairline',[0,1.601,.063],[0,.3,1],.265),
    ('Rear waves',[0,1.442,-.128],[.45,.42,-1],.403),
    ('Neck and shoulders',[0,1.369,.044],[0,0,1],.355),
    ('Sleeve and band',[-.237,1.188,.033],[-.35,0,1],.387),
    ('Hand and cuff',[.356,.952,.025],[.75,0,1],.298),
    ('Lacing and belt',[0,1.168,.136],[0,0,1],.349),
    ('Slit and hem',[.117,.275,.232],[.4,0,1],.399),
    ('Shoe',[.137,.063,.071],[.77,-.2,1],.239),
]
plan=dict(source=report['source'],reduced=report['reduced'],node='M342',
          tiers=close.tiers_of(report['reduced'],'M342'),cells=str(dest/'cells'),
          clusters=[dict(center=c,normal=n,size=s,tris=[]) for label,c,n,s in specs])
if sys.argv[1]=='plan':
    (dest/'plan.json').write_text(json.dumps(plan,indent=2))
else:
    from PIL import Image,ImageDraw
    n=close.CELL
    for part in range(2):
        im=Image.new('RGB',(4*n,2*(n+24)),'#19212b')
        draw=ImageDraw.Draw(im)
        for k in range(4):
            i=k+4*part
            for j,(tag,text) in enumerate([('src','Stage 5'),('red','Stage 6')]):
                x,y=n*(2*(k%2)+j),(n+24)*(k//2)
                draw.text((x+5,y+5),specs[i][0]+'    /    '+text,fill='#f9ebce')
                cell=dest/'cells'/f"{i}_{tag}_{plan['tiers'][0]['name']}_close.png"
                im.paste(Image.open(cell).convert('RGB'),(x,y+24))
        im.save(out/f'closeups_{part+1}.png')
