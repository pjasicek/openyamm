"""Close-ups to check the revised seat and the far sleeve. Angles include all axes."""
from review import *
for a in g.j['animations']:
    name=a['name']
    t,m=g.world(name)
    for side in 'RL':
        prefix='B_'+side+'_'
        hand=m[prefix+'Hand'][:,:3,:3]
        for joint in ['Forearm','ForearmTwist']:
            rotation=m[prefix+joint][:,:3,:3].transpose(0,2,1)@hand
            angle=np.degrees(Rot.from_matrix(rotation).magnitude())
            print(name,side,joint,round(angle.max(),3),'at',angle.argmax(),'impact',round(angle[20],3) if name=='Attack' else '-')
            if name in ('Standing','Walking','Jog','Dead') or side=='R' and name=='Fidget':
                assert angle.max()<=45
out=[]
for k in range(37):
    fr=frame('Death',k/36)
    center=fr[2]['B_Pelvis'][:3,3]+[0,.01,0]
    out.append(caption(shot(fr,0,6,H=.50,target=center,size=(300,320)),f'k{k}'))
grid(out,7,'waist')
out=[]
for i in [2,3]:
    draw.level(i)
    for k in [*range(6,14),*range(16,24)]:
        fr=frame('Attack',k/45)
        center=fr[2]['B_R_Forearm'][:3,3]*.65+fr[2]['B_R_Hand'][:3,3]*.35
        out.append(caption(shot(fr,300,-25,H=.49,target=center,size=(292,320)),f'LOD{i}   k{k}'))
grid(out,8,'forearm')
