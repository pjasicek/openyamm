"""Resolve residual motion after projecting the high grid back onto ten chains."""
from motion import *
data=dict(np.load(w/'seated.npz'))
data['weights']=W
chains=np.array([[idx(f'B_Cloak_{j}_{i}') for i in range(4)] for j in range(10)])
def bends(q):
    for _ in range(24):
        vec=unit(np.diff(q,axis=2))
        d=(vec[:,:,:-1]*vec[:,:,1:]).sum(-1)
        t=np.clip((.718-d)*.91,0,.4)
        q[:,:,1]+=t[:,:,0,None]*(q[:,:,0]*.75+q[:,:,2]*.25-q[:,:,1])
        q[:,:,2]+=t[:,:,1,None]*(q[:,:,1]*.34+q[:,:,3]*.66-q[:,:,2])

def hem_control(p,r):
    # Project velocity of the reduced strip against its closest leg landmarks.
    bones=chains[:,-1]
    ids=coat[1,-1]
    body=p[:,[idx('B_'+l+'_'+joint) for l,_,_ in hands for joint in ['Calf','Thigh','Foot']]]
    speed=norm(np.diff(body,axis=0),axis=-1)*1.47
    start=np.array([skin(a,b,ids) for a,b in zip(p,r)])
    influence=W[ids][:,bones]
    inv=np.linalg.pinv(influence)
    adjust=np.zeros_like(p[:,bones])
    settled=np.flatnonzero(speed.max(1)>1.e-7)[-1]+1
    p[settled:,bones]=p[-1,bones]
    for _ in range(1750):
        h=start+influence@adjust
        near=norm(h[:-1,:,None]-body[:-1,None],axis=3).argmin(2)
        limit=np.take_along_axis(speed,near,axis=1)
        dist=np.diff(h,axis=0)
        error=np.maximum(0,norm(dist,axis=2)-limit)
        impulse=inv@(error[...,None]*unit(dist))
        adjust[1:-1]+=.45*(impulse[1:]-impulse[:-1])
        adjust[settled:]=0
    p[:,bones]+=adjust
def pull_flap(p,r):
    # The free point follows the nearer knee on an advancing leg.
    from scipy.ndimage import gaussian_filter1d
    tri=T[G=='Leg']
    bones=[idx(f'B_Panel_{i}') for i in [2,3]]
    for _ in range(3):
        moves=[]
        for x,q in zip(p[:-1],r[:-1]):
            v=skin(x,q)
            triangles=v[tri]
            pinv=np.linalg.pinv((triangles[:,1:]-triangles[:,:1]).transpose(0,2,1))
            shift=[]
            for row in [3,6]:
                tip=v[panel[1,row]].mean(0)
                uv=np.einsum('ijk,ik->ij',pinv,tip-triangles[:,0])
                weights=np.maximum(0,np.c_[1-uv.sum(1),uv])
                weights/=weights.sum(1,keepdims=True)
                toward=np.einsum('ij,ijk->ik',weights,triangles)-tip
                delta=toward[norm(toward,axis=1).argmin()]
                shift.append(unit(delta)*max(0,norm(delta)-(.075 if row==3 else .042)))
            moves.append(shift)
        p[:-1,bones]+=gaussian_filter1d(np.array(moves),1.25,axis=0,mode='wrap')
        p[-1]=p[0]

for key in [*cycles,'Attack','Cast','Death','Dead','Hit']:
    p,r=data[key+'X'],data[key+'R']
    # Let the right fold ride over the bodice as the shoulder rolls back.
    peaks={'Jog':(24,27,28,31,.0014),'Death':(47,49,49,51,.0008),'Hit':(10,14,15,20,.0048)}
    if key in peaks:
        a,b,c,d,clearance=peaks[key]
        rise=envelope(np.arange(len(p)),a,b,c,d)*clearance
        p[:,chains[:2,0]]+=rise[:,None,None]*(r[:,3,None,:,1]+r[:,3,None,:,2])*np.array([.56,2.1])[:,None]
    if key=='Hit':continue
    if key in cycles:
        pull_flap(p,r)
        continue
    if key=='Dead':
        p[:],r[:]=data['DeathX'][-1],data['DeathR'][-1]
    else:
        f=np.arange(len(p))
        if key in ['Attack','Death']:
            # Keep the new binding behind the rotating deltoid.
            lift=envelope(f,36,41,50,54) if key=='Attack' else envelope(f,39,42,45,48)
            p[:,chains[:2,0]]+=.0045*lift[:,None,None]*r[:,3,None,:,1]
            p[:,chains[:2,1]]+=.012*lift[:,None,None]*r[:,3,None,:,1]
        if key=='Cast':
            lift=(envelope(f,55,59,61,65)+envelope(f,42,46,49,53))[:,None]
            p[:,chains[:2,0]]+=.004*lift[:,None,:]*r[:,3,None,:,1]
            p[:,chains[:2,1]]+=.020*lift[:,None,:]*r[:,3,None,:,1]
        if key=='Death':
            lift=envelope(f,40,43,45,48)[:,None]
            p[:,chains[:2,1]]+=.026*lift[:,None,:]*r[:,3,None,:,1]
            # Keep the sheet inflated above the rising left heel until the toe settles.
            bubble=envelope(f,19,41,48,55)
            for i,amount in enumerate([0,0,0,0,0,.02,.061,.123,.175,.193]):
                p[:,chains[i,3],2]+=bubble*amount
                p[:,chains[i,2],2]+=bubble*amount*.54
            # The ridge at the back must clear the hip leather. Let both ends
            # of the lining come to rest at ground level.
            ease=smooth((f-48)/6)
            p[:,chains[3:7,1],2]+=.029*ease[:,None]
            p[:,chains[3:7,2],2]+=.008*ease[:,None]
            p[:,chains[[4,5],3],2]-=.04*ease[:,None]
            for i in [0,9]:
                p[:,chains[i,3],2]-=.008*ease
            hem_control(p,r)
        q=p[:,chains]
        bends(q)
        p[:,chains]=q
# A single damped follow-through after the pelvis commits, with a later
# peak at the bottom of the sheet than at the knees.
for key,travel,timing in [('Attack',.148,(22,52,53,82)),('Cast',.139,(30,59,60,85)),
                          ('Hit',.091,(2,17,18,41)),('Fidget',.038,(9,49,51,109)),
                          ('Standing',.007,(0,79,80,160))]:
    p=data[key+'X']
    for row,gain in [(2,.54),(3,1.)]:
        t=np.arange(len(p))+(4 if row==2 else 0)
        wave=envelope(t,*timing)
        wave*=smooth(np.minimum(np.arange(len(p)),np.arange(len(p))[::-1])/6)
        p[:,chains[:,row],1]+=travel*gain*wave[:,None]
        p[:,chains[:,row],2]+=travel**2*gain*wave[:,None]**2
    q=p[:,chains]
    bends(q)
    p[:,chains]=q
for key in roles:
    p,r=data[key+'X'],data[key+'R']
    v=np.stack([skin(a,b) for a,b in zip(p,r)])
    np.save(w/(key+'_skin.npy'),v.astype(np.float32))
np.savez(w/'motion.npz',**data)
