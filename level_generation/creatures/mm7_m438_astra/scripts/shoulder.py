"""Lift each arm through four angles on the exported skin, and film the actual overhead strike."""
from view import *
import motion as m
def test(side,angle,forward):
    e=1 if side=='L' else -1
    r=m.bind['r'].copy()
    p=m.bind['p'].copy()
    k=side+'_'
    arm=m.rx(-angle) if forward else m.ry(-angle*e)
    clav=m.shoulder(np.eye(3),arm,e)
    r[m.idx(k+'Clavicle')]=clav
    r[m.idx(k+'Cap')],r[m.idx(k+'Deltoid')]=m.cap_pose(np.eye(3),clav,arm,e)
    for j,key in enumerate(m.names):
        if (key.startswith(k) and key[2:].startswith(('Upper','Fore','Hand','Finger'))) or (key=='Sword' and e>0):
            r[j]=arm
        if j:p[j]=p[m.bind['parent'][j]]+r[m.bind['parent'][j]]@m.offset[j]
    transforms=np.tile(np.eye(4),(len(p),1,1))
    transforms[:,:3,3]=p@C
    transforms[:,:3,:3]=C.T@r@C
    T=np.einsum('ij,ijkl->ikl',weights,(transforms@ib)[J])
    v=((T[:,:3,:3]@a['POSITION'][:,:,None])[:,:,0]+T[:,:3,3])@C.T
    normal=unit((T[:,:3,:3]@a['NORMAL'][:,:,None])[:,:,0]@C.T)
    return (v,normal),p[m.idx(k+'UpperArm')]
size=332
im=Image.new('RGB',(size*8,size*4),bg)
for j,side in enumerate('LR'):
    for fwd in [True,False]:
        for i,angle in enumerate([60,90,120,150]):
            model,c=test(side,angle,fwd)
            for k,az in enumerate(([59,141] if fwd else [0,180])):
                x=(4*j+i)*size;y=(2*int(not fwd)+k)*size
                view=render(model,az*(1-2*j),4,c,.58,size,mode='stone',faces=tri[(tri<n).all(1)],aa=1)
                draw(view,5,4,f'{side}  {"Forward" if fwd else "Side"}  {angle}°   /   {az}°',14,gold)
                im.paste(view,(x,y))
im.save(D/'a3_shoulder.png')
im=Image.new('RGB',(size*7,size*9),bg)
for j,az in enumerate([0,180,45]):
    for i in range(10,31):
        model=pose('Attack',i)
        v=render(model,az,1,point('Attack','B_L_UpperArm',i),.62,size,mode='stone')
        draw(v,5,4,f'Attack   {i}    /   {az}°',14,gold)
        im.paste(v,((i-10)%7*size,(j*3+(i-10)//7)*size))
im.save(D/'a3_Attack.png')
im=Image.new('RGB',(4*452,650),bg)
for i,az in enumerate([-90,-37,90,154]):
    im.paste(render(pose('Standing',0),az,0,(0,0,1.29),.72,650,452,aa=2),(452*i,0))
im.save(D/'a3_profile.png')
