"""World-space choreography. One hand stays open, the other closes on the cross-grip."""
import fallen
from anim import *
from anim import _j
from plant import feet
from geo import Mesh
from scipy.interpolate import PchipInterpolator,CubicSpline
X,Y,Z=np.eye(3)
import os
OUT=Path(os.environ.get('NATF_CLIPS',P/'work/clips.npz')); ONLY=os.environ.get('NATF_ONLY','').split()          # NATF_ONLY="Attack Hit": the other clips stay as they are in the file
out={}
rad=np.deg2rad
def q(t,*values):
    x,y=zip(*values)
    return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
def vel(a):return np.r_[0,np.linalg.norm(np.diff(a,axis=0),axis=-1)*30]
def child(R,i):
    a=r.par[i]
    R[:,i]=R[:,a]@BR[a].T@BR[i]
def follow(R,name):child(R,ix[name])
def locs(R,root,name):return r.fk(R,root)[:,ix[name]]
old=rt.Donor(r,'OLD')
clan=rt.Donor(r,DK['clan'][0])
def wrist(R,s,dors):
    h=ix[f'B_{s}_Hand']
    f=ix[f'B_{s}_Forearm']
    e=-R[:,f,:,0]
    set_hand(R,s,e,-dors)
    if s=='L':
        fingers(R,s,[[49,50],[58,70],[61,69],[62,66],[54,46]])
        # Oppose the thumb across the curled index, in shield space.
        frame=R[:,h]@BR[h].T@BR[ix['LeafShield']]
        for j,d in enumerate(([-.68,.02,-.76],[-.81,-.50,.24])):
            i=ix['B_L_Finger1'+str(j+1)]
            a=-R[:,i,:,0]
            b=frame@unit(np.array(d))
            delta=Ro.from_rotvec(unit(np.cross(a,b))*np.arccos((a*b).sum(1))[:,None])
            R[:,i]=delta.as_matrix()@R[:,i]
    else: fingers(R,s,[[1,3],[1,1],[3,4],[4,6],[5,7]],{2:-4,5:4})
def finish(R):
    twists(R)
    for k,n in [('L','LeafShield'),('R','ForearmBlade')]:
        h=ix[f'B_{k}_Hand']; f=ix[f'B_{k}_ForearmTwist']
        R[:,f]=R[:,h]@BR[h].T@BR[f]
        arm='B_'+k+'_'
        upper=ix[arm+'UpperArm']
        fore=ix[arm+'Forearm']
        R[:,ix[arm+'ForearmBend']]=mix(R[:,upper]@BR[upper].T@BR[fore],R[:,fore],.5)
        # Keep the twist continuous even when the palm turns over in the fall.
        rel=R[:,fore].transpose(0,2,1)@R[:,f]
        roll=np.unwrap(np.arctan2(rel[:,2,1],rel[:,1,1]))
        for j in (1,2,3):
            R[:,ix[arm+'ForearmRoll'+str(j)]]=R[:,fore]@rx(roll*j/4)
        follow(R,n)
    follow(R,'BladeTip')
# The accepted blow was solved for this point of the blade. The blade was made longer later, beyond it; the point stays.
STRIKE=np.array([0.,-.477,.051])
def edge(R,root):
    i=ix['ForearmBlade']
    return r.fk(R,root)[:,i]+R[:,i]@STRIKE
def shield(R,root,offset,roll=0,pole=(.87,.52,-.96)):
    a=locs(R,root,'B_L_UpperArm')
    arm(R,root,'L',a+offset,pole)
    u=R[:,ix['B_L_Forearm'],:,0]
    outward=unit(np.cross(u,Z))
    wrist(R,'L',Ro.from_rotvec(u*rad(np.broadcast_to(roll+8,len(R)))[:,None]).apply(outward))
LEAF=Mesh.load(P/'work/shield.npz').tris()[0]
def lowest(R,root,floor=0):
    i=ix['LeafShield']
    return (R[:,i,2,:]@LEAF.T).min(1)+r.fk(R,root)[:,i,2]-floor
def _dense():
    v,f,_=Mesh.load(P/'work/shield.npz').tris(); v=np.vstack([v,*(np.stack([v[f]@np.array(b_) if 0 else (v[f]*np.array(b_)[None,:,None]).sum(1)]).reshape(-1,3) for b_ in ([.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]))]); return v[np.unique((v/.012).round().astype(int),axis=0,return_index=True)[1]]
LEAFP=_dense()
LEGF=F[(np.isin(PT,['Skin','Lining','Panel.L','Legging.L','HipCord.R','Legging.R'])&(r.V[:,2]<.95)&(ARM['L']+ARM['R']<.1))[F].all(1)]
def leg_trees(R,root):
    v=r.skin(R,r.fk(R,root)); return [Tree(x,LEGF) for x in v]
def leg_gap(R,root,trees):
    i=ix['LeafShield']; x=np.einsum('nij,vj->nvi',R[:,i],LEAFP)+r.fk(R,root)[:,i,None]; o=np.zeros(len(x))
    for k,(t,q) in enumerate(zip(trees,x)): d,_,w,_,n=t.near(q,.2); o[k]=np.where((((q-w)*n).sum(1)<0)&(d<.06),-d,d).min()
    return o
def shield_clear(R,root,l,sr,pole=(.87,.52,-.96),loop=False,ends=True,margin=.034,name='',fixed=(),only=None):
    """The arm keeps the long leaf off the floor: the smallest smooth change of the hand's place that does it."""
    n=len(R); l=np.broadcast_to(np.asarray(l,float),(n,3)).copy(); d=np.zeros((n,3)); I=np.eye(n)
    if loop: D2=np.roll(I,1,0)+np.roll(I,-1,0)-2*I
    else: D2=np.diff(I,n=2,axis=0)
    keep=np.kron(.004*I+.6*D2.T@D2,np.eye(3))
    hold=[0,n-1] if ends else []
    for q_ in list(hold)+list(fixed): keep[3*q_:3*q_+3,3*q_:3*q_+3]+=1e4*np.eye(3)
    def low_at(e):
        shield(R,root,l+e,sr,pole); finish(R)
        return lowest(R,root)
    first=low_at(d); trees=leg_trees(R,root); firstleg=leg_gap(R,root,trees)
    def both(e):
        a_=low_at(e); return np.minimum(a_-margin,leg_gap(R,root,trees)-.016)
    for turn_ in range(40):
        c=both(d)
        if only is not None: c=np.where(only,c,1.)
        need=np.maximum(0,.001-c)
        if need[1:-1].max()<.0015: break
        J=np.stack([(both(d+q_*2e-3)-c)/2e-3 for q_ in np.eye(3)],1)
        A=keep.copy(); g=-keep@d.ravel(); on=np.flatnonzero(c<.002)
        for i_ in on:
            a_=slice(3*i_,3*i_+3); A[a_,a_]+=6*np.outer(J[i_],J[i_]); g[a_]+=6*J[i_]*(.001-c[i_])
        d+=np.clip(np.linalg.solve(A,g).reshape(n,3),-.03,.03)
        if loop: d[-1]=d[0]
    c=low_at(d)
    g_=leg_gap(R,root,trees); print(name,'shield arm: lowest mm',int(first.min()*1e3),'->',int(c.min()*1e3),'from the legs',int(firstleg.min()*1e3),'at',int(firstleg.argmin()),'->',int(g_.min()*1e3),'rounds',turn_,'hand moved mm',np.round(d*1e3).astype(int).tolist())
    return l+d
