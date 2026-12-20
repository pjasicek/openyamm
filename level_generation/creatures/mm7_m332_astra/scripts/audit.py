"""Follows lead_wrist_gate and motion_strength. Read the actual world targets at half frames."""
from motion import *
def angle(a,b):return np.degrees(np.arccos(np.clip(dot(unit(a),unit(b)),-1,1)))
def wrist(p,r,a):
    e=p[a+'Forearm']
    fore=unit(p[a+'Hand']-e)
    hand=unit(p[a+'Middle1']-p[a+'Hand'])
    across=unit(p[a+'Index1']-p[a+'Pinky1'])
    normal=unit(np.cross(across,hand))*(-1 if a=='L ' else 1)
    twist=mv(r[a+'Twist0'],H[a+'Hand']-H[a+'Forearm'])
    return np.array([angle(fore,e-p[a+'UpperArm']),np.degrees(np.arcsin(dot(fore,normal))),
                     np.degrees(np.arcsin(dot(fore,across))),angle(twist,fore)]).T
def strength(p):
    vec=p['L UpperArm']-p['R UpperArm']
    q=p['Spine2']
    return np.ptp(q,axis=0),np.degrees(np.ptp(np.unwrap(np.arctan2(vec[:,1],vec[:,0]))))
def leg(p,a='L '):
    return p[a+'Calf']-p[a+'Thigh'],p[a+'Foot']-p[a+'Calf']
def travel(role):
    print(role,'61 samples, xyz = across/back/up in mm, speeds in m/s')
    result=[]
    choices=[casts[role][0].split()] if role!='Dead' else []
    for name,c in choices+[('new',role)]:
        if c not in model(name).clips:continue
        p,r,t=fetch(name,c,np.linspace(0,1,61),name=='lib')
        l=np.mean(norm(leg(p),axis=-1),axis=1).sum()
        tr,yaw=strength(p)
        print(' ',name,c,'%.3fs'%t,'leg %.1f'%l,'chest range %.2f'%norm(tr),'shoulders %.3f°'%yaw)
        for k in ['Spine','Spine2','Head','L Hand','R Hand','L Foot','R Foot']:
            q=p[k]
            print('   ',k,np.ptp(q,axis=0).round(2),'%.3f'%(.06*norm(np.diff(q,axis=0),axis=-1).max()/t))
        result.append((norm(tr),yaw,l))
    if choices:
        (d,a,l),(m,r,_)=result
        scale=sum(norm(q) for q in leg(H))/l
        print(' retained (leg scaled), twist %.3f %.3f'%(m/d/scale,r/a))

def garment(v):
    cloth=T[np.isin(tags,['Vest','Trim','Trousers','Belt','Lace','Wrap','Band','Sheath','Arm','Neck','Tail'])]
    edges=np.column_stack((cloth.ravel(),np.roll(cloth,1,1).ravel()))
    i,j=np.unique(np.sort(edges,axis=1),axis=0).T
    length=norm(V[i]-V[j],axis=1)
    sizes=norm(v[:,i]-v[:,j],axis=2)
    stretch=sizes/length
    f,k=np.unravel_index(stretch.argmax(),stretch.shape)
    print('  garment edges',len(i),'over 3x',int((stretch.max(0)>3).sum()),'max %.3fx'%stretch[f,k],
          'edge',i[k],j[k],'frame',f/2,'mm %.3f to %.3f'%(length[k],sizes[f,k]))
    return stretch[f,k]

