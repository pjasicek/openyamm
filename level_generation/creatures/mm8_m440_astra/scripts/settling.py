"""Check the frozen flap and measure clearance against the skinned stomach in the rest pose."""
from boards import *
from fold import rest_mesh,contact_points
q=Model(P/'work/b')
w,h=430,335
im=board(w*5,h*4,'440    /    The buckle on landing',
         'STOP B at rest    /    Death at 0.67, 0.88, 1.08 s    /    Dead     ·     side, reverse, overhead, feet')
for j,(model,c,k) in enumerate([(q,'Dead',0),(m,'Death',40),(m,'Death',53),(m,'Death',65),(m,'Dead',0)]):
    center=model.world(c)[1]['B_Pelvis'][k,:3,3]+[0,.104,-.055]
    for i,(az,el) in enumerate([(90,0),(-90,0),(0,80),(0,15)]):
        tile(im,model.draw(c,k,az,(w-2,h-2),.93,center,elev=el,exclude=True),w*j,72+h*i)
save(im,'settling')
print('Level, free cloth faces, overlap corners, penetrations, min clearance mm past the buckle (z <= -754 mm)')
for level in range(4):
    for folder in (P/'work/b',new):
        v,f,s,_=rest_mesh(level,folder)
        ids,u,gap=contact_points(v[f],s)
        print(folder.name,level,len(np.unique(ids)),len(gap),sum(gap<0),round(gap.min(),4))
        if folder==new:assert gap.min()>.84