def sword(R,up,hinge,bend,roll=0,windup=False):
    # Flexion is independent of swing. Use a continuous hinge through full extension.
    u=unit(np.broadcast_to(up,(len(R),3)))
    h=np.broadcast_to(hinge,u.shape)
    h=unit(h-u*(h*u).sum(1)[:,None])
    if windup:
        # Parallel transport the elbow plane over the lateral lift. Spread its roll over the whole wind-up.
        transport=[h[0]]
        for x,y in zip(u[:11],u[1:12]):
            c=np.cross(x,y)
            transport.append(Ro.from_rotvec(unit(c)*np.arccos(np.clip(x@y,-1,1))).apply(transport[-1]))
        start=transport[-1]
        delta=math.atan2(np.cross(start,h[11])@u[11],start@h[11])
        h[:12]=Ro.from_rotvec(u[:12]*np.linspace(0,delta,12)[:,None]).apply(transport)
    upper=np.stack([-u,h,np.cross(-u,h)],axis=2)
    R[:,ix['B_R_UpperArm']]=upper
    fore=upper@ry(rad(-np.asarray(bend)))
    R[:,ix['B_R_Forearm']]=fore
    wrist(R,'R',-(fore@rx(rad(roll)))[:,:,1])
SINK=.080
def apart(R,root,s,target,least=.40):
    """the ankle never closer to the hip joint than this (bent knee about 58 degrees): the foot slides away from her along the floor"""
    d=target-r.fk(R,root)[:,ix[f'B_{s}_Thigh']]; away=unit(np.c_[d[:,0],d[:,1]-.12,0*d[:,2]]); need=least**2-(d**2).sum(1); bb=(d*away).sum(1); x=np.where(need>0,-bb+np.sqrt(np.maximum(bb**2+need,0)),0.)
    return target+away*gaussian_filter1d(np.maximum(x,gaussian_filter1d(x,1.2)),.8)[:,None]
