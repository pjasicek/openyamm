"""S3 measurements on evaluated GLB keys. Distances mm, angles degrees."""
from contacts import *
surface=group(head+' Throat Wrap')[1]
hair=sel('Hair')
bodycloth=sel('Wrap LSleeve RSleeve RCuff LCuff LInside RInside')
def direction(v):
    return np.degrees(np.arctan2(v[...,1],-v[...,2]))
def arc(x):
    return np.degrees(np.arccos(np.clip(((x[1:]*x[:-1]).sum((1,2))-1)/2,-1,1)))
for c in clips:
    t,p,q,w=motion(c)
    rows=[]
    for i in range(len(t)):
        x=p(i)
        seam=np.linalg.norm(x[shared[weld[bodycloth]]]-x[bodycloth],axis=1).max()
        h=x[hair].reshape(11,-1,6,3)
        r=h.mean(2)
        d=fast.nearest(h.reshape(-1,3),x,surface,.22)[0].reshape(11,-1,6).min(2)
        back=C@w['B_Spine2'][i,:3,:3]@C.T
        tip=(r[:,-1]-r[:,-3])@back
        if c=='Standing' and i==0:
            rest=direction(tip)
            print('Standing inside surface distance by ring')
            print(np.rint(d*1000).astype(int))
        lift=direction(tip)-rest
        a=[i,seam*1000,d.max()*1000,lift.max(),direction(r[:,-1]-r[:,-3]).max()]
        for side in 'RL':
            key='B_'+side+'_Forearm'
            axis=-(C@w[key][i,:3,:3]@C.T)[:,1]
            rim=x[sel(side+'Cuff')][-18:]
            height=(q['B_'+side+'_Hand'][i]-rim.mean(0))@axis
            sag=q[key][i,2]-np.min(rim[:,2])
            a.extend([axis[2],height*1000,sag*1000])
        rows.append(a)
    a=np.array(rows)
    print(c,len(t),'keys, seam / gap / lift relative / tilt world',np.round(a[:,1:5].max(0),3),
        'worst keys',a[:,1:5].argmax(0),'max degree step per elbow',
        np.round([max(arc(w['Bend'+s+str(j)][:,:3,:3]).max() for j in range(1,6)) for s in 'RL'],2))
    if c in ['Attack','Fidget']:
        i=a[:,5].argmax()
        print('key / elevation sine / clearance / low edge below elbow')
        print(np.round(a[(slice(5,22) if c=='Attack' else slice(i-3,i+4)),:][:,[0,5,6,7]],3))
    assert a[:,1].max()<.01
