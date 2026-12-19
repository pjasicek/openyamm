from motion import *
for name,k in [('nobleman','Walking'),('nobleman','Running'),('clansoldier','Running'),('nobleman','Fidget2'),('nobleman','Taunt'),('highwayman','Fidget2'),('nobleman','Hit'),('nobleman','Hit2'),('lichking','Death2'),('lizardorc','Death')]:
    M,N=data(name)
    t=np.linspace(0,M.clip_times(k)[-1],13)
    d,g=sample(name,k,t)
    print(name,k,round(t[-1],2),[i for i in d if i in ('Head','L Hand','R Hand','Spine3','Spine2','Pelvis')])
    if k in ['Walking','Running']:
        print('Foot y,z, pitch')
        print(np.stack([*d['L Foot'][:,1:].T,Rotation.from_matrix(g['L Foot']).as_euler('xyz',degrees=True)[:,0]]).round().astype(int))
    if k.startswith('Death'):
        for key in ['Pelvis','Head','L Calf','L Foot','R Hand']:
            if key in d:print(key,d[key].round().astype(int).T)
    else:
        for key in (['R Hand','L Hand'] if k not in ['Walking','Running'] else ['Pelvis']):
            print(key,'travel',np.ptp(d[key],axis=0).round(),'maxZ',round(d[key][:,2].max()))