def gather(R,root,t,name,fall=None):
    p=r.fk(R,root)
    thighs=np.stack([p[:,ix[f'B_{s}_Calf']]-p[:,ix[f'B_{s}_Thigh']] for s in 'LR'],1)
    theta=np.arctan2(-thighs[:,:,1],-thighs[:,:,2])
    moving=name in ('Walk2','Jog','Sprint')
    # Swing the front point with the leading thigh. The back shares the pelvis rotation.
    beta=np.maximum(theta.max(1)-.104,0)
    side=(theta[:,0]-theta[:,1])*.18
    seated=np.zeros_like(t) if fall is None else ss(.24,.57,t)
    for k in range(1,11): R[:,ix[f'B_Pelt{k}']]=R[:,0]@BR[0].T
    R[:,ix['B_Fringe']]=mix(ry(side)@rx(-.66*beta-.04),R[:,0]@BR[0].T,.29+.71*seated)
    # Fit the cross sections to a sagittal profile sampled on the moving thighs.
    # Work in body space as she falls, measuring up from the floor on landing.
    basis=rx(-fall if fall is not None else t*0)
    ids=[ix[f'B_Loin{j}'] for j in range(1,12)]
    centre=(R[:,0]@BR[0].T)@np.array([0,-.131,-.002])
    anchor=np.einsum('nji,nj->ni',basis,centre)
    depth=np.linspace(0,.61,154)
    u=depth/.493
    col=np.linspace(-1,1,25)
    surface=np.isin(PT,['Lining','Skin','HipCord.R','Panel.L','Edging.L'])&(r.V[:,2]<1.16)&(ARM['L']+ARM['R']<.1)
    faces=F[surface[F].all(1)]
    posed=r.skin(R,p)
    curves=[]
    trees=[]
    arc=Bp[ids[0],2]-Bp[ids,2]
    for i,rot in enumerate(basis):
        cloud=(posed[i]-root[i])@rot
        x0,y0,z0=anchor[i]
        swing=ss(0,.188,depth)*(1-seated[i])
        x=x0*(1-swing)-.061*np.tanh(9*side[i])*swing+seated[i]*.277*ss(0,.365,depth)
        width=.059+.016*u
        xgrid=x[:,None]+width[:,None]*col
        grid=np.stack(np.broadcast_arrays(xgrid,-.83,z0-depth[:,None]),axis=2)
        trees.append(Tree(cloud,faces))
        hit=trees[-1].ray(grid.reshape(-1,3),Y)[0].reshape(xgrid.shape)
        forward=np.max(np.nan_to_num(.83-hit,nan=-1.),axis=1)
        # Keep a soft return below the forward thigh. At rest the centre is vertical.
        plane=-y0-.023*ss(.015,.23,depth)-.337*seated[i]*ss(.105,.4,depth)
        support=maximum_filter1d(forward,5)
        h=np.maximum(plane,support+.016)
        h=np.maximum.accumulate(h+.16*depth)-.16*depth
        h=h*(1-seated[i])+seated[i]*np.maximum(plane,support+.016)
        h=gaussian_filter1d(h,6)
        line=np.c_[x,-h,z0-depth]
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        curves.append(np.stack([np.interp(arc,length,v) for v in line.T],axis=1))
    path=np.array(curves)
    def ease(a,sigma):
        if not moving:return gaussian_filter1d(a,sigma,axis=0,mode='nearest')
        z=gaussian_filter1d(a[:-1],sigma,axis=0,mode='wrap')
        return np.concatenate([z,z[:1]])
    lag=ease(path,1.08)
    if moving:lag=np.concatenate([lag[-2:-1],lag[:-1]])
    path[:,6:]+=np.linspace(0,.78,5)[None,:,None]*(lag[:,6:]-path[:,6:])
    path=ease(path,.8)
    if fall is not None:
        # Roll off the outer curve of the lower thigh, then let the hem drop beside it.
        rest=np.array([[86,0,102],[112,-42,101],[146,-77,88],[180,-105,67],[214,-134,43],
                       [249,-163,23],[286,-189,3],[317,-211,-27],[344,-226,-61],[364,-239,-101],
                       [377,-248,-147]])*.00104
        # The cloth sinks as far as the legs under it allow; settle() keeps it off the skin.
        rest[:,2]-=SINK*np.array([.35,.8,1,1,1,1,.9,.6,.3,.1,0])
        path+=ss(.70,1.08,t)[:,None,None]*(rest@basis-path)
    if name=='Attack':
        path[:,:,2]=np.maximum(path[:,:,2],.023-root[:,2,None])
    # Project the eased cloth back outside the legs, including the edges between bones.
    offsets=r.V[PT=='Loin'].reshape(2,11,9,3)[1]-Bp[ids,None]
    if fall is not None:
        leaf,leaf_faces,_=Mesh.load(P/'work/shield.npz').tris()
        mount=ix['LeafShield']
    def lift_off(curve,tree):
        slope=np.gradient(curve,axis=0)
        m=rx(np.arctan2(slope[:,1],-slope[:,2]))
        row=curve[:,None]+offsets@m.transpose(0,2,1)
        pts=np.concatenate([row,.5*(row[:,1:]+row[:,:-1])],axis=1)
        pts=np.concatenate([pts,.5*(pts+pts[np.r_[1:11,10]])],axis=1)
        rim=pts[:,[0,8,17,25]]+np.array([-.008,.008,-.008,.008])[None,:,None]*X
        pts=np.concatenate([pts,rim,rim-.005*Z,rim+.005*Z],axis=1)
        grid=pts.copy()
        grid[:,:,1]=-.88
        y=tree.ray(grid.reshape(-1,3),Y)[0].reshape(grid.shape[:2])-.88
        need=np.nan_to_num(pts[:,:,1]-y+.0095,nan=0.).max(1)
        return np.maximum(0,need[None,:]-.022*abs(np.subtract.outer(np.arange(11),np.arange(11)))).max(1)
    def settle(curve,i,tree):
        if fall is not None and t[i]>.7:
            # At rest part of the hem falls onto the face of the grounded shield.
            shield=(leaf@R[i,mount].T+p[i,mount]-root[i])@basis[i]
            tree=Tree(np.vstack((tree.v,shield)),np.vstack((tree.f,leaf_faces+len(tree.v))))
        for _ in range(4):
            slope=np.gradient(curve,axis=0)
            m=rx(np.arctan2(slope[:,1],-slope[:,2]))
            row=curve[:,None]+offsets@m.transpose(0,2,1)
            pts=np.concatenate([row,.5*(row[:,1:]+row[:,:-1])],axis=1)
            pts=np.concatenate([pts,.5*(pts+pts[np.r_[1:11,10]])],axis=1)
            # The outer pleat can graze an inner knee nearly parallel to a forward ray.
            rim=pts[:,[0,8,17,25]]+np.array([-.008,.008,-.008,.008])[None,:,None]*X
            pts=np.concatenate([pts,rim,rim-.005*Z,rim+.005*Z],axis=1)
            grid=pts.copy()
            grid[:,:,1]=-.88
            y=tree.ray(grid.reshape(-1,3),Y)[0].reshape(grid.shape[:2])-.88
            need=np.nan_to_num(pts[:,:,1]-y+.0095,nan=0.).max(1)
            if need.max()<.0001:break
            adjust=np.maximum(0,need[None,:]-.022*abs(np.subtract.outer(np.arange(11),np.arange(11))))
            curve[:,1]-=adjust.max(1)
        if moving:
            # At the change of lead, easing alone can lift the whole panel clear.
            # Let it settle onto the nearest leg without cancelling the hem lag.
            slope=np.gradient(curve,axis=0)
            m=rx(np.arctan2(slope[:,1],-slope[:,2]))
            cloth=r.V[PT=='Loin'].reshape(2,11,9,3)-Bp[ids,None]
            samples=(curve[:,None]+cloth@m.transpose(0,2,1)).reshape(-1,3)
            distance,_,nearest,_,_=tree.near(samples)
            k=distance.argmin()
            if distance[k]>.015:
                curve+=(nearest[k]-samples[k])*(1-.012/distance[k])
    for i,tree in enumerate(trees):
        settle(path[i],i,tree)
    if moving or name=='Attack':
        # Soften the change of support across keys without relaxing through the knees.
        for _ in range(2):
            smooth=ease(path,1.05)
            for i,tree in enumerate(trees):
                if not moving and (i<2 or i>len(t)-3):continue
                path[i]+=(smooth[i]-path[i])*[.48,.78,.26]
                settle(path[i],i,tree)
    if moving:
        # One soft swing for every step of a leg: the slow part of the movement only, lifted off the
        # thighs by a push that itself comes and goes over several keys. Lengths along the cloth are kept.
        rest_=np.linalg.norm(np.diff(path.mean(0),axis=0),axis=1)
        rest_=np.maximum(rest_,np.diff(arc))
        def calm(a,top):
            q_=np.fft.rfft(a[:-1],axis=0)
            q_[top+1:]=0
            z_=np.fft.irfft(q_,len(a)-1,axis=0)
            return np.concatenate([z_,z_[:1]])
        def lengths(a):
            d_=np.diff(a,axis=1)
            d_*=(rest_[None,:]/np.linalg.norm(d_,axis=2))[:,:,None]
            return np.concatenate([a[:,:1],a[:,:1]+np.cumsum(d_,axis=1)],axis=1)
        path=calm(path,4)
        for turn_ in range(18):
            path[:,1:-1,1]+=.25*np.diff(path[:,:,1],n=2,axis=1)
            path=lengths(path)
            push=np.stack([lift_off(path[i],tree) for i,tree in enumerate(trees)])
            if turn_==17:break
            wide=np.maximum.reduce([np.roll(push[:-1],q_,axis=0) for q_ in (-1,0,1)])
            wide=calm(np.concatenate([wide,wide[:1]]),5)
            path[:,:,1]-=np.maximum(wide,0)*.9
            path=calm(path,5)
        print(name,'cloth: left inside the 9.5 mm margin, mm',(push.max(1)*1000).round(1))
        path[:,:,1]-=push
        path[-1]=path[0]
        # The long centre quill needs to ride over the upper pleats when a leg rises.
        j=ix['B_Fringe']
        sweep=path[:,1:5]+root[:,None]-p[:,j,None]
        tilt=np.arctan2(sweep[:,:,1]-.002,-sweep[:,:,2]).min(1)
        tilt=np.minimum(tilt+.026,ease(tilt,.72))
        # Seat roots under the belt when the quill tips out.
        p[:,j]+=ss(.34,.79,-tilt)[:,None]*[0,.021,.012]
        old=np.arctan2(-R[:,j,1,2],R[:,j,2,2])
        R[:,j]=rx(np.minimum(0,tilt-old))@R[:,j]
    slope=np.gradient(path,axis=1)
    for j,k in enumerate(ids):
        R[:,k]=basis@rx(np.arctan2(slope[:,j,1],-slope[:,j,2]))
        p[:,k]=root+np.einsum('nij,nj->ni',basis,path[:,j])
    return p

