"""Disposable section controls. Rotations around the measured pivots, one continuous bind mesh."""
from pathlib import Path
import numpy as np,json
from scipy.spatial.transform import Rotation
from grip import targets,unit
P=Path(__file__).resolve().parents[1]
work=P/'work'
s=np.load(work/'surface.npz')
v,t,g=s['v'],s['tri'],s['tag']
sec=json.loads((work/'sections.json').read_text())
wand=np.load(work/'wand.npz')
grip=np.array([0.,-29.5,91.])
def verts(*labels):
    return np.unique(t[np.isin(g,labels)])
def turn(axis,a):
    return Rotation.from_rotvec(unit(np.array(axis))*np.radians(a)).as_matrix()
def swing(a,b):
    a,b=unit(a),unit(b)
    return turn(np.cross(a,b),np.degrees(np.arccos(np.clip(a@b,-1,1))))
def fraction(m,f):
    return Rotation.from_rotvec(Rotation.from_matrix(m).as_rotvec()*f).as_matrix()
def control(name,ids,origin=(0,0,0),target=(0,0,0),R=np.eye(3),weight=1.):
    if not len(ids):return
    u=np.atleast_1d(np.broadcast_to(weight,len(ids)))
    controls[name]=[np.array(ids).tolist(),u.tolist(),np.array(origin).tolist(),np.array(target).tolist(),R.tolist()]
def arm(side,upper,lower,hand,shaft,closed):
    sign=1 if side==0 else -1
    mirror=np.diag([sign,1,1])
    prefix='Left' if side==0 else 'Right'
    rows=sec['arms'][side]
    rows=[r for r in rows if r]
    root=np.array([161.,0,1350])
    elbow=np.array([299.,8.,1151])
    wrist=np.array(sec['base'])
    basis=np.array(sec['axes']).T
    # Frames keep the knuckle line and the wand on opposite sides of the same axis.
    up=unit(np.array(upper))
    low=unit(np.array(lower))
    u=swing(elbow-root,up)
    e=root+up*np.linalg.norm(elbow-root)
    w=e+low*np.linalg.norm(wrist-elbow)
    axis=unit(np.array(hand))
    across=-unit(shaft-axis*np.dot(shaft,axis))
    palm=np.array([across,np.cross(axis,across),axis]).T
    h=palm@basis.T
    f=swing(h@(wrist-elbow),low)@h
    neutral=swing(u@(wrist-elbow),low)@u
    def bone(name,row,a,b,m):
        control(prefix+name,row,mirror@a,mirror@b,mirror@m@mirror)
    for k,row in enumerate(rows):
        j=k if not side or k<5 else k+4
        if j<10:
            f0=[.12,.34,.64,.86,1][min(j,4)]
            R=fraction(u,f0)
            a=root
            b=root.copy()
            if up[2]>.5:
                b+=np.array([36.,-31.,24.])*min(1,(j+1)/4)
            if up[1]<-.88:
                b=b+[1,-.28,0]*np.array([17.,17,17])*min(1,(j+1)/2)*max(0,(6-j)/4)
            if up[2]>.5 and j<4:
                # Translate the roll of the raised deltoid out over the axillary fold.
                a=v[row].mean(0)
                b=np.array([[153,-6,1351],[176,-15,1368],[198,-26,1391],[215,-40,1420]])[j]
                R=fraction(u,[.08,.22,.46,.74][j])
            if up[2]>.5 and j<4:
                # The two axillary folds rise around a shorter, hollow inner surface.
                b=b+[0,0,[8,10,9,5][j]]
                shift=np.clip((1362-v[row,2])/70,0,1)*[19,17,11,6][j]
                for n,dz in enumerate(shift):
                    bone('Deltoid%d_%d'%(j,n),[row[n]],a,b+[0,0,dz],R)
            else:bone('Deltoid%02d'%j,row,a,b,R)
        else:
            amount=np.interp(j,[10,11,12,13,16],[0,.06,.33,.61,1])
            roll=fraction(f@neutral.T,amount)
            bend=fraction(neutral@u.T,np.clip((j-10)/2,0,1))
            bone('Forearm%02d'%j,row,elbow,e,roll@bend@u)
    if up[2]>.5:
        bone('Clavicle',sec['hole'],root,root+[1,-5,9],np.eye(3))
        w+=np.array([36.,-31.,24.])
        for j in range(10,21):
            p=controls[prefix+'Forearm%02d'%j]
            p[3]=(np.array(p[3])+mirror@[36.,-31.,24.]).tolist()
    ids=verts('Hand','Nail')
    ids=set(ids[v[ids,0]*sign>0])-set(rows[-1])
    local=(v@mirror-wrist)@basis
    if closed:
        for j,(row,a,b,R) in enumerate(targets(local,sec['paths'][side*5:side*5+5],12)):
            bone('Flex%02d'%j,row,wrist+basis@a,w+palm@b,palm@R@basis.T)
            ids.difference_update(row)
        # Draw the webs in as the knuckles fan out around the grip.
        web=[r[0][3] for r in sec['paths'][side*5+1:side*5+4]]
        bone('Web',web,wrist,w+palm@[0,-1,-5],h)
        ids.difference_update(web)
        pad=np.array(sorted(ids))
        x,y,z=local[pad].T
        blend=np.clip((-y-2)/9,0,1)*np.clip((z-35)/37,0,1)*(1-.68*np.exp(-((z-75)/9)**2))
        for k,r in enumerate([0,8.1]):
            amt=blend if k else 1-blend
            control(prefix+'Pad'+str(k),pad[amt>0],mirror@wrist,mirror@(w+palm@[0,-r,0]),mirror@h@mirror,amt[amt>0])
    else:bone('Palm',sorted(ids),wrist,w,h)
    if closed:
        result.update(hand_frame=(mirror@palm).tolist(),hand_base=(mirror@w).tolist())
        frame=palm@np.array([[0,0,-1],[0,1,0],[1,0,0]])@turn([0,0,1],76)
        frame=mirror@frame@mirror
        result['staff_axes']=frame.tolist()
        pole=wand['v']@frame.T+mirror@(w+palm@grip)
        result['wand']=pole.tolist()

