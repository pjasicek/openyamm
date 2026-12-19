"""Fit a damped mass-spring grid to the animated back and thighs, then sample the skin joints."""
from motion import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.interpolate import interp1d

def fine(x):
    for axis in (1,2):
        u=np.arange(x.shape[axis])
        x=interp1d(u,x,axis=axis)(np.arange(0,u[-1]+.5,.5))
    return x

def drape(target,lower,pinned,weight,cycle,gravity):
    x=target.copy()
    # Alternate distance and time constraints. Inertia is solved on the whole clip,
    # including a wrapped neighbourhood across a gait seam.
    for _ in range(14):
        previous=np.roll(x,1,axis=0)
        following=np.roll(x,-1,axis=0)
        if not cycle:following[-1]=x[-1]
        x+=.24*(previous-x)+.17*(following-x)+.16*(target-x)
        x[...,2]-=gravity
        for axis in (1,2):
            v=np.diff(x,axis=axis)
            stretch=1-weight[axis-1]/np.maximum(norm(v,axis=-1),1e-8)
            corr=.31*stretch[...,None]*v
            a=x.swapaxes(0,axis)
            c=corr.swapaxes(0,axis)
            a[:-1]+=c
            a[1:]-=c
        x[:,0]=target[:,0]
        if not cycle:x[0]=target[0]
        lower(x)
        x[pinned]=target[pinned]
    return x

support=T[np.isin(G,['Skin','Bodice','Neck','Arm','Leather edge'])&(V[T,2].max(1)>1.16)]
surface_ids,remap=np.unique(support,return_inverse=True)
remap=remap.reshape(support.shape)
def seats(p,r):
    # Refit the outer stations against the posed shoulder along the common
    # upward / posterior normal. Both lining and shell use the same correction.
    mesh=(skin(p,r,surface_ids)-p[3])@r[3]
    basis=np.stack([I[0],unit(Y-Z),unit(Y+Z)],axis=1)
    tris=mesh[remap]@basis
    a,b,c=tris.transpose(1,0,2)
    u,v=b-a,c-a
    determinant=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    for i,col in ((0,0),(1,3),(8,17),(9,20)):
        l,sign=('R',-1) if i<2 else ('L',1)
        joint=idx(f'B_Cloak_{i}_0')
        A=idx('B_'+l+'_UpperArm')
        E=idx('B_'+l+'_Forearm')
        arm=r[3].T@unit(p[E]-p[A])
        fold=smooth((arm[2]+1)/.92)
        behind=smooth((arm[1]-.02)/.50)
        orig=V[coat[1,3:6,col]]
        target=orig-H[3]
        target[:,0]-=sign*(.040*fold+.022*behind)
        points=np.vstack([target,.5*(target[1:]+target[:-1])])@basis
        d=points[:,None,:2]-a[None,:,:2]
        det=np.where(abs(determinant)<1e-10,1e-10,determinant)
        x=(d[:,:,0]*v[:,1]-d[:,:,1]*v[:,0])/det
        y=(d[:,:,1]*u[:,0]-d[:,:,0]*u[:,1])/det
        delta=a[:,2]+x*u[:,2]+y*v[:,2]-points[:,2:]
        loss=np.where((x>=0)&(y>=0)&(x+y<=1),delta,-1.).max(1)
        # Fit pitch to the two contact samples instead of lifting a whole rail.
        pitch=np.clip((loss[1]-loss[0])/.032,-.045,.085) if min(loss[:2])>-.1 else 0
        rail=rot(I[0],pitch)
        gain=(orig-orig[1])@(rail-I).T
        correction=np.vstack([gain,.5*(gain[1:]+gain[:-1])])@basis[:,2]
        bias=np.clip((loss-correction).max()+.0046,-.009,.056)
        shift=(target[0]-orig[0]+H[3])+bias*basis[:,2]
        p[joint]=p[3]+r[3]@(orig[1]-H[3]+shift+rail@(H[joint]-orig[1]))
        r[joint]=r[3]@rail
    for i in range(2,8):
        joint=idx(f'B_Cloak_{i}_0')
        p[joint]=p[3]+r[3]@(H[joint]-H[3]+Y*.014)
        r[joint]=r[3]