def lie_down(t,R,p):
    """Fur and front cloth of the falling body: weight, body, floor and shield."""
    ids=np.array([ix[f'B_Pelt{k}'] for k in range(1,11)]); fur_=np.char.startswith(PT.astype(str),'HipFur')
    solid=np.isin(PT,['Lining','Skin','HipCord.R','Panel.L','Waist'])&(r.V[:,2]<1.16)&(ARM['L']+ARM['R']<.1); fs=F[solid[F].all(1)]
    leaf,leaf_f,_=Mesh.load(P/'work/shield.npz').tris(); m_=ix['LeafShield']
    v=r.skin(R,p); keep=np.isin(PT,['Lining','Skin']); tree=Tree(v[-1],fs)
    d_=Tree(r.V,fs).near(r.V[fur_],1.)[0]
    want=np.clip(d_,.006,.020)
    th=fallen.fur(R[-1]@BR.transpose(0,2,1),p[-1],ids,r.W[fur_],r.V[fur_],Bp,None,tree,want)
    w=ss(.52,.80,t)
    for j,k in enumerate(ids): R[:,k]=Ro.from_rotvec(w[:,None]*th[j]).as_matrix()@R[:,k]
    use=np.unique(fs); new=np.zeros(len(r.V),int); new[use]=np.arange(len(use))
    body=v[:,use]; extra=np.einsum('nij,vj->nvi',R[:,m_],leaf)+p[:,m_,None]
    loin=np.array([ix[f'B_Loin{j}'] for j in range(1,12)]); off=r.V[PT=='Loin'].reshape(2,11,9,3).mean(0)-Bp[loin,None]
    fallen.cloth(t,R,p,loin,off,body,np.vstack([new[fs],leaf_f+len(use)]),extra,.50)

def emit(name,R,root,t,fall=None):
    finish(R)
    p=gather(R,root,t,name,fall)
    if name=='Standing':
        R[-1],p[-1]=R[0],p[0]
    elif name in ('Attack','Cast','Hit','Fidget','Death'):
        R[0],p[0]=out['Standing|R'][0],out['Standing|p'][0]
        if name!='Death': R[-1],p[-1]=R[0],p[0]
    if name=='Death':
        # Fall diagonally across the line of approach, pivoting between the heels
        # until the shield lands. Keep the solved supports and the cloth together.
        turn=rz(.54*ss(.15,.64,t))
        R=turn[:,None]@R
        p=p@turn.transpose(0,2,1)
    if name=='Death': lie_down(t,R,p)
    v=r.skin(R,p)
    if name=='Standing': assert abs(np.load(P/'work/height.npy')-v[0,:,2].max())<2e-3,(np.load(P/'work/height.npy'),v[0,:,2].max())     # the scale of the finished model stays
    if name in ('Standing','Fidget','Hit','Attack','Cast'):
        for s in 'LR':
            a,b,e=knee_dir(p,s,R)
            print(name,s,'knee delta',np.round([min(a-b),max(a-b)],2),'sole',np.round([v[:,SOLES[s],2].min(),v[:,SOLES[s],2].min(1).max()],3))
    def part(n,prop):
        vv=Mesh.load(P/f'work/{prop}.npz').tris()[0]
        return (R[:,ix[n],2,:]@vv.T).min(1)+p[:,ix[n],2]
    print(name,'floor body blade shield',np.round([v[:,:,2].min(),min(part('ForearmBlade','blade')),min(part('LeafShield','shield'))],4))
    print('shield above the floor mm',name,np.round(part('LeafShield','shield')*1e3).astype(int).tolist())
    if name=='Attack':
        for k in ['B_Pelvis','B_Spine1','B_R_UpperArm','ForearmBlade']:
            M=Ro.from_matrix(R[:,ix[k]])
            w=np.degrees((M[:-1].inv()*M[1:]).magnitude())*30
            print(k,np.round(w).astype(int))
    for k,b in [('s',t),('R',R),('p',p)]:out[name+'|'+k]=b
# Static feet with matching knees. Drive the rest from the pelvis, then chest and shoulder girdle.
for s,sg in [('L',1),('R',-1)]:
    FOOT[s]=[Bp[ix['B_'+s+'_Foot']]+[sg*.002,-.018 if sg>0 else .024,.001],{n:BR[ix['B_'+s+'_'+n]] for n in ('Toe0','Foot')},abs(np.tan(foot_dir(BR[None],s)[0]))]
GUARD=[[-.060,-.340,-.230],[-.290,-.335,-.150],[-.300,-.335,-.140],[-.110,-.360,-.100]]
SHIELDARM=(7,21); HIPS=[[.028,.004,-.060],[.020,-.055,-.085]]; EVEN=.012
HITU=[-.74,-.52,.26]; HITF=[.80,-.20,.40]; HITR=0; HITO=float(os.environ.get('NATF_HITO',8))
U=[-.47,.065,-.94]; H=[1,-.217,-.25]; L=[.168,-.226,-.342]
def stance(t,shift,yaw,chest,lean,gaze=0,nod=0):
    root=np.broadcast_to(Bp[0]-Z*.0035,(len(t),3)).copy()+shift
    R=np.tile(BR,(len(t),1,1,1))
    for i,(rot,b) in enumerate([(yaw,lean*.12),((yaw+chest)*.5,lean*.54),(chest,lean),(chest*.47,lean*.48),(gaze,nod)]):
        R[:,i]=rz(rad(rot))@rx(rad(b))@BR[i]
    for s in 'LR': follow(R,'B_'+s+'_Clavicle')
    return R,root
