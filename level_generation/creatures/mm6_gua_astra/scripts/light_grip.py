"""An exposed shaft pixel where the old fingers covered it would be visible at a switch."""
import json,sys
from scipy.ndimage import label
import numpy as np
from light_views import meshdata,frame,visible,views,sizes,labels
from light import attr,Glb,Model,source,folder,posed,poses,work

trial=folder/sys.argv[1]
old=Glb(source)
new=Glb(trial/(sys.argv[2] if len(sys.argv)>2 else 'guard.glb'))
actor=Model(old)
pole=Glb(work/'mm6_gua_halberd.glb')
weapon=Model(pole)
shaft,=[v for v,tri in weapon.skinned_positions(weapon.world({}))]
tp=meshdata(pole,0)[0]
xb=next(j for j,node in enumerate(old.json['nodes']) if node.get('name')=='Xbase')
ref=posed(old,0,poses)
report={}
ss=8
for level,size in enumerate(sizes,1):
    states=[]
    for g in (old,new):
        p=attr(g,g.json['meshes'][level],'POSITION')
        t=meshdata(g,level)[0]
        hand=abs(p[t,0].mean(1))>.39
        states.append((posed(g,level,poses),t,hand))
    rows={}
    for i,(clip,time,_,_) in enumerate(poses):
        mat=actor.world(actor.sample(clip,time/30))[xb]
        pole=shaft@mat[:3,:3].T+mat[:3,3]
        for name,direction in views.items():
            r,o,w,h=frame(ref[i],direction,size,ss,pole)
            _,z=visible(pole@r+o,tp,w*ss,h*ss,True)
            y,x=np.where(z<99)
            def fraction(mask):
                return np.bincount(y//ss*w+x//ss,mask,minlength=h*w)/(ss*ss)
            show=[]
            for vertices,tri,hand in states:
                face,body=visible(vertices[i]@r+o,tri,w*ss,h*ss,True)
                show.append(body[y,x]>=z[y,x])
                if len(show)==1:
                    old_hand=hand[face[y,x]]&~show[0]&(body[y,x]>z[y,x]-.10)
                del face,body
            # Only a new island of visible wood cuts through the fist. Count shifts along
            # already-visible finger edges separately, at the same switch resolution.
            shaft_mask=np.zeros_like(z,bool)
            shaft_mask[y,x]=show[1]
            component=label(shaft_mask)[0][y,x]
            open_edge=np.isin(component,component[show[0]&show[1]])
            change=(fraction(old_hand)>=.75)&(fraction(show[1])>=.50)
            through=change&(fraction(show[1]&~open_edge)>=.50)
            rows[labels[i]+' '+name]=dict(changed=int(change.sum()),interior=int(through.sum()))
    report[level]=rows
    print(level,rows,flush=True)
(trial/'grip.json').write_text(json.dumps(report,indent=2)+'\n')
assert not any(item['interior'] for r in report.values() for item in r.values())
