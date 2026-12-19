"""Two views of each requested stress pose, sampled directly from the exported mesh indices."""
from reels6 import Player, P, Image, ImageDraw, font, np, length
out=P/'review/s6b'
body=P/'export/mm6_pmn2_astra.glb'
cases=[('Attack',.45),('Attack',.89),('Cast',.50),('Cast',.80),('Hit',.20),('Death',.50),('Dead',0.)]
W,H=300,372
left,top=155,117
sheet=Image.new('RGB',(left+W*2*len(cases),top+H*8),'#131d28')
draw=ImageDraw.Draw(sheet)
draw.text((18,10),'FREE HAVEN    /    MAGE     •     6B     /     Pose comparison',font=font(28,True))
draw.text((1080,17),'Colour meshes with base albedo    /    Shadow casters in clay    /    Two views per pose with the staff hidden for clearance',font=font(20))
for j,(role,t) in enumerate(cases):
    x=left+j*2*W
    draw.rectangle((x,57,x+2*W-5,top-5),fill='#224354')
    draw.text((x+W,84),role.upper()+(f'     {t:.2f} s' if t else '     HOLD'),anchor='mm',font=font(23,True))
for i in range(8):
    y=top+i*H
    actor=Player(body,mesh=i)
    if i>=4:actor.atlas[:]=[169,185,197]
    assert len(actor.tri)==[11988,7072,3836,2516][i%4]
    draw.rectangle((0,y,left-5,y+H-5),fill='#204946' if i<4 else '#344050')
    for line,txt in enumerate(['COLOUR' if i<4 else 'SHADOW',f'LOD {i%4}',f'{len(actor.tri):,} tris']):
        draw.text((14,y+H//2-53+line*38),txt,font=font(21 if line!=2 else 17,line!=2))
    for j,(role,t) in enumerate(cases):
        v=actor.pose(role,t)
        assert np.isfinite(v).all()
        center=(v.min(0)+v.max(0))/2
        span=max(1.95,np.ptp(v[:,2])*1.15) if role!='Dead' else 2.64
        camera=(*center,span)
        for k,angle in enumerate([20,-112] if role!='Dead' else [30,-104]):
            tile=actor.render(v,angle,camera,(W-4,H-5),2,5)
            sheet.paste(tile,(left+(2*j+k)*W,y))
    print(i,len(actor.tri),flush=True)
sheet.save(out/'lods.png')