for name,T in [('Standing',3),('Fidget',3),('Attack',28/30),('Cast',43/30),('Hit',.7),('Death',1.3)]:
    if ONLY and name not in ['Standing']+ONLY: continue
    t=np.linspace(0,T,round(30*T)+1)
    z=t*0
    swing=np.sin(2*np.pi*t/T)
    breath=(1-np.cos(2*np.pi*t/T))*.5
    R,root=stance(t,np.outer(breath,[.006,.002,.0015]),swing*1.1,-swing*1.8,-breath*1.2,swing*1.6,breath*.6)
    u,h,b,roll=U,H,23+breath*2,z
    l=L+np.outer(swing,[.004,-.007,.008])
    sr=0
    lift=None
    fall=None
    if name=='Fidget':
        w=q(t,(0,0),(.32,0),(1.2,1),(1.85,.88),(2.67,0),(3,0))
        R,root=stance(t,np.outer(w,[.076,.007,-.021]),-8*w,-21*w,4*w,-58*w,-6*w)
        u=U+np.outer(w,[-.11,.07,.07])
        b=23+21*w
        l=L+np.outer(w,[-.018,-.04,.055])
        sr=1*w
    if name=='Hit':
        base,m,_=clan.get(DK['clan'][5],dur=T)
        a=q(t,(0,0),(.066,.16),(.18,1),(.27,.72),(.38,.16),(.52,0),(.7,0))
        # Second half, as on the sprite: she ducks behind the blade arm, the blade sweeps across the brow and comes down.
        duck=q(t,(0,0),(.17,0),(.29,.62),(.38,1),(.45,.97),(.60,.22),(.7,0))
        R,root=stance(t,np.outer(a,[-.061,.144,-.088])+np.outer(duck,[.012,.030,-.060]),-10*a+6*duck,-31*a+10*duck,-33*a+17*duck,-34*a+4*duck,-48*a+44*duck)
        for i in [1,2,3,4]: R[:,i]=mix(R[:,i],base[:,i],a*.16)
        for i in [1,2,3,4]: R[:,i]=ry(-a*.23)@R[:,i]
        u=U+np.outer(a,[-.31,.84,.59]); b=23+12*a
        sweep_=q(t,(0,0),(.13,0),(.27,.66),(.37,1),(.46,.96),(.60,.24),(.7,0))
        up_=unit(np.array(HITU)); fo_=unit(np.array(HITF)); h_=unit(np.cross(fo_,up_)); arc=np.degrees(np.arccos(up_@fo_))
        turn_h=Ro.from_rotvec(np.outer(sweep_,Ro.align_vectors(np.array([up_,h_]),np.array([unit(np.array(U)),unit(np.array(H)-unit(np.array(U))*(np.array(H)@unit(np.array(U))))]))[0].as_rotvec()))
        u=turn_h.apply(unit(u)); h=turn_h.apply(np.tile(np.array(H,float),(len(t),1))); b=b+(arc-23)*sweep_-HITO*q(t,(0,0),(.25,0),(.355,1),(.43,1),(.54,0),(.7,0)); roll=HITR*sweep_      # HITO: elbow a little more open while the blade crosses the brow, clear of the hair also with the head turned (Q19)
        l=L+np.outer(a,[-.090,-.113,.300]);sr=-38*a
        retreat=q(t,(0,0),(.24,1),(.38,1),(.65,0),(T,0))
        air=q(t,(0,0),(.12,.063),(.24,0),(.38,0),(.49,.04),(.65,0),(T,0))
        lift={'R':(np.outer(retreat,[-.03,.267,0])+np.outer(air,Z),air*1.6)}
    if name=='Cast':
        a=q(t,(0,0),(.19,-.55),(.39,.91),(.45,1),(.65,.94),(1,.57),(T,0))
        w=q(t,(0,0),(.22,.62),(.53,1),(.9,.72),(T,0))
        R,root=stance(t,np.outer(a,[-.023,-.067,0])-np.outer(w,Z*.034),10*a,27*a,10*a,2*a,3*a)
        u=q(t,(0,U),(.21,[-.84,.12,-.55]),(.41,[.064,-.84,-.51]),(.6,[.096,-.91,-.44]),(.98,[-.377,-.56,-.72]),(T,U))
        b=q(t,(0,23),(.22,79),(.43,38),(.65,32),(1.09,36),(T,23))
        h=H+np.outer(w,[0,-.24,.32])
        l=L+np.outer(a,[.058,.011,.036]);sr=7*a
        roll=-45*w
    if name=='Attack':
        f=t*30
        # From the end of the follow-through everything runs home a little earlier and eases into the last pose.
        x_=np.clip((f-20)/8,0,1); f=np.where(f>20,20+8*(x_**2*(3-2*x_)+x_*(1-x_)**2-.06*x_**2*(1-x_)*-1),f)
        def k(*pairs):return q(f,*pairs)
        shift=k((0,[0,0,0]),(6,[.045,.025,-.055]),(10,[.045,-.012,-.034]),(14,[-.018,-.164,-.077]),(18,[-.07,-.24,-.145]),(20.5,[-.066,-.226,-.139]),(24.5,[-.026,-.112,-.075]),(28,[0,0,0]))
        yaw=k((0,0),(7,-23),(8,-19),(13,26),(18,32),(21,26),(28,0))
        chest=k((0,0),(8,-44),(10,-38),(15,33),(19,49),(21,44),(28,0))
        lean=k((0,0),(7,-5),(11,-3),(17,26),(19,30),(22,18),(28,0))
        sink=k((0,0),(14,0),(16,.21),(19,1),(20.5,.95),(24,.42),(27.3,0),(28,0))
        lean-=sink*24
        R,root=stance(t,shift,yaw,chest,lean,chest*.12,lean*.29)
        u=k((0,U),(4,[-.911,-.165,-.41]),(6,[-1,-.28,.04]),(9,[-.855,-.438,.55]),(11,[-.719,-.482,.55]),(13,[-.51,-.85,.221]),(14,[-.121,-.989,-.055]),(15,[.063,-.965,-.237]),(17,[.30,-.72,-.58]),(19,[.36,-.60,-.72]),(22,[-.02,-.78,-.62]),(25,[-.50,-.48,-.72]),(28,U))
        h=k((0,H),(3,[.57,-.67,-.5]),(5,[.1,-1,-.17]),(7,[.08,-1,.215]),(9,[.56,-.88,.47]),(11,[.89,-.58,.65]),(13,[.99,-.45,.38]),(15,[1,.06,.32]),(18,[.92,.14,.37]),(22,[1,.17,.12]),(28,H))
        b=k((0,23),(5,30),(9,59),(11,58),(13,40),(14,40),(15,19),(16,17),(17,24),(19,42),(21.5,46),(25,40),(28,23))
        roll=k((0,0),(5,13),(10,16),(14,-9),(15,-8.9),(17,-12),(22,8),(28,0))
        # The leaf is longer than her hand stands high in the lunge: it may pass the vertical only with the arm out to the side.
        # She lifts the blade behind the shield: its face stands before the body until just ahead of the cut, then the guard opens.
        l=k((0,L),(3,GUARD[0]),(5.5,GUARD[1]),(10,GUARD[2]),(12.2,GUARD[3]),(14,[.185,-.285,-.060]),(16,[.215,-.235,-.010]),(19,[.305,-.165,-.002]),(21,[.303,-.163,-.030]),(23.2,[.285,-.180,-.120]),(25.2,[.225,-.215,-.250]),(28,L))
        sr=k((0,0),(5.5,-6),(11,-6),(15,-12),(19,8),(22,5),(28,0))
        step=k((0,0),(6,0),(10,.25),(14,1),(23,1),(25.6,.48),(28,0))
        air=k((0,0),(6,0),(10,.185),(14,0),(23,0),(25.6,.075),(28,0))
        lift={'R':(np.outer(step,[.021,-.58,0])+np.outer(air,Z),air*1.27)}
        b+=sink*6
    sword(R,u,h,b,roll,name=="Attack")
    if name=='Attack':
        # Solve the body under the retained strike. Extend through the rear toes.
        for j in kin('B_R_UpperArm'): R[:,j]=rx(-.217*sink)@R[:,j]
        finish(R)
        goal=np.loadtxt(P/'scripts/strike.txt')*np.load(P/'work/height.npy')*(107.88625268173915/177.1)
        goal=np.stack([PchipInterpolator(np.arange(len(goal)),goal[:,c_])(f) for c_ in range(3)],1)
        near=goal-edge(R,root)
        # The hips travel one smooth way into the lunge and home; the arm alone keeps the blade on its path, before the hit and behind it.
        way=near.copy()
        way[17:]=near[16]*k((0,1),(16,1),(18.5,1.13),(20.5,1.04),(24.5,.42),(28,0))[17:,None]
        # From key 15 on the accepted way of the hips; before it a curve through three places, one shift of weight and one lunge.
        full_=root+way; full_[0]=full_[-1]; kn_=[0,5,10,*range(15,len(t))]; at_=np.vstack([full_[0],full_[0]+np.array(HIPS),full_[15:]])
        root=CubicSpline(kn_,at_,axis=0,bc_type='clamped')(np.arange(len(t)))
        par=np.zeros((len(t),3))
        def swing_arm(par):
            Q=R.copy()
            e1=unit(np.cross(u,Z)); e2=np.cross(u,e1)
            sword(Q,unit(u)+e1*par[:,:1]+e2*par[:,1:2],h,b+par[:,2]*57.3,roll,True)
            for j in kin('B_R_UpperArm'): Q[:,j]=rx(-.217*sink)@Q[:,j]
            finish(Q)
            return Q,edge(Q,root)
        # All keys behind the hit at once: near the wanted path, with the arm itself turning evenly from key to key.
        ids_=np.arange(1,len(t)-1)
        n_=len(ids_)
        full=np.zeros((n_+4,n_))
        full[2:2+n_]=np.eye(n_)                       # still at both ends
        bend_=np.diff(full,n=2,axis=0)
        even=np.kron(bend_.T@bend_,np.eye(3))
        stay=np.ones(n_)*.002
        tight=1+3*np.exp(-.5*((np.arange(len(t))-16)/2.2)**2)          # nearest to the path at the hit
        for outer in range(3):
            for turn_ in range(25):
                Q,p0=swing_arm(par)
                J=np.stack([(swing_arm(par+d*1e-3)[1]-p0)/1e-3 for d in np.eye(3)],2)
                A_=np.zeros((3*n_,3*n_)); g_=np.zeros(3*n_)
                for q_,i_ in enumerate(ids_):
                    a_=slice(3*q_,3*q_+3); w_=tight[i_]**2
                    A_[a_,a_]=w_*J[i_].T@J[i_]+.002*np.eye(3)
                    g_[a_]=w_*J[i_].T@(goal[i_]-p0[i_])-.002*par[i_]
                A_+=EVEN*even
                g_-=EVEN*even@par[ids_].ravel()
                par[ids_]+=np.clip(np.linalg.solve(A_,g_).reshape(n_,3),-.15,.15)
                par[:,2]=np.maximum(par[:,2],rad(9-b))      # the elbow never bends backwards
            if outer==2: break
            # What the arm cannot reach before the hit is a slow drift: the hips take it.
            miss=goal-swing_arm(par)[1]; m_=np.concatenate([-miss[:0:-1],miss,-miss[-2::-1]]); root+=[.6,.6,.0]*gaussian_filter1d(m_,1.9,axis=0)[len(t)-1:2*len(t)-1]*(1-ss(10,15,np.arange(len(t))))[:,None]
        R=swing_arm(par)[0]
        print('arm after the hit: miss mm',np.round(np.linalg.norm(goal-edge(R,root),axis=1)*1e3).astype(int))
        print('  turned by',np.round(par,2).tolist())
        print('  hips mm',np.round(root*1e3).astype(int).tolist())
        heel=sink*1.02
        ball=Bp[ix['B_L_Toe0']]-Bp[ix['B_L_Foot']]
        reach=k((0,0),(13,0),(17,.83),(19,1),(20.3,.93),(22,.40),(23.6,0),(28,0))
        lift['L']=(ball-rx(heel)@ball+np.outer(reach,.254*Y),-heel)
    plant(R,root,lift)
    if name=='Attack':
        R[:,ix['B_L_Toe0']]=BR[ix['B_L_Toe0']]
        lift['L'][0][:,2]+=.0008-low(R,root,SOLES['L'])+.038*np.sin(np.pi*reach)
        plant(R,root,lift)
        R[:,ix['B_L_Toe0']]=BR[ix['B_L_Toe0']]
    if name=='Fidget':
        close=q(t,(0,0),(.44,-.16),(1.21,.86),(1.57,1),(2.36,-.11),(T,0))
        fingers(R,'R',np.array([[1,3],[1,1],[3,4],[4,6],[5,7]])+close[:,None,None]*np.array([[11,14],[18,31],[23,37],[28,38],[31,37]]),{2:-4,5:4})
    if name=='Hit':
        shield_clear(R,root,l,sr,np.array([.87,.52,-.96])+np.outer(a,[.28,-.85,.61]),name=name)
    elif name=='Standing': shield(R,root,l,sr)
    elif name!='Death': shield_clear(R,root,l,sr,name=name)
    if name=='Attack':
        # Shield arm out of the stand and back into it: one eased turn of every joint, no hurry in the last keys.
        finish(R); rest_=out['Standing|R'][0]; A0,A1=SHIELDARM
        for i in kin('B_L_UpperArm'):
            q_=r.par[i]; lo=R[:,q_].transpose(0,2,1)@R[:,i]; lo[0]=lo[-1]=rest_[q_].T@rest_[i]; new_=lo.copy()
            for a_,b_,w_ in ((0,A0,(lambda x_: x_**3*(10-15*x_+6*x_*x_))(np.arange(A0+1)/A0)),(A1,len(t)-1,ss(A1,len(t)-1,np.arange(A1,len(t))))):
                e_=(Ro.from_matrix(lo[a_]).inv()*Ro.from_matrix(lo[b_])).as_rotvec(); new_[a_:b_+1]=(Ro.from_matrix(lo[a_])*Ro.from_rotvec(np.outer(w_,e_))).as_matrix()
            NEW_=globals().setdefault('NEWARM',{}); NEW_[i]=new_
        for i in kin('B_L_UpperArm'): R[:,i]=R[:,r.par[i]]@NEWARM[i]
        k_=np.arange(len(t)); a_=PchipInterpolator([0,2,4,9,11,13,28],[0,-2.5,-4,-4,-1.5,0,0])(k_); b_=PchipInterpolator([0,21,23,24,25,27,28],[0,0,-4,-6,-6,-1,0])(k_)      # off the knees and the belt cloth
        T_=Ro.from_euler('xy',np.c_[a_,b_],degrees=True).as_matrix()
        for i in kin('B_L_UpperArm'): R[:,i]=T_@R[:,i]
    if name=='Death':
        D,m,_=clan.get(DK['clan'][6],dur=T)
        a=q(t,(0,0),(.15,.16),(.38,.93),(.63,1),(T,1))
        fall=q(t,(0,0),(.16,.05),(.39,.54),(.62,1.35),(.71,1.62),(.82,1.52),(1.04,1.602),(T,1.602))
        root+=q(t,(0,[0,0,0]),(.19,[0,.064,-.09]),(.38,[.01,.176,-.275]),(.62,[.0,.38,-.645]),(.72,[0,.52,-.72]),(.97,[0,.74,-.72]),(1.21,[0,.79,-.72]),(T,[0,.79,-.72]))
        for i in range(5):R[:,i]=mix(rx(-fall)@rz(ss(.31,.82,t)*[.75,.39,.06,0,-.17][i])@BR[i],D[:,i],.25*a*(1-ss(.42,.695,t)))
        for s in 'LR':follow(R,'B_'+s+'_Clavicle')
        turn=ss(.31,.84,t)
        for s,sg in [('L',1),('R',-1)]:
            alpha=q(t,(0,0),(.38,0),(.79,1.18),(1,1.48),(T,1.47))
            for n in ('Foot','Toe0'):
                i=ix[f'B_{s}_{n}']
                R[:,i]=rx(-alpha)@rz(.81*turn+sg*alpha*.09)@BR[i]
            target=np.tile(FOOT[s][0],(len(t),1))+np.outer(turn,[-sg*.108,.015+.018*sg,0])
            target[:,2]-=low(R,root,SOLES[s])-locs(R,root,'B_'+s+'_Foot')[:,2]+target[:,2]-.001
            pole=unit(np.c_[sg*.13+turn*2.17,-np.cos(fall),np.sin(fall)*(1-.46*turn)])
            target=apart(R,root,s,target); limb(R,root,'B_'+s+'_Thigh','B_'+s+'_Calf','B_'+s+'_Foot',target,pole,.999)
        u=q(t,(0,U),(.24,[-.81,.17,-.52]),(.45,[-.91,.19,.35]),(.72,[-.85,-.475,-.21]),(1,[-.83,-.55,-.07]),(T,[-.83,-.55,-.07]))
        h=q(t,(0,H),(.4,[.1,-.77,-.44]),(.69,[0,-.1,-1]),(T,[0,0,-1]))
        sword(R,u,h,23-15*a)
        shield_clear(R,root,q(t,(0,L),(.19,[.060,-.345,-.120]),(.41,[.16,-.23,.314]),(.59,[.39,-.07,.19]),(T,[.405,-.04,.01])),-a*22,name=name,only=t<.24)
        dead=ss(.36,.688,t)
        for s,sg in [('L',1),('R',-1)]:
            u=unit(np.array([.994,-.109,.09] if sg==1 else [-.92,-.38,-.132]))
            targetF=unit(np.array([.998,-.083,0] if sg==1 else [-.815,-.58,0]))
            h=unit(np.cross(targetF,u))
            if s=="L": h=-h
            for n,dirn in [('UpperArm',u),('Forearm',targetF)]:
                i=ix[f'B_{s}_{n}']
                R[:,i]=mix(R[:,i],np.stack([-dirn,h,np.cross(-dirn,h)],1),dead)
            i=ix[f'B_{s}_Hand']
            e=-R[:,ix[f'B_{s}_Forearm'],:,0]
            o=-R[:,i,:,2]*(1-dead[:,None])-np.outer(dead,Z)
            if s=="L":
                # Guide the long point outside the bent knees on its way down.
                sweep=q(t,(0,0),(.43,0),(.58,1),(.72,0),(T,0))
                o=Ro.from_rotvec(e*(.115*sweep[:,None])).apply(o)
            if s=="R":
                o=gaussian_filter1d(o,1.5,axis=0,mode="nearest")
                o=unit(o-e*np.sum(o*e,axis=1)[:,None])
                o=gaussian_filter1d(o,1.4,axis=0,mode="nearest")
            wrist(R,s,o)
        for j in kin("B_L_UpperArm"):R[:,j]=rz(.23*sweep)@R[:,j]
        finish(R)
        gather(R,root,t,name,fall)
        floor=low(R,root,~np.isin(BASE,('Cuff','Loin','Strap')) & ((ARM["L"]+ARM["R"])<.5))
        support=low(R,root,np.isin(BASE,['HipFur','Hair','Lining','Plate','Cap']))
        w=ss(.595,.685,t)
        root[:,2]-=floor*(1-w)+support*w-.0015
        # The back and hip fur now support the torso. Put the heels and two attached weapons down independently.
        for s,sg,prop,socket in [('L',1,'shield','LeafShield'),('R',-1,'blade','ForearmBlade')]:
            propV=Mesh.load(P/f'work/{prop}.npz').tris()[0]
            for it in range(6):
                p=r.fk(R,root)
                i=ix[socket]
                bottom=p[:,i,2]+(R[:,i,2,:]@propV.T).min(1)
                j=ix['B_'+s+'_UpperArm']
                angle=(bottom-.0014)/(p[:,ix['B_'+s+'_Forearm'],0]-p[:,j,0]+1e-8)
                put=np.clip(angle,-.16,.16)*ss(.59,.7,t)
                # On the way down the arm already holds the shield's point off the ground.
                if s=='L': put=put*ss(.62,.70,t)+gaussian_filter1d(np.where((t>.42)&(t<.70),np.minimum(angle-.004,0),0),.5)*(1-ss(.62,.70,t))
                R[:,j]=ry(put)@R[:,j]
                f=ix['B_'+s+'_Foot']
                target=p[:,f].copy()
                target[:,2]-=low(R,root,(_j(f'B_{s}_Foot',f'B_{s}_Toe0')>.5)|(PT=='Legging.'+s))-.0014
                pole=unit(np.c_[sg*.13+turn*2.17,-np.cos(fall),np.sin(fall)*(1-.46*turn)])
                limb(R,root,'B_'+s+'_Thigh','B_'+s+'_Calf','B_'+s+'_Foot',target,pole,.999)
        # Allow the head to settle after the bounce, without moving the supported torso.
        for _ in range(3):
            drop=ss(.84,1.08,t)*np.clip((low(R,root,BASE=='Hair')-.0014)/.19,-.02,.08)
            for i in [3,4]: R[:,i]=rx(-drop)@R[:,i]
    # The lowered blade arm of the sprite's stand is the pose every clip starts and ends with; actions leave it and come back to it.
    go,back={'Attack':(.20,.24),'Cast':(.20,.40),'Hit':(.15,.30),'Death':(.20,0)}.get(name,(0,0))
    relax=np.ones(len(t)) if not go else 1-ss(0,go,t)+(ss(T-back,T,t) if back else 0)
    # The fingers do not turn in with the forearm, they keep hanging.
    hang={ix['B_R_Finger%d%d'%(k,j)] for k in range(2,6) for j in (1,2,3)}
    for j in kin('B_R_UpperArm'): R[:,j]=ry(-rad(-5 if j==ix['B_R_UpperArm'] else -8 if j in hang else 31)*relax)@R[:,j]
    emit(name,R,root,t,fall)
    if name=='Death':
        dead=np.linspace(0,1,31)
        out['Dead|s']=dead
        for k in ['p','R']:out['Dead|'+k]=np.repeat(out['Death|'+k][-1:],len(dead),axis=0)