def metrics(role):
    d=np.load(work/(role+'_poses.npz'))
    p=dict(zip(keys,1000*d['X'].swapaxes(0,1)))
    r=dict(zip(keys,d['R'].swapaxes(0,1)))
    v=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    base=np.load(work/'Standing_actual.npy',mmap_mode='r')[0]
    rows=json.loads((work/(role+'_contacts.json')).read_text())
    assert len(rows)==len(v)==roles[role]*2+1
    gap=min(t['Rcase'] for t in rows)
    intersections=sum(t['pairs'] for t in rows)
    i=sorted(rigid)
    target=p['Head'][:,None]+mv(r['Head'][:,None],V[i]-H['Head'])
    residual=norm(target-v[:,i],axis=-1).max()
    low=v[:,:,2].min(1)
    print(role,len(v),'pairs',intersections,'sheath gap %.3f head residual %.5f floor %.3f to %.3f'%(gap,residual,low.min(),low.max()))
    garment(v)
    if role=='Hit':
        upper=p['Spine3']-p['Spine']
        tilt=np.degrees(np.arctan2(upper[:,1],upper[:,2]))
        assert tilt.argmax()<=12
        print('  spine line %.2f at %.3f s'%(tilt.max(),tilt.argmax()/60))
        for bone in ('Spine3','Head'):
            pitch=-np.degrees(log(r[bone])[:,0])
            print(' ',bone,'back %.2f at %.3f s'%(pitch.max(),pitch.argmax()/60))
            assert pitch.argmax()<=12
        for side in sides:
            assert np.ptp(p[side+'Foot'],axis=0).max()<.01
    if role=='Dead':
        print('  hair floor %.3f mm'%v[0,list(parts('Hair')),2].min())
        assert np.max(abs(v[0]-np.load(work/'Death_actual.npy')[-1]))<.002
    assert residual<.1 and low.min()>-20
    if role!='Death':assert low.max()<20
    if role in ('Standing','Walking','Jog','Dead'):assert abs(v[-1]-v[0]).max()<.002
    if role in ('Hit','Fidget','Death'):assert abs(v[0]-base).max()<.002
    if role in ('Hit','Fidget'):assert abs(v[-1]-base).max()<.002
    for n,a in enumerate(sides):
        w=wrist(p,r,a)
        print(' ',a,'elbow, ext, dev, cuff',w.min(0).round(2),w.max(0).round(2))
        elbow,ext,dev,twist=w.T
        lo,hi=(-18,25) if n==1 else (-20,32)
        if not np.all((elbow>=12)&(elbow<=140)&(abs(ext)<=55)&((ext<=35)|(abs(dev)<=15))&
                      (dev>=lo)&(dev<=hi)&(twist<=4)):print('   REVIEW wrist or elbow')
        thigh,shin=leg(p,a)
        bend=angle(thigh,shin)
        offset=abs(thigh[:,0]-shin[:,0]).max()/2
        print('   knee bend %.2f to %.2f, lateral midpoint offset %.2f mm'%(bend.min(),bend.max(),offset))
        if offset>.04*sum(norm(q) for q in leg(H,a)):print('   REVIEW knee')
        if role=='Standing':
            u=p[a+'Toe0']-p[a+'Foot']
            toe=np.degrees(np.arctan2(abs(u[:,0]),-u[:,1])).max()
            arm=angle(p[a+'Forearm']-p[a+'UpperArm'],-Z).max()
            print('   toe out %.2f arm %.2f'%(toe,arm))
            if bend.max()>8 or toe>12 or arm>12:print('   REVIEW stance')
        if role in ('Walking','Jog'):
            shoe=v[:,shoes[n]]
            speed=1360 if role=='Walking' else 2730
            stance=(np.arange(len(v))/(len(v)-1)-(.764 if role=='Walking' else .245)+n*.5)%1
            keep=stance<(.546 if role=='Walking' else .366)
            j=np.flatnonzero(keep[1:]&keep[:-1])
            k=shoe[j,:,2].argmin(1)
            error=norm(shoe[j+1,k,:2]-shoe[j,k,:2]-[0,speed/60],axis=-1)
            print('   support slip per half frame mm median %.3f peak %.3f'%(np.median(error),error.max()))
    if role=='Standing':
        level=abs(p['L UpperArm'][:,2]-p['R UpperArm'][:,2]).max()
        from measure import section
        width=np.array([np.ptp(section(q,T,[0,0,1],1380)[:,:,0]) for q in v])
        print('  shoulder level %.3f width %.3f to %.3f height %.3f'%(level,width.min(),width.max(),v[0,:,2].max()))
        assert level<=10 and width.max()<=510 and width.min()>=495 and abs(v[0,:,2].max()-1750)<.01
if __name__=='__main__':
    for role in sys.argv[1:] or roles:
        travel(role)
        metrics(role)
