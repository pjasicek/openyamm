"""One-to-one native palette check, posed busts and full-shader Blender crops."""
from proof import *
art,ramps=embedded()
full=posed(0,[0,0,875],.108,96,200,5200,ss=4)
face=posed(0,[0,-40,1596],.313,110,110,1000,ss=4)
views=[]
for i,name in enumerate(names):
    native=Image.open(C/f'mm7_m322_claude/references_native/standing_{323+i}.png').convert('RGBA')
    card=Image.new('RGB',(310,200),'#2b333d')
    card.paste(native,(-84,-60),native)
    card.paste(full(art,ramps[i]),(100,0))
    card.paste(face(art,ramps[i]),(200,40))
    views.append((f'{323+i}    /    {name}    /    70 px',card))
sheet('s4/native',3,views)
sheet('s4/studio',2,[(n,Image.open(W/f'lit_{key}.png')) for key,n in
                    [('front','A1    /    front'),('side','B2    /    profile'),
                     ('vest','C1    /    vest'),('back','A1    /    back')]])