class Legs:
    """walk and runs of mm6_bar1 (same length of leg): hips, legs and the turns of the trunk"""
    def __init__(s):
        import stage
        s.C=stage.C; s.s=stage.Stage(P.parents[2]/'assets_source/worlds/mm6/models/mm6_bar1.glb',{})
    def get(s,clip):
        g=s.s.load(clip); C=s.C; nm=g.names.index; n=len(g.t); bind=lambda b:C@np.linalg.inv(g.ib[nm(b)])[:3,3]; at=lambda b:np.array([g.point(b,i) for i in range(n)]); turn=lambda b:np.einsum('ab,nbc,dc->nad',C,g.M[:,nm(b),:3,:3],C)
        k=r.leg/np.mean([np.linalg.norm(bind(f'B_{q}_Thigh')-bind(f'B_{q}_Calf'))+np.linalg.norm(bind(f'B_{q}_Calf')-bind(f'B_{q}_Foot')) for q in 'LR'])
        return np.asarray(g.t,float),{b:turn(b) for b in ('B_Pelvis','B_Spine','B_Spine1','B_Neck','B_Head',*[f'B_{q}_{e}' for q in 'LR' for e in ('Foot','Toe0')])},(at('B_Pelvis')-bind('B_Pelvis'))*k,{q:(at(f'B_{q}_Foot')-bind(f'B_{q}_Foot'))*k for q in 'LR'},{q:at(f'B_{q}_Calf')-.5*(at(f'B_{q}_Thigh')+at(f'B_{q}_Foot')) for q in 'LR'}
