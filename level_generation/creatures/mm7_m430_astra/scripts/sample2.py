"""Report dimensions of the moving parts on the revised mesh."""
from contacts import *
def zone(c):
    t,p,q,w=motion(c)
    if c=='Attack':
        for i in range(10,25):
            d=q['Dagger'][i]
            tip=d-w['Dagger'][i,:3,1]@C.T*.535
            print('strike',i,'hilt ahead of head pivot / height, tip XYZ, m',*np.round([q['B_Head'][i,1]-d[1],d[2],*tip],3))
    if c=='Death':
        for i in (0,10,16,20,25,29,32,34,36,38,40,44):
            x=p(i)
            print('fall',i, 'low mm',*[k+str(round(x[verts==k,2].min()*1000)) for k in ['Skull','Hair','Wrap','Skirt','Belt','Ends','LTails','RTails','LCuff','RCuff','LDigit','RDigit','Guard','Blood']])
    if c in ['Standing','Walking','Jog','Sprint','Running','Fidget','Attack','Death','Hit']:
        d=np.stack([p(i) for i in range(len(t))])
        for a,b in [('RTails','B_R_Forearm'),('LTails','B_L_Forearm'),('Hair','B_Spine2'),('Ends','B_Pelvis'),('Skirt','B_Pelvis')]:
            x=d[:,verts==a,:]
            v=np.einsum('tni,tij->tnj',x-q[b][:,None],C@w[b][:,:3,:3])
            dd=np.diff(v,axis=0)*1e3
            sp=np.linalg.norm(dd,axis=2)
            rev=((dd[1:]*dd[:-1]).sum(2)<-.3*sp[1:]*sp[:-1])&(np.minimum(sp[1:],sp[:-1])>4)
            r=100*rev.mean(1)
            print(c,a,'reversals % / frame / max speed',round(r.max(),2),r.argmax()+1,round(sp.max(),1))
    if c in ['Death','Dead']:
        x=p(-1)
        cord=fast.nearest(x[verts=='Ends'],x,faces[labels=='Skirt'],.3)[0].reshape(2,-1)
        print('cord clearance, mm', np.round(cord.min(1)*1000,1))
        bottom=(verts=='Skirt')&(points[:,1]<.105)
        print('hem ground clearance, thickness, spread mm',*np.round(np.array([x[bottom,2].min(),np.ptp(x[bottom,2]),np.ptp(x[bottom,0])])*1000,1))
for c in sys.argv[1:] or clips:zone(c)
x=motion('Standing')[1](0)
z=x[verts=='Skull',2]
z0=x[verts=='Socket',2].max()
print('Standing skull chin top, upper socket edge in m, lower share',z.min(),z.max(),z0,(z0-z.min())/np.ptp(z))
for c in ['Standing','Walking','Jog','Sprint','Running','Attack','Fidget']:
    t,p,q,w=motion(c)
    waist=q['B_Pelvis']
    chest=q['B_Spine2']-waist
    pitch=np.rad2deg(np.arctan2(-chest[:,1],chest[:,2]))
    hem=np.stack([p(i)[(verts=='Skirt')&(x[:,2]<.0001),1] for i in range(len(t))])
    print(c,'mean pitch deg and range',round(pitch.mean(),2),np.round([pitch.min(),pitch.max()],2),'mean hem lag from standing, mm',round(1000*(hem.mean()-x[(verts=='Skirt')&(x[:,2]<.0001),1].mean()),2))
    if c=='Attack':
        for i in [11,14,16,18,20,22,25,28]:
            print(i, 'forward motion, chest pelvis hem, mm',np.round([1000*(q[k][0,1]-q[k][i,1]) for k in ('B_Spine2','B_Pelvis')]+[1000*(hem[0].mean()-hem[i].mean())],1))
    if c=='Fidget':print('highest hilt and head pivot height at peak, m',q['Dagger'][:,2].max(),q['B_Head'][q['Dagger'][:,2].argmax(),2])