def neck(yaw,pitch):
    pivot=np.array([0.,-15,1542])
    R=turn([0,0,1],yaw)@turn([1,0,0],pitch)
    # Bend about the cervical column. Height bands share angular travel,
    # leaving the heavy end free to slide tangentially across the cloak.
    ids=np.unique(np.r_[np.arange(sec['head']),verts('Earring'),np.ravel(sec['neck'][:3])])
    phase=np.clip((v[ids,2]-1453)/66,0,1)
    if pitch<0:phase=np.clip((v[ids,2]-1457)/57,0,1)
    if pitch<0:
        # Keep the outer wave of the nape from doubling back under the crown.
        for j,row in enumerate(sec['fall'][:4]):
            m=np.isin(ids,row)
            phase[m]=.4*phase[m]+.6*[1,.64,.52,.06][j]
    if not pitch:phase=np.clip((v[ids,2]-1458)/46,0,1)
    # The surface facing away from the head bends over a longer arc than the skin.
    rear=np.isin(ids,verts('Hair'))*np.clip((v[ids,1]-29)/59,0,1)
    amount=np.clip((v[ids,2]-1418)/174,0,1)
    phase=phase*(1-rear)+amount**1.35*rear
    if pitch<0:
        side=np.clip((abs(v[ids,0])-68)/11,0,1)*np.exp(-((v[ids,2]-1504)/29)**2)
        phase+=side*(amount-phase)*.75
    lift=abs(pitch)*(1.06 if pitch<0 else .70)+abs(yaw)*.17
    for j in range(10):
        w=np.maximum(0,1-abs(phase*9-j))
        a=j/9
        r=turn([0,0,1],yaw*a)@turn([1,0,0],pitch*a)
        q=pivot+np.array([0,max(0,-pitch)*.68,lift])*a
        q[1]+=abs(yaw)*.27*np.sin(a*np.pi)
        control('Head' if j==9 else 'Nape%d'%j,ids[w>0],pivot,q,r,w[w>0])
    lower=np.array([i for r in sec['fall'] for i in r if v[i,2]<1418])
    amt=np.clip((1418-v[lower,2])/163,0,1)
    # Retain the base control for the lower rows at the shoulder.
    ctrl=controls['Nape0']
    for i,f in zip(lower,amt):ctrl[1][ctrl[0].index(i)]*=1-f
    control('Slide',lower,target=[-yaw*.072,.003*abs(yaw)+abs(pitch)*.002,0],weight=amt)