def solve(key,X,R):
    prone=key=='Death'
    loop=key in cycles
    dt=np.arange(len(X))/2
    fade=smooth(dt/5) if prone else smooth(np.minimum(dt,dt[-1]-dt)/5)
    fall=smooth((dt-13)/13) if prone else np.zeros(len(X))
    land=smooth((dt-21)/6) if prone else np.zeros(len(X))
    grid=V[coat[:,4:]].mean(0)
    tab=V[panel].mean(0)
    outer=np.empty((len(X),*grid.shape))
    front=np.empty((len(X),*tab.shape))
    belt=part('Leg','Boot','Cuff','Heel','Stud','Sole','Bodice','Belt','Leather edge','Gold')
    belt=belt[(V[belt,2]<1.15)&(abs(V[belt,0])<.19)]
    peak=[]
    for f,(p,r) in enumerate(zip(X,R)):
        hip=p[0]
        chest=p[3]
        top=chest+(grid-H[3])@r[3].T
        bottom=hip+(grid-H[0])@r[0].T
        # The standing hem hangs vertically even as the pelvis turns.
        free=hip+(grid-H[0])@slerp(I,r[0],.17).T
        free[...,2]=grid[...,2]
        free[...,0]=mix(free[...,0],grid[...,0],.51)
        free[...,1]+=max(0,.01-hip[1])+.50*max(0,.936-hip[2])
        if key=='Jog':free[...,1]+=.285
        if key=='Walking':free[...,1]+=.061
        free=mix(free,bottom,fall[f])
        low=mix(bottom,free,np.array([0,0,.03,.38,.84,1])[:,None,None])
        q=mix(top,low,np.array([0,.27,.68,.96,1,1])[:,None,None])
        q[1:3,:,1]+=(1-fall[f])*np.array([.037,.057])[:,None]
        for j,c in enumerate(grid[0]):
            clav=idx('B_'+('L' if j>10 else 'R')+'_Clavicle')
            q[0,j]=mix(q[0,j],p[clav]+r[clav]@(c-H[clav]),np.clip((abs(c[0])-.05)/.11,0,1))
        # Free the arm swing along the side seams.
        side=smooth((abs(grid[...,0])-.108)/.088)
        tuck=np.array([.008,.025,.060,.065,0,0])[:,None]
        q-=side[...,None]*tuck[...,None]*np.sign(grid[...,0:1])*r[3,:,0]*(1-fall[f])
        if prone:
            # At impact spread the sides along the ground, leaving a trough between the boots.
            d=abs(grid[...,0])
            arch=np.interp(d,[0,.06,.114,.16,.218,.26,.35],[.126,.20,.228,.226,.194,.014,.009])
            arch[2:4]=np.maximum(arch[2:4],.349-.211*smooth((d[2:4]-.13)/.111))
            q[2:,:,2]=mix(q[2:,:,2],arch[2:],land[f])
        outer[f]=q
        body=skin(p,r,belt)
        peak.append(body)
        front[f]=hip+(tab-H[0])@r[0].T
    # Contact in the plane of a sheet. The front grid works in pelvis coordinates.
    back=fine(outer)
    flap=fine(front)
    for cloth,form,sign,bias in ((back,grid,1,.00052),(flap,tab,-1,.00017)):
        bound=np.empty(cloth.shape[:-1])
        axis=np.tile(Y*sign,(len(X),1))
        if sign==-1:axis=-R[:,0,:,1]
        for f,q in enumerate(cloth):
            b=peak[f]
            frame=R[f,0] if sign==-1 else I
            local=q.reshape(-1,3)@frame
            body=b@frame
            tree=cKDTree(body[:,[0,2]])
            dist,ii=tree.query(local[:,[0,2]],k=30)
            candidates=sign*body[ii,1]-np.maximum(0,dist-.018)*1.32
            obstacle=candidates.max(1)+(.029 if sign>0 else .015)
            if sign>0:
                obstacle=mix(obstacle,local[:,1]-.03,fall[f])
            bound[f]=obstacle.reshape(q.shape[:2])
        if sign>0:
            bound[:,0]=-10
        else:
            bound[:,:2]=-10
        def lower(x):
            gap=bound-np.einsum('fijc,fc->fij',x,axis)
            x+=np.maximum(0,gap)[...,None]*axis[:,None,None,:]
            x[...,2]=np.maximum(x[...,2],.009)
        lower(cloth)
        cloth[:]=gaussian_filter1d(cloth,.85,axis=0,mode='wrap' if loop else 'nearest')
        rest=fine(form[None])[0]
        lengths=[norm(np.diff(rest,axis=i),axis=2) for i in [0,1]]
        pinned=np.zeros(len(X),bool)
        if not loop:pinned[0]=True
        if not loop and not prone:pinned[-1]=True
        if loop:
            cloth[:-1]=drape(cloth[:-1],lambda v:lower_loop(v,lower),pinned[:-1],lengths,True,bias)
            cloth[-1]=cloth[0]
        else:
            cloth[:]=drape(cloth,lower,pinned,lengths,False,bias)
        lower(cloth)
    for f,(p,r) in enumerate(zip(X,R)):
        for n,col in enumerate(columns):
            for j,row in enumerate([0,2,4,5]):
                b=idx(f'B_Cloak_{n}_{j}')
                p[b]=back[f,row*2,col*2]
                r[b]=slerp(r[3],slerp(I,r[0],.17+.83*fall[f]),[0,.62,1,1][j])
        seats(p,r)
        for j,row in enumerate([0,2,3,5]):
            b=idx('B_Panel_'+str(j))
            p[b]=flap[f,2*row].mean(0)
            a=flap[f,2*row+2].mean(0)-p[b]
            r[b]=aim(r[0]@(tab[row+1]-tab[row]).mean(0),a)@r[0]
            if j<2:r[b]=slerp(r[0],r[b],.2)
            if prone:r[b]=slerp(r[b],r[0],land[f])
        # Project the four fitted ribs against the most forward thigh inside each strip.
        # This second projection removes error from reducing the fine sheet to four joints.
        ids=[idx('B_Panel_'+str(j)) for j in range(4)]
        leg=(peak[f]-p[0])@r[0]
        leg=leg[(abs(leg[:,0])<.115)&(leg[:,2]<.046)]
        tabids=panel[1].ravel()
        for _ in range(3):
            loc=(skin(p,r,tabids)-p[0])@r[0]
            dz=abs(loc[:,None,2]-leg[None,:,2])
            dx=abs(loc[:,None,0]-leg[None,:,0])
            surface=(leg[None,:,1]+np.maximum(0,dz-.023)*1.24+np.maximum(0,dx-.023)*1.08).min(1)
            short=np.maximum(0,loc[:,1]-surface+.011)
            for b in ids:
                correction=np.max(short[W[tabids,b]>.15])
                p[b]-=r[0,:,1]*correction
        if prone:
            # Follow the contact normal up from rearward to vertical in the collapse.
            backdir=unit(mix(Y,Z,smooth((f/2-14)/9)))
            leg=peak[f]
            side=unit(np.cross(I[0],backdir))
            for j,row in [(1,6),(2,8),(3,9)]:
                for n,col in enumerate(columns):
                    b=idx(f'B_Cloak_{n}_{j}')
                    diff=leg-p[b]
                    gap=norm(np.c_[diff@I[0],diff@side],axis=1)
                    intrude=(diff@backdir-np.maximum(0,gap-.078)*1.6).max()+.050
                    if f>22:p[b]+=max(0,intrude)*backdir
                    if j>=2 and n in (0,9):p[b,2]=mix(p[b,2],.009,smooth((f/2-25)/5))
                    if j>=2 and n in (4,5):p[b,2]-=.042*land[f]
                    if j>=2 and n in (7,8,9):p[b]+=backdir*.11*envelope(f,26,32,34,41)
            for obj in [panel,coat]:
                z=skin(p,r,obj.ravel())[:,2].min()
                if z<.002:p[[i for i in np.flatnonzero(W[obj.ravel()].sum(0)) if names[i].startswith(('B_Cloak_','B_Panel_'))],2]+=.002-z
    if not loop and not prone:
        for i in range(10):
            b=idx(f'B_Cloak_{i}_3')
            # Friction at the bottom of the hanging garment arrests residual oscillation.
            X[:,b]=X[0,b]
            R[:,b]=R[0,b]
    if prone:
        # Redistribute the hem's travel to the actual advance of the slower boot.
        feet=X[:,[idx('B_L_Foot'),idx('B_R_Foot')]]
        travel=np.r_[0,np.cumsum(norm(np.diff(feet,axis=0),axis=-1).min(1))]
        phase=travel/travel[-1]
        for j in range(10):
            b=idx(f'B_Cloak_{j}_3')
            for f,t in enumerate(phase):
                arch=np.sin(t*np.pi)
                X[f,b]=mix(X[0,b],X[-1,b],t)+arch*np.array([0,.076,.228])
                R[f,b]=slerp(R[0,b],R[-1,b],t)
            above=idx(f'B_Cloak_{j}_2')
            X[:,above,2]=np.maximum(X[:,above,2],X[:,b,2]-.02)
    # Bend constraint on the reduced chain, where a coarse span can bridge several folds.
    for i in range(10):
        joints=[idx(f'B_Cloak_{i}_{j}') for j in range(4)]
        q=X[:,joints]
        for _ in range(7):
            a=unit(np.diff(q,axis=1))
            dot=np.sum(a[:,:-1]*a[:,1:],axis=-1)
            t=np.clip((.724-dot)*.87,0,.4)
            if prone:t*=1-land[:,None]
            q[:,1]+=t[:,0,None]*(q[:,0]*.75+q[:,2]*.25-q[:,1])
            q[:,2]+=t[:,1,None]*(q[:,1]*.34+q[:,3]*.66-q[:,2])
        X[:,joints]=q
    return X,R

