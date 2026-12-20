"""G1. MM9 joints in world space with the mm6 staff at the fitted right grip."""
from inputs import *

picks={'dookmilitia':['Standing','Hit2','Death'],'guard':['Walking','Running','Fidget'],
       'lichking':['Fidget2','AttackMelee','ResurrectSpell'],'evilsorcerer':['AttackRanged']}
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
def basis(x,z):
    z=unit(z)
    y=unit(np.cross(z,x))
    return np.stack((np.cross(y,z),y,z),axis=-1)
def source(m,clip):
    names=[o.get('name','').removeprefix('Bip01 ') for o in m.glb.json['nodes']]
    ids=['Pelvis','Spine','Spine1','Spine2','Neck','Head']
    for side in ['L','R']:
        ids+=[side+' '+k for k in ['Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0']]
    j=[names.index(k if k in names else ('LHand1' if k=='L Hand' else k+'2')) for k in ids]
    t=m.clip_times(clip)
    w=np.array([m.world(m.sample(clip,s)) for s in t])
    p=w[:,j][:,:,:3,3]@C.T
    scale=.79/np.linalg.norm(np.diff(p[0,10:13],axis=0),axis=1).sum()
    a=unit((C@w[:,j,:3,:3]).swapaxes(-2,-1)).swapaxes(-2,-1)
    return t,w,p*scale,a,scale
from clay import render,bg,plate,camera
shaft=np.load(work/'mep_staff.npz')
def fit(p,a,clip):
    # Copy world directions between pivots onto a fixed-length proxy.
    x=p.copy()
    chest=basis(p[:,7]-p[:,15],p[:,4]-p[:,0])
    x[:,0,2]+=.898-p[0,0,2]
    x[:,4]=x[:,0]+.518*chest[:,:,2]
    x[:,5]=x[:,4]+unit(p[:,5]-p[:,4])*.134
    for j,s in [(7,1),(15,-1)]:
        x[:,j]=x[:,4]+chest@[.173*s,0,-.074]
        x[:,j+3]=x[:,0]+unit(p[:,j+3]-p[:,0])*.094
        for k,r in [(j,.268),(j+1,.257),(j+3,.401),(j+4,.389),(j+5,.158)]:
            x[:,k+1]=x[:,k]+unit(p[:,k+1]-p[:,k])*r
    # Fit the carry from the staff butt and the donor's elbow, preserving shoulder drive.
    fore=unit(x[:,17]-x[:,16])
    axis=np.zeros_like(fore)
    axis[:,2]=1
    if clip=='AttackMelee':
        high=np.clip((x[:,17,2]-.87)/.72,0,1)
        x[:,16,0]-=.12*high
        fore=unit(fore-np.stack([.50*high,.24*high,0*high],axis=1))
        # The donor swings across his left shoulder. Bring the high grip onto the right.
        x[:,17]=x[:,16]+.257*fore
        reach=np.clip((-x[:,17,1]-.06)/.52,0,1)
        through=np.clip((1.68-x[:,17,2])/.55,0,1)
        axis=unit(np.stack([.78*high-1.10*reach*through,.95*reach-.25*high,1-.80*high],axis=1))
    elif clip in ('ResurrectSpell','AttackRanged'):
        reach=np.clip((-fore[:,1]-.60)*2.5,0,1)
        axis=unit(np.stack([-.16*reach,-.82*reach,np.ones(len(p))],axis=1))
    else:
        sweep=fore[:,1]-fore[:,1].mean()
        fore=unit(fore*.45+[-.42,-.95,.32])
        x[:,17]=x[:,16]+.257*fore
        axis=unit(axis+[.1,-.38 if clip in ('Walking','Running') else 0,0]
                  +np.stack([sweep*0,.25*sweep,sweep*0],axis=1))
    grip=x[:,17]+fore*.075
    if clip=='Death':
        release=np.argmax(np.abs(grip[:,0]-grip[0,0])>.21)
        drop=np.clip((x[release,0,2]-x[:,0,2])/.61,0,1)
        theta=drop*np.pi/2
        axis=np.stack([.08*np.cos(theta),-np.sin(theta),np.cos(theta)],axis=1)
        grip[release:]=grip[release]
        grip[:,1:]+=np.stack([1.08*(axis[:,1]),1.08*axis[:,2]+.025-grip[:,2]],axis=1)
        axis=unit(axis)
    else:
        grip[:,2]=np.maximum(grip[:,2],axis[:,2]*1.08+.012)
        x[:,17]=grip-.075*fore
    return x,grip,axis