legs=Legs()
for name,src,amp in [('Walk2','Walking',.27),('Jog','Jog',.47),('Sprint','Sprint',.60)]:
    if ONLY and name not in ONLY: continue
    t,D_,hips,ankle,knee=legs.get(src); T=t[-1]
    R,_,_=old.get(name,dur=T)
    for i,b_ in enumerate(('B_Pelvis','B_Spine','B_Spine1','B_Neck','B_Head')):
        mu=Ro.from_matrix(R[:,i]).mean().as_matrix(); m_=Ro.from_matrix(D_[b_]).mean(); dev=(Ro.from_matrix(D_[b_])*m_.inv()).as_rotvec()*((.75 if i<1 else .6) if i<3 else .35)
        R[:,i]=Ro.from_rotvec(dev).as_matrix()@mu
    root=Bp[0]+hips*[.7,1,1]; root[:,1]-=root[:-1,1].mean()-Bp[0,1]; back=hips[:-1,1].mean()
    for s in 'LR': follow(R,'B_'+s+'_Clavicle')
    for s,sg in (('L',1),('R',-1)):
        A=Bp[ix[f'B_{s}_Foot']]+ankle[s]; A[:,1]-=back; limb(R,root,f'B_{s}_Thigh',f'B_{s}_Calf',f'B_{s}_Foot',A,knee[s],.999)
        for e in ('Foot','Toe0'): R[:,ix[f'B_{s}_{e}']]=D_[f'B_{s}_{e}']@BR[ix[f'B_{s}_{e}']]
    R,root=feet(R,root,t,name,drop=.002,wide=.095)
    p=r.fk(R,root)
    d=p[:,ix['B_R_Foot'],1]-p[:,ix['B_L_Foot'],1]
    phase=np.linspace(0,2*np.pi,len(t))
    sw=np.cos(phase+np.angle((d[:-1]*np.exp(-1j*phase[:-1])).sum())-.32)
    a=sw*amp
    sword(R,[-.508,.09,-.86]-np.outer(a,Y),H,20+amp*54+a*18)
    # Walking she carries the green face before her left side; running the hand drops and the point trails beside the leg.
    guard=np.array([.000,-.335,-.170]) if name=='Walk2' else np.array([.075,-.300,-.265]) if name=='Jog' else np.array([.100,-.340,-.310])
    root[:,2]+=np.maximum(0,.0006-low(R,root,SOLE))
    shield_clear(R,root,guard+np.outer(a,[.012,.050,.030]),a*3-(15 if name=='Walk2' else 14 if name=='Sprint' else 1),loop=True,ends=False,name=name)
    R[-1],root[-1]=R[0],root[0]
    emit(name,R,root,t)
    if name!='Sprint':
        alias='Walking' if name=='Walk2' else 'Running'
        for k in ['R','p']:out[alias+'|'+k]=out[name+'|'+k]
        out[alias+'|s']=t*.8/T
if ONLY and OUT.exists(): out={**dict(np.load(OUT)),**out}
np.savez(OUT,**out)