def lower_loop(x,lower):
    both=np.concatenate((x,x[:1]))
    lower(both)
    x[:]=both[:-1]

if __name__=='__main__':
    data=dict(np.load(w/'body.npz'))
    for key in roles:
        x,r=data[key+'X'],data[key+'R']
        if key=='Dead':
            x[:],r[:]=data['DeathX'][-1],data['DeathR'][-1]
        else:
            solve(key,x,r)
        if key not in (*cycles,'Standing','Dead'):
            x[0],r[0]=data['StandingX'][0],data['StandingR'][0]
        if key=='Death':
            for i in range(10):
                b=idx(f'B_Cloak_{i}_3')
                x[:12,b],r[:12,b]=data['StandingX'][0,b],data['StandingR'][0,b]
        if key not in (*cycles,'Death','Dead'):
            for i in range(10):
                b=idx(f'B_Cloak_{i}_3')
                x[:,b],r[:,b]=data['StandingX'][0,b],data['StandingR'][0,b]
        if key!='Death':x[-1],r[-1]=x[0],r[0]
        v=np.stack([skin(p,q) for p,q in zip(x,r)])
        print(key,round(v[:,:,2].min(),4),np.round(v[:,coat[0,-1],1].max(),3),flush=True)
        assert np.isfinite(v).all()
        np.save(w/(key+'_skin.npy'),v.astype(np.float32))
    np.savez(w/'drape_motion.npz',**data)