def probe(x,grip,axis):
    pole=shaft['v']@basis([1,0,0],axis).T+grip
    return pole
def tile(v,t,x,pole,angle,center,span,proxy):
    size=(187,225)
    cam=camera(*size,center,span,angle,3)
    if proxy:
        im=Image.new('RGB',size,'#26313e')
        d=ImageDraw.Draw(im)
        pts=cam[0](x)[:,:2]
        for js,r,c in [([0,4],24,'#647888'),([4,5],11,'#899ca7'),([7,15],14,'#95aab7'),
                         ([10,0,18],14,'#8d9ca9'),([7,8,9],10,'#b3c9df'),([15,16,17],10,'#ffb879'),
                         ([10,11,12,13],11,'#b3c9df'),([18,19,20,21],11,'#dda36b')]:
            d.line([tuple(pts[k]) for k in js],fill=c,width=r,joint='curve')
            for k in js:
                u,y=pts[k];rad=11 if k==5 else r*.48
                d.ellipse((u-rad,y-rad,u+rad,y+rad),fill=c)
    else:
        im=bg(render(v,t,size,cam))
    prop=render(pole,shaft['tri'],size,cam,aa=4)
    im.paste('#70ffcf',(0,0,*size),prop.getchannel('A'))
    return im

def run(name,clip,m):
    t,w,p,a,scale=source(m,clip)
    x,grip,axis=fit(p,a,clip)
    f=unit(p[:,17]-p[:,16])
    donor_axis=a[:,17]@(a[0,17].T@[0,0,1])
    pole=np.array([probe(x[i],grip[i],axis[i]) for i in range(len(t))])
    at=np.linspace(0,len(t)-1,8,endpoint=clip not in ('Walking','Running')).round().astype(int)
    if clip=='AttackMelee':at=[0,5,8,11,13,14,16,24]
    if clip=='ResurrectSpell':at=[0,5,10,16,21,30,40,52]
    rows=[]
    for j,yaw in enumerate([0,0,90,-38]):
        if j==3 and clip not in ('AttackMelee','ResurrectSpell','AttackRanged'):continue
        row=[]
        for i in at:
            if j==0:
                v,b=geo(m,w[i])
                wood=probe(p[i],p[i,17]+.075*f[i],donor_axis[i])
            else:wood=pole[i]
            im=tile(v*scale,b,x[i],wood,yaw,[0,.25 if clip=='Death' else -.05,.90],2.65 if j!=2 else 3.28,j)
            ImageDraw.Draw(im).text((5,4),str(i),font=font(13),fill='#e2edfb')
            row.append(im)
        rows.append((f'{name}   /   {clip}     •     '+['Source  +  Mep shaft at wrist, inherited rotation','Fitted proxy     /     front','Profile','Three-quarter'][j],row))
    plate(rows,out/'G1'/f'{name}_{clip}.png')
    h=p[:,7]-p[:,15]
    turn=np.ptp(np.unwrap(np.arctan2(h[:,1],h[:,0])))*180/np.pi
    tip=grip+axis*.33
    end=grip-axis*1.08
    near=np.linalg.norm(pole-x[:,5,None,:],axis=-1).min(1)
    metrics=dict(seconds=t[-1],samples=len(t),shoulder_deg=round(turn,2),pelvis_range=np.ptp(p[:,0],axis=0).round(4).tolist(),
        grip_peak=round(grip[:,2].max(),3),top_forward=round(-tip[:,1].min(),3),long_forward=round(-end[:,1].min(),3),
        head_distance=round(near.min(),3))
    np.savetxt(out/'G1'/f'{name}_{clip}.csv',np.column_stack([t,grip,axis,tip,end,pole[:,:,2].min(1),near]),
        fmt='%.5f',delimiter=',',header='seconds,gripX,Y,Z,axisX,Y,Z,shortX,Y,Z,longX,Y,Z,lowest,headDistance')
    print(name,clip,metrics)
    return metrics
if __name__=='__main__':
    (out/'G1').mkdir(exist_ok=True)
    stats={}
    for name,clips in picks.items():
        m=model(name)
        for clip in clips:stats[name+' '+clip]=run(name,clip,m)
    (out/'G1/metrics.json').write_text(json.dumps(stats,indent=2))
