"""Aligned front-quarter and side silhouettes of the actual ABC actions, annotated at their own events."""
from common import *
from PIL import Image,ImageDraw
m=Model(Glb(DONOR));names=[n['name'] for n in m.glb.json['nodes']]
clips=['Stand','Walk','Run','WAttack1','HAttack1','HAttack2','Rattack1','Threat','Fidget1','Fidget2','Wince1','Wince2','Die1','Die2']
events=dict((n,dict((text,t/1000) for t,text in ev)) for n,ev in json.loads((ROOT/'work/donor.json').read_text())['clips'])
can=Image.new('RGB',(800,116*(len(clips)+1)),(35,39,45));draw=ImageDraw.Draw(can)
for i,f in enumerate(sorted((ROOT.parent/'mm7_m246/native').glob('m246a?1.png'))):
    im=Image.open(f).convert('RGBA');im.thumbnail((85,90));can.paste(im,(98+i*87,12),im)
draw.text((4,40),'MM7 native',fill='white')
for j,c in enumerate(clips,1):
    y=j*116;end=max(m.clip_times(c));ticks=np.linspace(0,end,7)
    if c in ['WAttack1','HAttack1','HAttack2','Rattack1']:ticks[3]=[v for k,v in events[c].items() if 'attack' in k.lower() and 'sound' not in k.lower() or 'kick' in k.lower()][0]
    draw.text((3,y+38),c,fill='white')
    for i,t in enumerate(ticks):
        w=m.world(m.sample(c,t));ps=m.skinned_positions(w);v,faces=ps[-1]
        ax=np.array([.88,0,.48]);dep=np.array([-.48,.02,.88])
        def project(p):
            return np.array([139+i*101+(p@ax)*1.3,y+65-p[:,1]*1.3]).T
        uv=project(v)
        depth=v@dep
        for f in faces[np.argsort(depth[faces].mean(1))]:
            draw.polygon([tuple(z) for z in uv[f]],fill=(155,166,141))
        for name,color in [('RHand1','#ef6560'),('LHand1','#65acf5'),('Bip01 R Foot','#efcd60')]:
            x,yy=project(w[[names.index(name)],:3,3])[0];draw.ellipse((x-2,yy-2,x+2,yy+2),fill=color)
        draw.text((115+i*101,y+96),f'{t:.3f}',fill='white')
can.save(ROOT/'review/donor-actions.jpg',quality=90)
