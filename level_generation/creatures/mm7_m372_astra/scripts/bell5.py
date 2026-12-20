"""Refit only the sleeve on the accepted rig. All coordinates in mm."""
from bind import *

src=work/'s5/orig'
data=dict(np.load(src/'motion.npz'))
rails=sec['bell']
cloth=sum(rails[1:9],[])
ctrl=['Sleeve1','Sleeve2','BellFront','BellSide']
coords=W[cloth][:,[keys.index('L '+k) for k in ctrl]]@cage

def pattern():
    # Coordinates in a hanging sleeve, from the front of the opening round to its point.
    arc=np.array([[0,-134,55],[51,-122,64],[80,-79,76],[94,-26,79],[92,28,83],
                  [73,80,78],[41,129,74],[26,147,-40],[2,156,-118],[3,149,-241],[0,147,-372]])
    top=np.array([[0,-196,105],[33,-189,111],[64,-163,125],[86,-128,133],[94,-74,140],
                  [80,-31,151],[80,9,151],[75,46,147],[59,79,142],[33,99,130],[0,105,116]])
    flare=np.array([[0,-181,76],[50,-169,84],[86,-135,97],[104,-91,106],[108,-26,114],
                    [97,36,117],[96,98,110],[105,169,100],[99,224,84],[64,245,39],[0,258,-27]])
    lining=np.array([[0,-170,65],[52,-174,63],[78,-127,87],[87,-74,104],[83,-16,115],
                     [67,29,116],[63,68,109],[56,185,86],[37,215,62],[24,205,51],[0,204,44]])
    pos=[]
    for j,rail in enumerate(rails[1:9],1):
        for l in range(len(rail)):
            a=2*pi*l/len(rail)
            sign=np.sign(-cos(a))
            step=np.arccos(sin(a))*10/pi
            profile={1:top,2:flare,8:lining}.get(j,arc)
            x,y,z=[np.interp(step,np.arange(11),row) for row in profile.T]
            if j in (1,2,8):
                p=np.array([sign*x,y,z])
            else:
                scale=(0,.08,.3,.64,1)[j-3]
                inset=(0,5,7,5,0)[j-3]
                p=np.array([sign*x*(1-.14*scale),y+scale*np.interp(step,[0,4,6,8,10],[7,1,0,1,2]),
                            z-inset*min(1,(10-step)/4)+scale*np.interp(step,[0,5,7,8,10],[3,3,7,16,49])])
            pos.append(p)
    return np.array(pos)

origin=np.array([20,84,-191])
shape=pattern()
basis=cuff_basis@np.diag([-1,-1,1])
# Restore the length of the bias cut in bind space.
stretch=np.array([[-.76,0,0],[0,42,225],[0,-55,-64]])
from ease5 import relax
ref=origin.copy()
shape,origin,stretch=relax(work,cloth,V,T,shape,basis,H['L Forearm'],origin,coords,stretch,1.39)
# Seat the interior return just inside the upper green back.
shape[[151,152,153],1]-=[30,50,30]
for side,s in sides:
    flip=np.diag([s,1,1])
    ids=side_ids(cloth,s)
    V[ids]=H[side+' Forearm']+(shape+origin+coords@stretch)@basis.T@flip

