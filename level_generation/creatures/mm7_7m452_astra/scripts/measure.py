from actor import *
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
norm=lambda v:np.linalg.norm(v,axis=-1)
unit=lambda v:v/norm(v)[:,None]
out=open(O/'checks/motion.txt','w')
def top(v):return f'{np.max(v):.2f}@{v.argmax()}'
def angle(a,b):return np.degrees(np.arccos(np.clip((a*b).sum(1),-1,1)))
for c in body.clips:
    t,W=g.world(c);p=lambda n:W[n][:,:3,3]@C.T
    r=lambda n:C@W[n][:,:3,:3]
    speed=lambda n:np.r_[0,np.degrees(Rot.from_matrix(r(n)[1:]@r(n)[:-1].transpose(0,2,1)).magnitude())*30]
    step=np.stack([norm(np.diff(p(n),axis=0)) for n in names])
    i,j=np.unravel_index(step.argmax(),step.shape)
    print(c,'largest move',names[i],top(np.r_[0,step[i]]),file=out)
    if c=='Standing':
        v=vertices(W,0)
        print('Height, weapon, skin on Head, shoulder span, belt centre, knees L R (m)',v[:,2].max(),
              np.ptp(pv[:,0]),np.ptp(v[ids('B_Head')&(tagsV=='Skin'),2]),
              np.ptp(v[(v[:,2]>1.25)&(v[:,2]<1.4)&(tagsV=='Skin'),0]),
              v[tagsV=='Belt',2].mean(),p('B_L_Calf')[0,2],p('B_R_Calf')[0,2],file=out)
    if c=='Attack':
        advance=np.ptp(p('B_R_Foot')[:,1])
        print('right foot advance m',advance,file=out)
        assert advance>.50
        shoulder=unit(p('B_L_UpperArm')-p('B_R_UpperArm'))
        for s,side in [('L',1),('R',-1)]:
            arm=p('B_'+s+'_Forearm')-p('B_'+s+'_UpperArm')
            outside=(shoulder*arm).sum(axis=1)*side*100
            print(s,'elbow out along shoulders cm min',outside.min().round(3),'key',outside.argmin(),
                  'wind at 16',outside[16].round(3),file=out)
            if s=='R': assert outside.min()>0
        d=prop(W,0);tip=pv[pv[:,0].argmax()]
        for n in ['B_Pelvis','B_Spine2','B_L_UpperArm','B_R_UpperArm','Sword']:
            d=speed(n);print(n,top(d),'drive',top(d[16:27]),d[16:27].round().astype(int),file=out)
        hit=p('Sword')+r('Sword')@tip
        print('tip peak',top(np.r_[0,norm(np.diff(hit,axis=0))*30]),'xyz',hit[24].round(4),file=out)
    for s,k in [('L',1),('R',-1)]:
        n='B_'+s+'_'
        a,b,d=[p(n+m) for m in ['UpperArm','Forearm','Hand']]
        # Use the palm after the knuckle roll for the free right fist.
        hr=r(n+('FingerBase' if s=='R' else 'Hand'))
        pitch=np.abs(np.degrees(np.arcsin(np.sum(unit(d-b)*hr[:,:,0],axis=1).clip(-1,1))))
        bend=angle(unit(d-b),hr[:,:,1])
        if c in ('Standing','Walking','Jog','Fidget','Attack'):assert bend.max()<=45
        ankle=p(n+'Foot');knee=p(n+'Calf');hip=p(n+'Thigh')
        chain=unit(ankle-hip)
        def proj(v):return unit(v-chain*np.sum(v*chain,axis=1)[:,None])
        forward=-r(n+'Foot')[:,:,1]
        plane=angle(proj(knee-hip),proj(forward))
        if c=='Attack': plane[(ankle[:,2]>.085)]=0
        print(s,'wrist swing',top(speed(n+'Hand')/30),'side',top(pitch),'bend',top(bend),'knee',top(plane),'forearm length',norm(b-d).min().round(4),norm(b-d).max().round(4),'elbow inward',top(100*(a[:,0]-b[:,0])*k),'elbow above',top(100*(b-a)[:,2]),file=out)
        if c in ('Walking','Jog','Hit'):
            print(s,'wrist low and high m',d[:,2].min(),d[:,2].max(),'travel along Y m',np.ptp(d[:,1]),file=out)
        if c in ['Hit','Death','Attack','Fidget']:
            print(s,'swing',np.round(speed(n+'Hand')/30).astype(int).tolist(),'bend',bend.round().astype(int).tolist(),file=out)
    if c in ['Dead','Death']:
        for i in range(len(t)) if c=='Death' else [0]:
            v=vertices(W,i)
            print('floor',i,'mm',*(round(v[sel,2].min()*1000) for sel in [tagsV=='Sole',tagsV=='Hem',tagsV=='Fleece',tagsV=='Lock',ids('B_Head'),ids('B_L_Finger'),ids('B_R_Finger')]),round(prop(W,i)[:,2].min()*1000),file=out)
        rest=1000*np.array([v[tagsV==m,2].min() for m in ['Sole','PalmL','PalmR','StudL','Lock']]+[prop(W,i)[:,2].min()])
        print(c,'rest mm sole palms L R left stud knot prop',rest.round(3),file=out)
        assert np.max(abs(rest))<1.
out.close()
for line in (O/'checks/motion.txt').read_text().splitlines():
    if not line.startswith(('L swing','R swing','floor')): print(line)
