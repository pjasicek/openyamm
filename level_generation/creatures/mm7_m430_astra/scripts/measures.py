"""Cross-check on the fitted skin and weapon at every authored key."""
from contacts import *
def maxnorm(x):return np.linalg.norm(x,axis=-1).max()
def extent(x):return np.ptp(x,axis=0)
def peak(x):return f'{np.max(x):.3f} at {np.argmax(x)}'
def bind(k):return np.where(verts==k)[0]
def angle(r):return np.rad2deg(Rotation.from_matrix(r).magnitude())
def bounds(x):return np.stack([x.min(0),x.max(0)])
for g in (body,knife):
    for m in g.j['meshes'][:1]:
        print(m['name'])
        for prim in m['primitives']:
            print(g.j['materials'][prim['material']]['name'],g.j['accessors'][prim['indices']]['count']//3)
print('joints',len(names),'max influences',np.count_nonzero(weights,axis=1).max(),'max sum err',np.max(abs(weights.sum(1)-1)))
assert len(names)<=110 and weights.shape[1]<=4 and np.allclose(weights.sum(1),1)
x0=motion('Standing')[1](0)
H=x0[:,2].max()
print('height',H,'head',extent(x0[sel(head)])[2]/H,'belt centre',x0[sel('Belt'),2].mean()/H)
print('skull bbox',bounds(x0[verts=='Skull']))
print('hem, tip, sleeve',extent(x0[verts=='Skirt'])[0]/H,x0[verts=='Blood',2].min()/H,x0[verts=='RTails',2].min()/H)
for i,a in enumerate((0,-45,-90,-135,180)):
    n=Image.open(P.parent/f'mm7_m430/native/m430sa{i}.png').convert('RGBA')
    n=n.crop(n.getbbox())
    raw=n.getchannel('A')
    h=400
    raw=np.array(raw.resize((round(h*n.width/n.height),h),Image.Resampling.NEAREST))>120
    r,u,d=fast.view_axes(a,0)
    cx=np.mean([(x0@r).min(),(x0@r).max()])
    img=pic(x0,a,0,(H/2)*u+cx*r,H,h)
    model=(np.asarray(img)!=np.array(img.getpixel((0,0)))).any(-1)
    w=raw.shape[1];pad=(h-w)//2
    raw=np.pad(raw,((0,0),(pad,h-w-pad)))
    print('view',a,'sprite size',n.size,'IoU',round(float((raw&model).sum()/(raw|model).sum()),4))
    if i==0:
        for row in [.15,.18,.2,.22,.25,.41,.42,.45,.6]:
            print('width at',row, *[round(float((np.ptp(np.where(m[round(row*h)])[0])+1)/h),4) for m in (raw,model)])
        for k in ('Socket','Nose'):
            print(k,'depth range',extent(x0[verts==k])[1])
total=0
for c in clips:
    t,p,q,w=motion(c);total+=len(t)
    print(c,len(t),'loop mm',maxnorm(p(0)-p(-1))*1000,'endpoints vs standing',maxnorm(p(0)-x0)*1000,maxnorm(p(-1)-x0)*1000)
    if c in ['Standing','Walking','Jog','Sprint','Running','Attack','Hit','Fidget']:assert maxnorm(p(0)-p(-1))<.00001
    if c=='Dead':assert maxnorm(p(0)-motion('Death')[1](-1))<.00001
    digits=bind('RDigit')
    f=faces[labels=='Haft']
    grip=[];hem=[];floor=[]
    for i in range(len(t)):
        x=p(i);floor.append(x[:,2].min());hem.append(x[sel('Skirt')&(x0[:,2]<.0001)])
        grip.append(fast.nearest(x[digits],x,f,.02)[0].min()*1000)
    print('floor mm',np.round(np.array([min(floor),max(floor)])*1e3,4),'grip mm',min(grip),max(grip),'hem lateral and vertical range mm',np.round(np.ptp(hem,0).max(0)*1000,3))
    assert min(floor)>-.0001
    for side in ['R','L']:
        a,b,d=[w['B_'+side+'_'+k][:,:3,:3] for k in ['Forearm','Hand','Foot']]
        print(side,'wrist vs fore',peak(angle(a.transpose(0,2,1)@b)),'max wrist step',peak(angle(b[1:]@b[:-1].transpose(0,2,1))),'foot travel',maxnorm(q['B_'+side+'_Foot']-q['B_'+side+'_Foot'][0]))
        if c in ['Attack','Fidget','Hit','Standing']:
            thigh,knee,foot=[q['B_'+side+'_'+k] for k in ('Thigh','Calf','Foot')]
            offset=knee-(thigh+foot)*.5
            print('knee abeam vs forward',peak(np.abs(np.degrees(np.arctan2(offset[:,0],-offset[:,1])))))
    if c=='Attack':
        joint=q['B_L_UpperArm'][:,2]-q['B_L_Forearm'][:,2]
        print('free elbow below shoulder mm',joint.min()*1000,'right elbow out mm',np.min(q['B_R_UpperArm'][:,0]-q['B_R_Forearm'][:,0])*1000)
        for k in ['B_Pelvis','B_Spine2','B_R_UpperArm','B_R_Forearm','Dagger']:
            r=w[k][:,:3,:3]
            print(k,'degrees/s',peak(np.r_[0,angle(r[1:]@r[:-1].transpose(0,2,1))*30]))
        h=q['Dagger']
        tip=h-(w['Dagger'][:,:3,1]@C.T)*.535
        vel=np.diff(tip,axis=0)*30
        print('speed',peak(np.r_[0,np.linalg.norm(vel,axis=1)]))
        print('frame | tip ahead of pelvis m | tip ahead of sternum m | speed along blade m/s | yaw | pitch')
        for i in range(len(t)):
            a=(tip[i]-h[i])/.535
            print(i,round(q['B_Pelvis'][i,1]-tip[i,1],3),round(q['B_Spine2'][i,1]-tip[i,1],3),round(vel[i-1]@a,3) if i else 0,round(np.degrees(np.arctan2(a[0],-a[1])),2),round(np.degrees(np.arcsin(np.clip(a[2],-1,1))),2))
    if c=='Dead':
        for k in ['Skull','Hair','Wrap','Belt','Skirt','Lining','RCuff','LCuff','RTails','LTails','RDigit','LDigit','LNail','Guard','Pommel','Blood']:
            print(k,'corpse mm',round(float(x[verts==k,2].min()*1000),2))
print('samples',total)
t,p,q,w=motion('Attack')
print('frame | hilt behind right shoulder / head joint, mm | back of pommel behind head joint, mm')
for f in range(7,17):
    grip=q['Dagger'][f,1]
    skull=q['B_Head'][f,1]
    rear=p(f)[verts=='Pommel',1].max()
    print(f,*np.round(1000*np.array([grip-q['B_R_UpperArm'][f,1],grip-skull,rear-skull]),1))
assert q['Dagger'][12,1]>q['B_Head'][12,1] and q['Dagger'][12,1]>q['B_R_UpperArm'][12,1]