def pose(k,f,x,r,d,s,settled):
    def i(n):return keys.index(d+' '+n)
    e=x[i('Forearm')]
    h=x[i('Hand')]
    axis=unit(h-e)
    upper=unit(e-x[i('UpperArm')])
    flip=np.diag([s,1,1])
    turn=swing(-Z,axis)
    Q=blend(I,swing(flip@ref,axis),.16)
    drop=np.zeros((3,3))
    sweep=max(0,axis[1]-.40)
    shift=h+Z*(((I-Q)@flip@shape[45])[2]*.74)+np.array([.40 if k in ('Walk2','Walking') else .14,.12,0])*(e+flip@ref-h)
    drop[2]=((I-Q)@flip@shape[55]+h-shift)/coords[55,2]
    drop[0,1]=-.77*sweep
    drop[1]=np.array([-s*3,-253,-36])*sweep
    shift+=np.array([-s*4,-30,-4])*sweep
    drop[2]-=np.array([-s*4,-30,-4])*sweep
    if k=='Jog':drop[2]+=s*X*max(0,282-abs(h[0]))*.90
    # Turn the mouth with an arm as it lifts, letting the loose point fall.
    lifted=0.
    joins_idle=(f==0 and k!='Dead') or (k in ('Hit','Fidget') and f==roles[k])
    if k in ('Fidget','Hit','Death','Dead') and not joins_idle:
        lifted=ease(np.linalg.norm(axis-unit(flip@ref))/.50)
        fall=ease((f-24)/10) if k=='Death' else float(k=='Dead')
        down=-Z*(1-fall)-Y*fall
        hip=k=='Fidget'
        low=Y*.65+s*X*(.62 if hip else .46)
        if fall:low=-Y
        guide=low+down*(1.4 if not hip else .65)
        if k=='Dead' or (k=='Death' and f>=19):
            guide=r[i('Sleeve1')]@flip@basis[:,1]
        back=unit(guide-axis*(guide@axis))
        carry=np.stack([np.cross(axis,back),back,-axis],1)
        Q=blend(Q,carry,lifted)
        shift=(1-lifted)*shift+lifted*(h+axis*24+np.array([s*((12+6*ease(-axis[1]/.12)) if hip else -3),0,-12]))
        shift-=lifted*(19 if hip else 13)*Q[:,1]
        target=h+np.array([s*125 if hip else s*58,78,-392.])-.22*(h-e)
        if k in ('Death','Dead'):
            target=(1-fall)*target+fall*(h+np.array([s*30,-335.,8]))
        pull=(target-shift-Q@flip@shape[55])/sum(coords[55,1:])
        drop[1:]=(1-lifted)*drop[1:]+lifted*pull
        turn=blend(turn,carry,lifted)
    # Let the bias-cut front rise into a curve while hanging. Release it at the peak of a backswing.
    amount=60*(1-lifted) if settled and k not in ('Walking','Walk2','Jog') else 0
    drop[1]+=amount*np.array([0,1,.48])
    drop[2]-=amount*np.array([0,.12,.1])
    shift-=amount*.116*Z
    # Carry the upper hoops into the opening.
    R=turn@rot(Z,-s*(188+lifted*9))
    mid=unit(upper+axis)
    B=swing(axis,mid)@turn@rot(Z,-s*137)@swing(np.array([s*22,0,-55]),-Z)
    r[i('XhalfForearm')]=B
    rot0=r[i('UpperArm')]
    def arc(a,b,amount,guide):
        # Stay on the same side of the quaternion half-turn during the hip pose and recoil.
        omega=Rotation.from_matrix(b@a.T).as_rotvec()
        if omega@guide<0:omega-=unit(omega)*2*pi
        return Rotation.from_rotvec(amount*omega).as_matrix()@a
    r[i('Bend')]=arc(rot0,B,.45,s*upper) if k=='Fidget' else blend(rot0,B,.45)
    if k=='Fidget':
        x[i('Bend')]-=axis*20*lifted
        x[i('XhalfForearm')]-=axis*32*lifted
    for n,rail,frac in [('Return',rails[9],1),('Inner',range(sec['forearm'],sec['forearm']+14),.7),('Round',range(sec['forearm']+14,sec['forearm']+28),.32)]:
        j=i(n)
        arm=swing(np.array([s*9,8,-40]),-Z)
        rot1=arc(r[i('Forearm')],R@arm,frac,s*axis)
        c=V[side_ids(rail,s)].mean(0)-heads[j]
        x[j]+=(r[j]-rot1)@c
        if n=='Return':x[j]-=turn@np.array([s*(2+lifted),-4-lifted*2,0])
        r[j]=rot1
    for n,c in zip(ctrl,cage):
        j=i(n)
        r[j]=Q@flip@basis.T@flip
        x[j]=shift+c@drop-Q@flip@(origin+c@stretch)+r[j]@(heads[j]-H[d+' Forearm'])

def sample(k,f,settled=True):
    x=data[k+'X'][f]*1e3
    r=data[k+'R'][f].copy()
    for d,s in sides:pose(k,f,x,r,d,s,settled)
    return x,r

if __name__=='__main__':
    from review import normals
    assert np.allclose(data['weights'],W,atol=1e-7)
    # Decimate in the open pose so the eased pose and both gait extremes share the same cut.
    changed=np.r_[cloth,side_ids(cloth,-1)]
    V[changed]=(V[changed]/1000).astype(np.float32).astype(float)*1000
    open_x,open_r=sample('Standing',0,False)
    np.save(work/'s5/open.npy',skin(open_x/1000*1000,open_r))
    for k in roles:
        samples=[sample(k,f) for f in range(roles[k]+1)]
        data[k+'X']=np.stack([x for x,r in samples])/1000
        data[k+'R']=np.stack([r for x,r in samples])
    np.savez(work/'motion.npz',**data)
    mesh=dict(np.load(src/'surface.npz'))
    mesh['v'][changed]=V[changed]
    mask=np.isin(T,changed)
    mesh['normals'][mask]=normals(mesh['v'],T)[mask]
    np.savez(work/'surface.npz',**mesh)