def stride(front,back):
    # A shared drop at the pelvis plants both soles for the long step.
    drop=0
    for side,a in enumerate([-front,back]):
        p=np.array([80-160*side,-20,935])
        ids=np.array(sec['legs'][side])
        knee=np.array([120-240*side,-29,511])
        ankle=np.array([172-344*side,-7,89])
        upper=turn([1,0,0],a)
        end=p+upper@(knee-p)
        calf=upper if front<40 else np.eye(3)
        tip=end+calf@(ankle-knee)
        if front<40:
            if side==0:drop=tip[2]-ankle[2]
            else:assert abs(tip[2]-ankle[2]-drop)<.01
        h=v[ids,2]
        roll=np.clip((h-470)/88,0,1)
        level=np.clip((158-h)/78,0,1)
        for j,(o,d,r,m) in enumerate([(p,p,upper,roll),(knee,end,calf,1-roll-level),(ankle,tip,np.eye(3),level)]):
            control('Leg%d%d'%(side,j),ids[m>0],o,d,r,m[m>0])
    # Bind inner and outer rows to the same strip. Each strip opens around the moving thighs.
    skirt=np.arange(min(sec['gown'][0]),min(sec['legs'][0]))
    cape=np.ravel([sec['cloak'],sec['lining']])
    for name,ids in [('Skirt',skirt),('Cape',cape)]:
        x,y,z=v[ids].T
        move=np.maximum(0,977-z)
        f=np.tan(np.radians(front))
        b=np.tan(np.radians(back))
        mix=np.clip(.5+.5*x/np.maximum(70,.14*z),0,1)
        if name=='Skirt':
            u=np.clip(.5-(y+18)/110+.45*(mix-.5),0,1)
            advance=np.minimum(move,446 if front>40 else 910)
            dy=move*b*(1-u)-advance*f*u
        else:dy=move*b
        # Two opposing shear controls per layer. Nearby vertices share the same blend.
        for j,limit in enumerate([-1000,1000]):
            weight=dy/limit
            take=weight>0
            control(name+str(j),ids[take],target=[0,limit,0],weight=weight[take])
        dx=np.zeros_like(dy)
        if name=='Skirt' and front>40:
            dx=27*np.clip(x/170,0,1)*np.clip(move/310,0,1)
            control('Pleat',ids[dx>0],target=[1000,0,0],weight=dx[dx>0]/1000)
        take=abs(dy)+dx>0
        control(name+'Rest',ids[take],weight=1-(abs(dy[take])+dx[take])/1000)
    if drop:
        fixed=set(range(len(v)))
        for ids,_,_,target,_ in controls.values():
            target[2]-=drop
            fixed.difference_update(ids)
        control('Pelvis',sorted(fixed),target=[0,0,-drop])
hang=([.28,-.15,-1],[.09,-.26,-1],[.02,-.27,-1],np.array([-.31,-1,.28]))
carry=([.45,-.04,-1],[.20,-.94,-.77],[.04,-1,-.48],np.array([-.47,-.37,.9]))
relax=([.41,-.09,-1],[-.12,-.38,-1],[-.08,-.32,-1],np.array([-.31,-1,.28]))
raised=([.31,-.27,1],[-.12,-.56,.94],[-.09,-.55,.91],np.array([-.2,-.92,-.34]))
reach=([.19,-1,-.14],[-.08,-1,.11],[-.04,-1,.2],np.array([-.2,-.11,-1]))
flung=([1,.03,-.21],[1,-.38,.03],[1,-.36,.1],np.array([.03,-.84,.77]))
poses={}
def begin():
    global controls,result
    controls={}
    result=dict(controls=controls)
for name,left,right in [('hang',hang,hang),('carry',carry,relax),('overhead',raised,reach),('wide',flung,flung)]:
    begin()
    arm(0,*left,name!='hang')
    arm(1,*right,False)
    if name=='overhead':
        # The outer edge rolls back over the raised shoulder.
        layer=np.r_[np.ravel([sec['cloak'],sec['lining']]),sec['turn']]
        u,y,z=v[layer].T
        w=np.clip((abs(u)-90)/64,0,1)*np.clip((z-1330)/77,0,1)
        control('Lift',layer,target=[-6,33,45],weight=w)
        control('Fold',layer,weight=1-w)
    if name=='carry':
        for j,row in enumerate(sec['legs']):
            w=np.clip((790-v[row,2])/630,0,1)
            control('Stand'+str(j),row,target=[-58 if j==0 else 31,-38 if j==0 else 48,0],weight=w)
            control('StandHip'+str(j),row,weight=1-w)
    poses[name]=result
# A second mirrored grip verifies the free hand independently of the left hand.
begin()
arm(1,*carry,True)
poses['right_grip']=result
for y in (-60,0,60):
    for a in (-35,0,35):
        if not (y or a):continue
        begin()
        neck(y,a)
        poses['neck_%d_%d'%(y,a)]=result
for name,f,b in [('stride',24,24-2*np.degrees(np.arctan2(13,846))),('knee',45,0)]:
    begin()
    stride(f,b)
    poses[name]=result
(work/'controls.json').write_text(json.dumps(poses))
