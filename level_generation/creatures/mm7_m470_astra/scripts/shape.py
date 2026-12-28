"""One fitted, sculpted MPFB skin with the suit inset into its surface. Dimensions in mm."""
from rig import *
from math import sin,cos,pi,sqrt
from collections import Counter
import suit

fine='--fine' in sys.argv
vertices=[]
faces=[]
weights=[]
labels=[]
materials=[]
clay={'Bone':(.77,.74,.66),'Ivory':(.99,.88,.64),'Hollow':(.039,.017,.017),
      'Eye':(1,.79,.008),'Crest':(.46,.305,.15),'Leather':(.169,.071,.043),'Strap':(.24,.103,.057),
      'Cord':(.079,.032,.018),'Seam':(.59,.325,.098),'Metal':(.44,.45,.44),'Nail':(.027,.019,.02),
      'Ear':(.42,.305,.24)}

def loft(part,mat,rings,bones,loop=False,buried=''):
    """Closed shells with a common winding, including a torus for each eyelet. buried: ends (a, b) that lie inside another part; the game mesh leaves their caps out."""
    grid=A(rings)
    m,n=grid.shape[:2]
    off=len(vertices)
    f=[]
    def quad(a,b,c,d):
        v=grid.reshape(-1,3)
        if np.linalg.norm(v[a]-v[c])>np.linalg.norm(v[b]-v[d]):
            a,b,c,d=b,c,d,a
        f.extend([(a,b,c),(a,c,d)])
    for i in range(m if loop else m-1):
        a,b=i*n,(i+1)%m*n
        for h in range(n):
            l=(h+1)%n
            quad(a+h,a+l,b+l,b+h)
    body_end=len(f); caps=[]
    if not loop:
        for i in [0,(m-1)*n]:
            caps.append(len(f))
            lo,hi=i,i+n-1
            while hi-lo>1:
                t=(lo,lo+1,hi) if (hi-lo)%2 else (lo,hi-1,hi)
                f.append(t if i else t[::-1])
                if (hi-lo)%2: lo+=1
                else: hi-=1
    f=A(f)
    a,b,c=grid.reshape(-1,3)[f].transpose(1,0,2)
    if np.sum(a*np.cross(b,c))<0: f=f[:,::-1]
    if buried and not fine: f=np.vstack([f[:body_end],*[f[i:i+n-2] for i,e in zip(caps,'ab') if e not in buried]])
    faces.extend(f+off)
    materials.extend([mat]*len(f))
    vertices.extend(grid.reshape(-1,3))
    labels.extend([part]*m*n)
    for i,r in enumerate(grid):
        for v in r:
            w=bones(v) if callable(bones) else bones[i] if isinstance(bones,list) else bones
            weights.append({w:1.} if isinstance(w,str) else w)

def circ(n):
    return np.arange(n)*2*pi/n

def tube(part,mat,points,radii,bone,n=7,u=X,buried=''):
    pts=A(points,float)
    axes=unit(np.gradient(pts,axis=0))
    rings=[]
    for p,r,d in zip(pts,radii,axes):
        v=unit(np.cross(d,u))
        u=np.cross(v,d)
        a,b=(r,r) if np.isscalar(r) else r
        rings.append([p+u*(a*cos(t))+v*(b*sin(t)) for t in circ(n)])
    loft(part,mat,rings,bone,buried=buried)


def torus(part,p,axis,r,w,bone):
    d=unit(axis)
    u=unit(np.cross(d,Y))
    v=np.cross(d,u)
    rings=[]
    for t in circ(36 if fine else 12):
        out=u*cos(t)+v*sin(t)
        rings.append([p+out*(r+w*cos(a))+d*w*sin(a) for a in circ(12 if fine else 3)])
    loft(part,'Metal',rings,bone,True)


mesh=np.load(W/('high.npz' if fine else 'low.npz'))
v=mesh['v'].astype(float)
f=mesh['f']
sw=mesh['skin']
def thickness(v,sw):
    """Thickness measured against the sprite (limbs.py): trunk, lower legs, ankles and elbows were 8 to 30 % too thin. Horizontal growth about the middle of each part, the same for both meshes."""
    ref=np.load(W/'high.npz'); rv=ref['v'].astype(float); rs=ref['skin']; J=lambda s,*k: s[:,[names.index(n) for n in k]].sum(1); out=v.copy()
    H=np.arange(20,1301,20.)
    def middle(own):        # middle of the part per height, from the dense sculpt, so that both meshes grow about the same line
        c=[]
        for h in H:
            q=rv[own&(abs(rv[:,1]-h)<12)]; c.append((q.min(0)+q.max(0))/2 if len(q)>8 else [np.nan]*3)
        c=A(c); ok=~np.isnan(c[:,0]); return lambda y: np.stack([np.interp(y,H[ok],gaussian(c[ok,k])) for k in (0,2)],1)
    from scipy.ndimage import gaussian_filter1d; gaussian=lambda q: gaussian_filter1d(q,1.5,mode='nearest')
    y=v[:,1]; trunk_=('B_Pelvis','B_Spine','B_Spine1','B_Spine2'); w=1-np.clip(sum(J(sw,*['B_'+q+'_'+n for n in ('UpperArm','Forearm','Hand')]) for q in 'RL')*1.5-.25,0,1)      # everything but the arms: the split between spine, clavicle and thigh is noisy and made the hem jagged
    kx=np.interp(y,[790,860,930,980,1030,1190,1240,1290],[0,.03,.10,.14,.10,.12,.07,0]); kz=np.interp(y,[790,860,940,1030,1080,1130,1190,1240,1300],[.04,.07,.11,.13,.11,.17,.20,.12,0])
    c=middle(np.clip(J(rs,*trunk_),0,1)>.6)(y); out[:,0]+=w*kx*v[:,0]; out[:,2]+=w*kz*(v[:,2]-c[:,1])
    for s,k in SIDES:
        leg_=('B_'+s+'_Thigh','B_'+s+'_Calf','B_'+s+'_Foot'); w=np.clip(J(sw,*leg_),0,1)*(v[:,0]*k>0); c=middle((np.clip(J(rs,*leg_),0,1)>.6)&(rv[:,0]*k>0))(y)
        g=np.interp(y,[62,100,150,210,260,320,420,520,620,700,790],[0,.10,.24,.24,.16,.09,.08,.11,.09,.05,0])
        out[:,0]+=w*g*(v[:,0]-c[:,0]); out[:,2]+=w*(g+np.interp(y,[600,790],[0,.04]))*(v[:,2]-c[:,1])
        a,e,h=(joints['B_'+s+'_'+n] for n in ('UpperArm','Forearm','Hand')); w=np.clip(J(sw,'B_'+s+'_UpperArm','B_'+s+'_Forearm'),0,1)
        for p,q,t0,g0 in ((a,e,[.25,.5,.85,1.],[0,.05,.10,.10]),(e,h,[0,.08,.2],[.10,.08,0])):
            d=unit(q-p); t=(v-p)@d/np.linalg.norm(q-p); inside=(t<=1) if p is a else (t>0); axis=p+np.clip(t,0,1)[:,None]*(q-p); out+=(w*inside*np.interp(t,t0,g0))[:,None]*(v-axis)
    return out
v=thickness(v,sw)
def ss(a,b,t):
    t=np.clip((np.asarray(t,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def head_warp(p):
    """Jaw, mouth and neck after the sprite (final review): cheeks and mouth wider, the jaw a bar that rises from a long chin to the ear, a broad neck. Skin and teeth take the same field."""
    p=p.copy(); start=p.copy(); x,y,z=p.T; a=abs(x); c=np.interp(a,[0,20,35,50,65,80],[0,3,10,24,45,60]); old=1446+c; head=ss(1392,1414,y)        # nothing of this may reach the body: toes and fingers also lie in front of z = 100
    new=np.interp(z,[40,70,100,122,136,150,178],[1524,1503,1473,1451,1436,1431,1431])+.38*c; d=np.clip(new-old,-30,34)*ss(40,84,z)
    lip=1483+8.5*(np.minimum(a/55,1.1)*1.3)**2; lip=1530+(lip-1530)*ss(74,100,z)        # the lower lip and the teeth stay where they are
    dy=d*np.where(y>old,1-ss(old,np.maximum(lip,old+6),y),ss(1396,old,y))*(a<100)
    face=ss(70,95,z)
    kf=np.interp(y,[1425,1445,1462,1482,1510,1535,1562,1600,1640,1690],[0,.03,.10,.19,.20,.17,.10,.05,.05,.08]); kn=np.interp(y,[1405,1430,1470,1500,1530,1562,1600,1640,1690],[0,.22,.30,.26,.17,.10,.05,.05,.08])
    k=kn+(kf-kn)*face; k=k*ss(120,95,a)
    yy=y+dy; back=np.interp(yy,[1420,1434,1445,1460,1478,1492,1504],[11,11,13,14,8,3,0])*ss(100,152,z)*(a<100); brow=10*ss(1586,1606,y)*ss(1700,1640,y)*ss(100,150,z)        # the front edge of the jaw stands upright under the teeth
    p[:,0]=x*(1+k)*(1-.35*ss(1476,1436,y)*ss(100,150,z)*head); p[:,1]=yy; p[:,2]=z-back*head-brow
    a,b=A([54.,1484]),A([25.,1437]); q=np.stack([abs(p[:,0]),p[:,1]],1)-a; l=np.linalg.norm(b-a); e=(b-a)/l; t=q@e; d=q@A([-e[1],e[0]]); along=ss(-6,8,t)*ss(l+10,l-6,t)*ss(88,104,p[:,2])        # the bony edge from the corner of the mouth to the tip of the chin, hollow behind it
    out=along*(3.6*np.exp(-(d/5.5)**2)-2.6*np.exp(-((d-11)/6.)**2)-1.6*np.exp(-((d+12)/7.)**2)); p[:,0]+=np.sign(p[:,0])*.6*out; p[:,2]+=.8*out; low=start[:,1]<1380; assert not low.any() or abs(p-start)[low].max()<1.,'the head warp moves the body'; return p
def ears(p):
    """a quarter larger, upwards, broad in the middle"""
    x,y,z=p.T; a=abs(x); u=np.clip((a-76)/86,0,1); lo=np.interp(a,[70,78,102,126,150,162],[1536,1543,1557,1582,1624,1642]); hi=np.interp(a,[70,78,102,126,150,162],[1606,1608,1618,1635,1654,1660])
    w=np.clip((y-lo)/(hi-lo),0,1); own=ss(64,84,a)*ss(84,52,z)*ss(-34,-20,z)*ss(1494,1546,y); up=30+16*u; low=np.interp(u,[0,.35,.7,1],[0,14,31,46]); dy=(low+(up-low)*w)*own
    q=p.copy(); q[:,1]+=dy; q[:,2]-=6*own*w*u; return q
ROUNDS=int(os.environ.get('ROUNDS',3)); ELBOW=float(os.environ.get('ELBOW',54)); EW=[float(k) for k in os.environ.get('EW','-.16,-.01').split(',')]
def reshape(v,sw):
    """Outline of the sprite (overlay.py): high round shoulders, broad neck, full upper arms, lower crotch, inner thighs, thin finger bones."""
    J=lambda *k: sw[:,[names.index(n) for n in k]].sum(1); v=ears(v); hands_=sum(J(*[n for n in names if n.startswith(f'B_{s}_Finger')]) for s in 'RL')
    x,y,z=v.T; a=abs(x); up=y>960
    for s,k in SIDES:
        sh,e,w=(joints['B_'+s+'_'+n] for n in ('UpperArm','Forearm','Hand')); d=unit(e-sh); own=np.clip(J('B_'+s+'_UpperArm','B_'+s+'_Forearm')*1.6-.3,0,1)*(x*k>120); q=v-sh; t=q@d/np.linalg.norm(e-sh); in_=((v-e)@unit(w-e))/np.linalg.norm(w-e)
        hi=unit(Y-d*(Y@d)); out=np.cross(d,hi); h=q@hi; l=q@out
        fade=own*ss(.03,.35,t)*np.where(in_>0,ss(.13,.03,in_),1); v=v+(fade*np.interp(t,[0,.3,.6,.95],[0,.04,.10,.17]))[:,None]*l[:,None]*out+(fade*np.where(h>0,.05,np.interp(t,[0,.3,.6,1],[0,.06,.14,.17]))*h)[:,None]*hi
        v=v+(own*np.interp(t,[.1,.35,.6,.8,1.05],[0,3,9,9,0])*ss(-8,30,h))[:,None]*hi
        ax_=e+np.clip(in_,0,1.2)[:,None]*(w-e); rr=np.linalg.norm(v-ax_,axis=1); keep=np.interp(in_,[.55,.75,.97,1.03],[40,24.5,23.5,60]); m=(in_>.55)&(in_<1.03)&(x*k>200); v=np.where(m[:,None],ax_+(v-ax_)*np.minimum(1,keep/np.maximum(rr,1))[:,None],v)        # the wrist fits its cuff
        ax_=e+in_[:,None]*(w-e); q=v-ax_; rr=np.linalg.norm(q,axis=1); own2=np.clip(J('B_'+s+'_Forearm','B_'+s+'_Hand')*1.7-.2,0,1)*(rr<75)*(x*k>200); m=own2*ss(-.03,.09,in_)*ss(.36,.24,in_); v=v+(m*(np.interp(in_,[0,.10,.16,.36],[47,46,42.5,37])/np.maximum(rr,1)-1))[:,None]*q        # second review: the arm fills the top of its sleeve (sprite 87 % of the opening; 62 % looked like a lampshade)
        ax_=e+in_[:,None]*(w-e); q=v-ax_; rr=np.linalg.norm(q,axis=1); m=np.clip(J('B_'+s+'_Forearm','B_'+s+'_Hand')*3-.3,0,1)*ss(-.30,-.10,in_)*ss(.14,.08,in_)*(x*k>200); v=v+(m*np.maximum(0,ELBOW-rr)/np.maximum(rr,1))[:,None]*q        # and the elbow above it is as thick all round
        for i in range(5):        # bones thin between the knuckles
            f_='B_'+s+'_Finger'+str(i); pts=[joints[f_],joints[f_+'1'],joints[f_+'2']]; w_=J(f_,f_+'1',f_+'2')
            for p0,p1 in zip(pts,pts[1:]):
                L=np.linalg.norm(p1-p0); dd=(p1-p0)/L; t_=(v-p0)@dd/L; m=(w_>.55)*ss(.10,.38,t_)*ss(.95,.68,t_); ax_=p0+np.clip(t_,0,1)[:,None]*(p1-p0); near=np.linalg.norm(v-ax_,axis=1)<26; v=v-(m*near*(.26 if i else .16))[:,None]*(v-ax_)
                if i: m=(w_>.55)*ss(.05,.40,t_ if p0 is pts[0] else np.ones(len(v)))*((t_>-.2)&(t_<=1) if p0 is pts[0] else t_>0); v=v-(m*near*.15)[:,None]*(v-ax_)        # second review: a seventh thinner as a whole
    x,y,z=v.T; a=abs(x); mid=np.interp(a,[0,120,174,339],[1336,1338,1356,1166]); lift=np.interp(a,[0,40,75,130,180,235,300,345],[20,32,42,42,37,30,13,0]); arm=ss(150,200,a)
    dy=lift*ss(-46,46,y-mid)*(1-(1-arm)*ss(1436,1562,y))*(1-(1-arm)*ss(62,96,z)*ss(1404,1440,y)); v[:,1]+=np.where(up,dy,0)
    v[:,2]-=np.where(up,7*ss(1340,1420,y)*ss(1500,1440,y)*ss(-20,-60,z),0)
    x,y,z=v.T; a=abs(x); band=ss(640,790,y)*ss(960,850,y); v[:,1]-=48*np.exp(-(a/46)**2)*band*ss(95,40,abs(z))        # crotch
    x,y,z=v.T; a=abs(x); c=np.interp(y,[82,503,923],[176,117,81]); inner=ss(8,42,c-a)*ss(300,520,y)*ss(860,760,y); v[:,0]-=np.sign(x)*9*inner*ss(0,14,a)
    x,y,z=v.T; a=abs(x); c=np.interp(y,[82,503,923],[176,117,81]); v[:,0]-=np.sign(x)*np.interp(y,[110,200,245,300,400,456,525,590,660,740],[0,5,9,14,16,16,14,12,7,0])*ss(-8,30,c-a)        # inner side of knee and calf
    x,y,z=v.T; a=abs(x); v[:,2]+=25*ss(1170,1300,y)*ss(1452,1372,y)*ss(0,70,z)*ss(185,105,a)*(1-np.clip(J(*['B_'+s_+'_'+n for s_ in 'RL' for n in ('UpperArm','Forearm','Hand')])*1.6,0,1))        # upper chest
    x,y,z=v.T; a=abs(x); v[:,0]+=np.sign(x)*9*np.interp(y,[45,85,120,170],[0,1,1,0])*ss(5,-30,np.interp(y,[82,503],[186,117])-a)        # outer side of the ankle
    return head_warp(v)
v_rest=v; v=reshape(v,sw)
for s_,k_ in SIDES:        # what lies in the sleeve turns with the sleeve
    e_,w_=joints['B_'+s_+'_Forearm'],joints['B_'+s_+'_Hand']; t_=(v-e_)@(w_-e_)/((w_-e_)@(w_-e_)); r_=np.linalg.norm(v-e_-t_[:,None]*(w_-e_),axis=1); n_=names.index('B_'+s_+'_Forearm'); u_=names.index('B_'+s_+'_UpperArm')
    m_=ss(84,56,r_)*((t_>EW[0])&(t_<.5)&(v[:,0]*k_>230)); give=m_*np.maximum(0,np.minimum(sw[:,u_],ss(*EW,t_)-sw[:,n_])); sw[:,n_]+=give; sw[:,u_]-=give
    if not fine:        # share the bend out over the neighbours: a sharp change of weight folds the elbow like paper
        e2=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e2=np.vstack([e2,e2[:,::-1]]); num=np.maximum(1,np.bincount(e2[:,0],minlength=len(v))); soft=(ss(-.85,-.45,t_)*ss(.07,-.01,t_)*(r_<150)*(v[:,0]*k_>200))[:,None]*.6
        for _ in range(ROUNDS): mean=np.stack([np.bincount(e2[:,0],sw[e2[:,1],c_],len(v)) for c_ in (n_,u_)],1)/num[:,None]; both=sw[:,[n_,u_]].sum(1,keepdims=True); new=sw[:,[n_,u_]]*(1-soft)+mean*soft; new*=both/np.maximum(new.sum(1,keepdims=True),1e-9); sw[:,[n_,u_]]=new
if not fine:        # left wrist: one edge ran from the middle of the forearm to the hand and cut through the cuff; its hidden corner goes to the place it has on the right
    k_=np.linalg.norm(v-[355,1025,-7],axis=1); assert k_.min()<3,k_.min(); v[k_.argmin()]=[368,953,25]
mats=mesh['mat']
def eyeballs(v):
    """The eye is a part of a ball that runs back into its socket, not a flat splinter."""
    f_=f[mats=='Eye']; e=np.sort(np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); rim=np.unique(u[c==1]); own=np.setdiff1d(np.unique(f_),rim); q=mesh['v'].astype(float); v=v.copy()
    for s,k in SIDES:
        if fine: at_,mv_=[np.load(W/'eyerim.npz')[f'{n_}{k}'] for n_ in ('at','mv')]; e_=np.exp(-((v[:,None]-at_[None])**2).sum(2)/2/3.5**2); v+=(e_@mv_)/np.maximum(e_.sum(1),.6)[:,None]
        else:        # second review: the outline is an almond with even steps, not a splinter with corners
            r0=rim[q[rim,0]*k>0]; c_=(v[r0].min(0)+v[r0].max(0))/2; p_=(v[r0]-c_)[:,:2]; ax_=np.linalg.svd(p_-p_.mean(0))[2][0]; ax_=ax_*np.sign(ax_[0]); up_=A([-ax_[1],ax_[0]]); l_,h_=p_@ax_,p_@up_; l0,h0=(l_.max()+l_.min())/2,(h_.max()+h_.min())/2; la,ha=np.ptp(l_)/2,np.ptp(h_)/2*1.06; ph=np.arctan2((h_-h0)/ha,(l_-l0)/la); o_=np.argsort(ph); even=np.empty(len(ph)); lin=2*pi*np.arange(len(ph))/len(ph); even[o_]=lin+np.angle(np.exp(1j*(ph[o_]-lin)).mean()); d_=np.angle(np.exp(1j*(even-ph))); ph=ph+.6*d_
            new_=c_[:2]+(l0+la*np.cos(ph))[:,None]*ax_+(h0+ha*np.sin(ph))[:,None]*up_; B_=np.c_[p_,np.ones(len(p_)),p_[:,:1]**2]; co=np.linalg.lstsq(B_,v[r0,2],rcond=None)[0]; dn=(new_-c_[:2]); z1=np.c_[dn,np.ones(len(dn)),dn[:,:1]**2]@co; mv_=np.c_[new_,.7*z1+.3*v[r0,2]]-v[r0]; EYES.update({f'at{k}':v[r0].copy(),f'mv{k}':mv_}); v[r0]+=mv_; print('eye rim moved, mm',np.linalg.norm(mv_,axis=1).round(1).tolist())
        i=own[q[own,0]*k>0]; r_=rim[q[rim,0]*k>0]; d=np.linalg.norm(q[i][:,None]-q[r_][None],axis=2).min(1); ball=106.5+np.sqrt(np.maximum(0,17.5**2-(abs(q[i,0])-31)**2-(q[i,1]-1589)**2)); v[i,2]+=(ball-q[i,2])*(ss(0,4,d) if fine else 1)
    return v
EYES={}; v=eyeballs(v)
if not fine: np.savez(W/'eyerim.npz',**EYES)
# The nose hole: the reduced septum stood in it as torn splinters. Its floor becomes one calm dark cup.
v_before_cup,mats_before_cup=v.copy(),mats.copy(); cup=(abs(v[:,0])<13)&(v[:,1]>1540.5)&(v[:,1]<1564.5)&(v[:,2]>95)&(v[:,2]<131); v[cup]=np.stack([v[cup,0]*.7,1552+(v[cup,1]-1552)*.7,104+.25*(v[cup,2]-118)],1); mats[cup[f].any(1)]='Hollow'
if fine:        # the dense mesh: the hole is one sheet from the rim down to the floor; the torn layers of the septum go behind it, where no bake ray meets them
    from scipy.spatial import cKDTree
    v=v_before_cup; d_=np.hypot(v[:,0]/13.,(v[:,1]-1552.5)/12.); hole=np.flatnonzero((d_<1.12)&(v[:,2]>88)&(v[:,2]<142)); ring=np.flatnonzero((d_>1.12)&(d_<1.35)&(v[:,2]>100)&(v[:,2]<145))
    xy=v[ring][:,:2]; near_=cKDTree(xy); top_=np.array([v[ring[k_],2].max() for k_ in near_.query_ball_point(xy,3.)]); dist,k_=near_.query(v[hole][:,:2],24); w_=1/(dist+1.5)**2; rim_=(top_[k_]*w_).sum(1)/w_.sum(1)
    own=cKDTree(v[hole][:,:2]); high=np.array([v[hole[k_],2].max() for k_ in own.query_ball_point(v[hole][:,:2],1.6)]); behind=(v[hole,2]<high-2.5)&(d_[hole]<.95); e_=ss(.62,1.0,d_[hole]); keep_=ss(1.0,1.12,d_[hole])
    sheet=104+(rim_-104)*e_; v[hole,2]=np.where(behind,np.minimum(sheet,v[hole,2])-9,sheet*(1-keep_)+v[hole,2]*keep_)
    seen=np.setdiff1d(np.flatnonzero((d_<1.6)&(v[:,2]>88)&(v[:,2]<145)),hole[behind]); calm=cKDTree(v[seen][:,:2])        # calm the torn rim
    for _ in range(3): z_=v[seen,2]; v[seen,2]=[np.average(z_[k_],weights=np.exp(-np.sum((v[seen[k_],:2]-v[i_,:2])**2,1)/1.6)) for i_,k_ in zip(seen,calm.query_ball_point(v[seen][:,:2],2.2))]*ss(1.5,1.2,d_[seen])+z_*(1-ss(1.5,1.2,d_[seen]))
    mats=mats_before_cup; back_=np.zeros(len(v),bool); back_[hole]=True; mats[(back_&(d_<.86))[f].all(1)]='Hollow'; back_[:]=False; back_[hole[behind]]=True; mats[back_[f].any(1)]='Hollow'
# Use one dark clay along the gum folds and inside the mouth before painting.
mats[mats=='Gum']='Hollow'
x,y,z=v_rest.T
side=np.where(x<0,'R','L')
ax=abs(x)
part=np.full(len(v),'Chest',dtype='<U14')
part[(y>1450)|((y>1430)&(z>98))]='Skull'
part[(y>1510)&(ax>69)&(z<68)]='Ear'
part[y<1225]='Suit'
for s,k in SIDES:
    own=side==s
    def group(*parts):
        return sw[:,[i for i,n in enumerate(names) if n.startswith(tuple('B_'+s+'_'+a for a in parts))]].sum(1)
    part[own&(y<872)]=s+'Leg'
    part[own&(y<108)]=s+'Foot'
    part[own&(y<90)&(z<6)]=s+'Heel'
    part[own&(y<75)&(z>142)]=s+'Toes'
    arm=group('UpperArm','Forearm','Hand','Finger')>.26
    part[arm]=s+'Arm'
    part[arm&(group('Hand','Finger')>.48)]=s+'Palm'
    part[arm&(group('Finger')>.40)]=s+'Digits'
labels.extend(part)
vertices.extend(v)
# Project MPFB weights onto the four most influential joints.
def top4(w):
    take=np.argsort(-w,axis=1)[:,:4]
    out=np.zeros_like(w)
    np.put_along_axis(out,take,np.take_along_axis(w,take,axis=1),axis=1)
    return out/out.sum(1,keepdims=True)
# The lower ear yields against the floor on the final head turn only.
fold=(part=='Ear')*np.clip((x-78)/50,0,1)
sw[:,names.index('EarRest')]=fold
sw[:,names.index(H)]-=fold
skin0=top4(sw)
def vnormals(v,f):
    a,b,c=v[f].transpose(1,0,2); n=np.zeros_like(v)
    e=[unit(b-a),unit(c-b),unit(a-c)]; fn=unit(np.cross(b-a,c-a))
    for k in range(3):
        w=np.arccos(np.clip(-(e[k]*e[k-1]).sum(1),-1,1)); np.add.at(n,f[:,k],fn*w[:,None])
    return unit(n)
# The suit is one piece (final review): the strap grows out of the leather beside the lacing. Two curves in the plane (|x|, height), the same on chest and back.
NECK=[(-9,900),(-9,1004),(8.0,1030),(11,1088),(16,1112),(33,1192),(54,1274),(60,1330),(70,1390),(79,1440),(83,1500),(83,1560)]        # edge towards the middle: slit, V of the lacing, neck side of the strap
ARM_=[(330,1154),(182,1157),(152,1166),(126,1188),(109,1222),(101,1268),(101,1330),(108,1390),(116,1440),(122,1500),(122,1560)]              # armhole: from below the armpit up to the shoulder
def curve_distance(pts):
    q=suit.smooth(pts,12); return lambda p: suit.polyline(abs(p[:,0]),p[:,1],q)[0]
neck_=curve_distance(NECK); arm_=curve_distance(ARM_)
def top_edge(p): return np.maximum(neck_(p),-arm_(p))        # below 0 = suit
def heel_edge(p): return -20*np.logaddexp((p[:,1]-99)/20,(12+.16*p[:,1]-p[:,2])/20)      # rounded corner over the ankle
def split(dist,region):
    """Split the surface along dist=0 with shared vertices. One line after the other, so that a strap may be narrower than a triangle."""
    global v,f,mats,sw,part
    cuts=region&(dist[f].min(1)<0)&(dist[f].max(1)>0); near=.6; n=len(v); made={}; ends=[]; new=[]; nm=[]
    for i in np.unique(f[cuts]):
        if abs(dist[i])<near: dist[i]=0        # a line that passes a corner within 0.6 mm goes through it: no slivers
    def between(i,j):
        key=(min(i,j),max(i,j))
        if key not in made: made[key]=n+len(ends); ends.append((*key,dist[key[0]]/(dist[key[0]]-dist[key[1]])))
        return made[key]
    for tri0,mat in zip(f[cuts],mats[cuts]):
        for sign in (1,-1):
            poly=[]
            for i,j in zip(tri0,np.roll(tri0,-1)):
                if dist[i]*sign>=0: poly.append(i)
                if dist[i]*dist[j]<0: poly.append(between(i,j))
            for i in range(1,len(poly)-1): new.append((poly[0],poly[i],poly[i+1])); nm.append(mat)
    if not ends: return
    whole=f[~cuts]; keep=np.ones(len(whole),bool); wm=mats[~cuts]        # a neighbour outside the region takes the new corner too: no crack at the end of the line
    for k,t3 in enumerate(whole):
        for a,b,c in (t3,np.roll(t3,-1),np.roll(t3,-2)):
            m_=made.get((min(a,b),max(a,b)))
            if m_ is not None: keep[k]=False; new+=[(a,m_,c),(m_,b,c)]; nm+=[wm[k]]*2; break
    i,j,t=(A(c) for c in zip(*ends)); i,j=i.astype(int),j.astype(int); t=t[:,None]
    v=np.vstack([v,v[i]+t*(v[j]-v[i])]); sw=np.vstack([sw,sw[i]+t*(sw[j]-sw[i])]); part=np.r_[part,part[i]]; f=np.vstack([whole[keep],A(new)]); mats=np.r_[wm[keep],A(nm,dtype=mats.dtype)]
mats=mats.astype('<U12'); body_=lambda: (abs(v[:,0])<212)&(v[:,1]<1512)&(part!='Ear')
def upper(): return (body_()[f].all(1))&(v[f][:,:,1].min(1)>1000)
split(np.where(abs(v[:,2])>10,v[:,0],50.),(v[f][:,:,1].max(1)<1300)&(v[f][:,:,1].min(1)>940)&(abs(v[f][:,:,0]).max(1)<60))        # a middle line, or the slit falls between two corners
split(neck_(v),upper()); split(arm_(v),upper())
split(heel_edge(v),v[f][:,:,1].max(1)<131)
c_=v[f].mean(1); top=top_edge(c_); mats[(c_[:,1]>1000)&(c_[:,1]<1300)]='Bone'; up_=upper()|((c_[:,1]>1000)&(c_[:,1]<1260)&body_()[f].all(1)); mats[up_]=np.where(top[up_]<0,'Leather','Bone')
low_=v[f][:,:,1].max(1)<131; mats[low_]=np.where(heel_edge(c_[low_])<0,'Leather','Bone')
# Second review: the strap goes over the collar bone in one arc. The skin has a hollow 9 mm deep there with a sharp shelf in front of it, and the leather had followed it like a step. After the cuts, so that no face changes.
v_cut=v.copy(); q_=(v-[0,1445,50])@A([0,.78,-.62]); h_=(v-[0,1445,50])@A([0,.62,.78]); a_=abs(v[:,0]); v=v+(np.interp(q_,[-40,-25,-14,-6,0,9,19,26,45],[0,-1,-1.5,5.8,8.5,7.3,5,3.7,0])*ss(116,86,a_)*ss(60,75,a_)*(abs(h_)<25)*(part!='Ear'))[:,None]*unit(A([0,.62,.78]))
def shoulder_even(v):
    """Third review: under the strap the skin had small walls and shelves, and the trim dipped behind them. Both meshes take one evened surface there (local plane fit over 9 mm, from the points of the game mesh), fading out beside the strap."""
    c_=A([1385.,-10]); polar=lambda q: np.stack([q[:,0],np.arctan2(q[:,2]-c_[1],q[:,1]-c_[0])*90],1); zone=lambda q: (abs(q[:,0])>55)&(abs(q[:,0])<150)&(q[:,1]>1385)&(q[:,1]<1530)
    if not fine: np.savez(W/'strap_low.npz',p=v[zone(v)&(part!='Ear')])
    src=np.load(W/'strap_low.npz')['p']; src=src[(abs(src[:,0])>70)&(src[:,1]<1503)&(src[:,1]+src[:,2]*.8<1535)]; out=v.copy()
    for s_ in (-1,1):
        S=src[src[:,0]*s_>0]; a_=polar(S); r_=np.hypot(S[:,1]-c_[0],S[:,2]-c_[1]); dens=1/np.maximum(1,np.exp(-(np.linalg.norm(a_[:,None]-a_[None],axis=2)/5)**2).sum(1)); k=np.flatnonzero(zone(v)&(part!='Ear')&(v[:,0]*s_>0)); b_=polar(v[k]); rr=np.hypot(v[k,1]-c_[0],v[k,2]-c_[1]); ax_=abs(v[k,0])
        w=np.minimum(ss(68,78,ax_),ss(134,122,ax_))*ss(1392,1415,v[k,1])*ss(40,60,rr); fit=rr.copy()
        for n_ in np.flatnonzero(w>0):
            d=a_-b_[n_]; g_=np.exp(-.5*((d/[8.,10.])**2).sum(1))*dens; M_=np.c_[np.ones(len(d)),d]; H_=M_.T@(M_*g_[:,None])+np.diag([0,2.,2.])*g_.sum(); fit[n_]=np.linalg.solve(H_,M_.T@(g_*r_))[0]
        mv=w*np.clip(fit-rr,-6,6); u_=np.stack([0*rr,(v[k,1]-c_[0])/rr,(v[k,2]-c_[1])/rr],1); out[k]=v[k]+mv[:,None]*u_; print('shoulder evened, mm',s_,mv.min().round(1),mv.max().round(1))
    return out
v=shoulder_even(v)
x,y,z=v.T; ax=abs(x); NV=len(v); NSKIN=NV; skin0=top4(sw); faces=[]; materials=[]; labels=list(part); vertices=list(v); weights=[{names[l]:w[l] for l in np.flatnonzero(w)} for w in skin0]
field=np.where(y>600,top_edge(v_cut),heel_edge(v_cut)); field[(~body_())&(y>1000)]=150
def chains(edges):
    """the edges of the leather as closed loops, longest first"""
    from collections import defaultdict
    nb=defaultdict(list)
    for a,b in edges: nb[a].append(b); nb[b].append(a)
    left={tuple(sorted(e)) for e in edges}; out=[]
    while left:
        a,b=left.pop(); loop=[a,b]
        while True:
            n=[k for k in nb[loop[-1]] if tuple(sorted((k,loop[-1]))) in left]
            if not n: break
            left.discard(tuple(sorted((n[0],loop[-1])))); loop.append(n[0])
        if loop[0]==loop[-1]: loop.pop()
        out.append(loop)
    return sorted(out,key=len,reverse=True)
def leather_edges():
    e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); l=np.tile(mats=='Leather',3); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel(); a=np.bincount(i,l); b=np.bincount(i,~l); return u[(a>0)&(b>0)]
_v=A(vertices); _n=vnormals(_v,f)
def rowweights(ids,ws):
    d=Counter()
    for i,w in zip(ids,ws):
        r=weights[i]
        for k,q in r.items(): d[k]+=float(q)*float(w)
    return dict(d)
def shoulder_arc(P0,N0,t,at,p,q):
    """Third review: the trim of the game mesh goes over the shoulder in one arc. Its few points stood where the rim has corners, up to 88 mm apart; now they follow the evened rim, closer where it bends more."""
    from scipy.ndimage import gaussian_filter1d as gf
    P0,N0,t=P0.copy(),N0.copy(),t.copy(); n=len(P0); up=P0[:,1]>1392
    if up.all() or not up.any(): return P0,N0,t
    first=[k for k in range(n) if up[k] and not up[k-1]]
    for a in first:
        run=[a]
        while up[(run[-1]+1)%n]: run.append((run[-1]+1)%n)
        L=at[-1]; t0,t1=t[a-1],t[(run[-1]+1)%n]; t1+=L*(t1<=t0); u=np.arange(t0,t1+.5,1.); at2=np.r_[at,at[1:]+L]; line=np.stack([np.interp(u,at2,np.r_[c,c[1:]]) for c in p.T],1); nn=np.stack([np.interp(u,at2,np.r_[c,c[1:]]) for c in q.T],1)
        pin=(ss(0,25,u-u[0])*ss(0,25,u[-1]-u))[:,None]; line=line*(1-pin)+gf(line,9,axis=0,mode='nearest')*pin; nn=unit(gf(nn,14,axis=0,mode='nearest')); d=unit(np.gradient(line,axis=0)); bend=gf(np.linalg.norm(np.gradient(d,axis=0),axis=1),5); s_=np.r_[0,np.cumsum((1+55*bend)[1:])]; at_=np.interp(np.linspace(0,s_[-1],len(run)+2)[1:-1],s_,np.arange(len(u)))
        new_t=(t0+at_)%L; P0[run]=np.stack([np.interp(at_,np.arange(len(u)),c) for c in line.T],1); N0[run]=unit(np.stack([np.interp(at_,np.arange(len(u)),c) for c in nn.T],1)); t[run]=new_t        # the weights move along with the points
    return P0,N0,t
def hem(part,ids,n,side,closed=False,flat=None,scale=1.):
    """Turned, stitched edge of the leather along a cut line: this is what gives the suit its thickness. side = direction of the bare skin."""
    p=_v[ids]; q=_n[ids]; pk=v_cut[ids]
    if closed: p=np.vstack([p,p[:1]]); q=np.vstack([q,q[:1]]); ids=list(ids)+[ids[0]]; pk=np.vstack([pk,pk[:1]])
    at=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,at[-1],n+closed)
    if not fine:        # even steps cut the corners of the coarse skin and the band sinks in between: keep the rim's own corners that matter most
        from scipy.ndimage import gaussian_filter1d
        q=unit(gaussian_filter1d(q,1.5,axis=0,mode='wrap' if closed else 'nearest')); keep=[0,len(p)-1]; ak=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pk,axis=0),axis=1))]
        while len(keep)<n+closed:
            keep.sort(); line=np.stack([np.interp(ak,ak[keep],pk[keep,c]) for c in range(3)],1); d=np.linalg.norm(pk-line,axis=1); d[(abs(ak[:,None]-ak[keep]).min(1)<11)]=-1; keep.append(int(d.argmax()))        # chosen on the shape before the strap was lifted: the same corners as in the UV layout
        t=at[sorted(keep)]
    if closed: t=t[:-1]
    P0=np.stack([np.interp(t,at,c) for c in p.T],1); N0=unit(np.stack([np.interp(t,at,c) for c in q.T],1))
    if fine:
        from scipy.ndimage import gaussian_filter1d as gf; m_='wrap' if closed else 'nearest'; P0=gf(P0,1.6,axis=0,mode=m_); N0=unit(gf(N0,4,axis=0,mode=m_))
    if not fine and part=='Hem': P0,N0,t=shoulder_arc(P0,N0,t,at,p,q)
    T=unit(np.roll(P0,-1,0)-np.roll(P0,1,0)) if closed else unit(np.gradient(P0,axis=0))
    N0=unit(N0-T*(N0*T).sum(1,keepdims=True)); C0=np.cross(T,N0); C0*=np.sign((C0@A(side,float)).sum()) if side is not None else np.sign((C0*np.stack([-np.sign(P0[:,0]),0*P0[:,0],0*P0[:,0]],1)).sum())
    if fine:
        sec=A([(6,-6),(7.4,.4),(7.2,2.8),(5.9,4.6),(3.9,5.4),(1.2,5.3),(-1.4,4.9),(-3.0,4.4),(-4.0,3.3),(-5.0,4.0),(-6.6,3.8),(-8.2,2.7),(-9.6,.6),(-10,-6)])
    else: sec=A([(6.5,-5.5),(-.6,5.4),(-8.5,-5.5)])       # steep on both sides: a flat side cuts the uneven skin in a ragged line
    if not fine and part=='Hem' and closed: N0=unit(N0*2+np.roll(N0,1,0)+np.roll(N0,-1,0))
    raise_=np.zeros(n)
    if not fine and part=='Hem':
        o_=np.argsort(t); L_=at[-1]; ring=lambda c: np.r_[c[o_[-1]],c[o_],c[o_[0]]]; tt_=np.r_[t[o_[-1]]-L_,t[o_],t[o_[0]]+L_]; nq=np.stack([np.interp(at,tt_,ring(c)) for c in N0.T],1); line=np.stack([np.interp(at,tt_,ring(c)) for c in P0.T],1); assert closed
        out_=((p-line)*nq).sum(1); seg=np.clip(np.searchsorted(tt_,at,'right')-1,0,n)
        for g_ in range(n+1): m_=out_[seg==g_].max(initial=0); i1,i2=o_[(g_-1)%n],o_[g_%n]; raise_[i1]=max(raise_[i1],.75*m_); raise_[i2]=max(raise_[i2],.75*m_)
        raise_=np.minimum(raise_,2.4)
    low_side=ss(108,130,abs(P0[:,0]))*ss(1235,1205,P0[:,1]) if part=='Hem' else np.zeros(n); raise_=raise_*(1-.65*low_side)        # third review: under the armpit the trim stood out of the outline as a tab; there it runs into the side panel
    rows=[]; ws=[]
    for k in range(n):
        h=scale*(1 if flat is None else flat(N0[k]))*(1-.5*low_side[k]); wob=1+(.07*np.cos(2*pi*t[k]/8.5+np.sin(t[k]/19)) if fine else 0)
        r=P0[k]+C0[k]*sec[:,:1]*scale+N0[k]*(sec[:,1:]*np.where(sec[:,1:]>0,h*wob,1)+np.where(sec[:,1:]>0,raise_[k],0)); r[:,1]=np.maximum(0,r[:,1]); rows.append(r)
        i=min(np.searchsorted(at,t[k],'right')-1,len(at)-2); a=(t[k]-at[i])/max(1e-6,at[i+1]-at[i]); ws.append(rowweights([ids[i],ids[i+1]],[1-a,a]))
    loft(part,'Strap',rows,ws,closed)
def hems():
    for loop in chains(leather_edges()):
        q=_v[loop]
        if len(loop)<8: print('short leather edge',len(loop),q.mean(0).round()); continue
        if q[:,1].max()<200: hem(('R' if q[:,0].mean()<0 else 'L')+'HeelHem',loop,90 if fine else 15,(0,-.35,1),True,lambda n:float(suit.ss(-.75,-.1,n[1])),.68)
        elif abs(q[:,0].mean())>40: hem('Hem',loop,150 if fine else 24,(np.sign(q[:,0].mean()),0,0),True,None,.80)
        else: hem('Hem',loop,300 if fine else 39,None,True,None,.80)
# Surface hits keep bands and fasteners on the same anatomical landmark on both meshes.
F0=mesh['f']
def project(axis,mask):
    """outermost hit of the surface along one axis; triangles in 12 mm bins of the first free coordinate, or the bake mesh takes minutes"""
    T=F0[mask[F0].all(1)]; q=v[T]; j,k=[n for n in range(3) if n!=axis]; a,b,c=q.transpose(1,0,2); u=b-a; w=c-a
    det=u[:,j]*w[:,k]-u[:,k]*w[:,j]; det=np.where(abs(det)<1e-8,np.nan,det); lo=np.floor(q[:,:,j].min(1)/12).astype(int); hi=np.floor(q[:,:,j].max(1)/12).astype(int); bins={}
    for n in range(lo.min(),hi.max()+1): bins[n]=np.flatnonzero((lo<=n)&(hi>=n))
    def hit(x,y,d,weights=False):
        at=bins[int(np.floor(x/12))]; h=x-a[at,j]; t=y-a[at,k]; r=(h*w[at,k]-t*w[at,j])/det[at]; s=(t*u[at,j]-h*u[at,k])/det[at]
        ok=(r>=0)&(s>=0)&(r+s<=1); assert ok.any(),(x,y,d); at,r,s=at[ok],r[ok],s[ok]
        depths=a[at,axis]+u[at,axis]*r+w[at,axis]*s; i=(d*depths).argmax()
        if not weights: return depths[i]
        wt=A([1-r[i]-s[i],r[i],s[i]])@skin0[T[at[i]]]; return depths[i],{names[l]:wt[l] for l in np.flatnonzero(wt)}
    return hit
surface=project(2,ax<225)
outer=project(0,(ax<250)&(y<969))
def wt_at(p,d): return surface(p[0],p[1],d,True)[1]
def dome(part,p,d,r,bone):
    u=X; w=np.cross(d,u)
    if fine:
        prof=[(1,-4),(1.05,.6),(.98,2.2),(.80,2.7),(.66,1.9),(.60,1.3),(.56,2.6),(.42,3.9),(.22,4.7),(.03,4.95)]; loft(part,'Metal',[[p+d*h+r*k*(u*cos(t)+w*sin(t)) for t in circ(20)] for k,h in prof],bone); return
    n=6; off=len(vertices); pts=[p-d*13+r*1.05*(u*cos(t)+w*sin(t)) for t in circ(n)]+[p+d*5.4]; f_=[(k,(k+1)%n,n) for k in range(n)]; q=A(pts); a,b,c=q[A(f_)].transpose(1,0,2)
    if np.sum((a-p)*np.cross(b-p,c-p))<0: f_=[t[::-1] for t in f_]
    faces.extend(A(f_)+off); materials.extend(['Metal']*len(f_)); vertices.extend(pts); labels.extend([part]*len(pts)); weights.extend([bone]*len(pts))
def cord(p,mid,q,wp,wq):
    if not fine: tube('Lacing','Cord',[p,mid,q],[4.2]*3,[wp,{k:.5*wp.get(k,0)+.5*wq.get(k,0) for k in wp|wq},wq],3,Z,'ab'); return        # third review: each end moves with its stud
    t=np.linspace(0,1,28); path=[(1-k)**2*p+2*k*(1-k)*(2*mid-(p+q)/2)+k*k*q for k in t]; ax=unit(q-p); u=unit(np.cross(ax,Z)); v2=np.cross(ax,u)
    loft('Lacing','Cord',[[c+4.0*(1+.16*cos(2*a-9.5*k))*(u*cos(a)+v2*sin(a)) for a in circ(14)] for c,k in zip(path,t)],trunk)
def outfit():
    for d in (-1,1):
        def stud(s,i):
            h=1100+43*i
            x=s*(26+11.2*i)
            return A([x,h,surface(x,h,d)+d*(7+float(np.interp(h,[1100,1150,1190],[.8,1.6,2.8])))])
        for s in (-1,1):
            for i in range(5):
                p=stud(s,i)
                dome('Stud',p,Z*d,9.4,wt_at(p,d))
                if i<4:
                    q=stud(-s,i+1)
                    mid=(p+q)*.5
                    mid[2]=surface(0,mid[1],d)+d*(14+5*s)
                    p1,q1=p-Z*d*5,q-Z*d*5        # second review: clear of the skin all the way from eyelet to eyelet
                    if True:        # third review: the front too, the cord thinned to a thread by his upper left stud
                        need=lambda a_,m_: max((3.4-d*(c_[2]-surface(c_[0],c_[1],d)))/k_ for k_ in np.linspace(.3,1,12) for c_ in [a_+(m_-a_)*k_])
                        up_=[float(np.clip(need(a_,mid)*.22,0,4)) for a_ in (p1,q1)]; p1,q1=p1+Z*d*up_[0],q1+Z*d*up_[1]; lift_=max(0,need(p1,mid),need(q1,mid)); mid[2]+=d*lift_
                        if lift_: print('lace lifted, mm',s,i,round(lift_,1),up_)
                    cord(p1,mid,q1,wt_at(p,d),wt_at(q,d))

def tab(part,c,d,u,r,w,bone,k=1.):
    """leather loop that holds a ring: from the strip above it over the wire and back into the leather inside it"""
    x=unit(np.cross(u,d)); a=[(r+18,-16,8.4),(r+11,-4,8.4),(r+1.5,w+2.4,7.4),(r-9,-1,8),(r-14,-14,7)]
    if fine:
        from scipy.interpolate import PchipInterpolator
        t=np.linspace(0,1,17); q=A(a); a=np.stack([PchipInterpolator(np.linspace(0,1,5),c0)(t) for c0 in q.T],1); sec=[(-1,-.9),(-1.03,.2),(-.94,1.0),(-.74,1.25),(-.66,.75),(-.5,1.15),(0,1.3),(.5,1.15),(.66,.75),(.74,1.25),(.94,1.0),(1.03,.2),(1,-.9)]
    else: a=[a[0],a[2],a[4]]; sec=[(-1,-1),(-1,1.1),(1,1.1),(1,-1)]
    loft(part,'Strap',[[c+u*(r+(h-r)*k)+d*(o+1.7*n)+x*(m*hw*k) for m,n in sec] for h,o,hw in a],bone,buried='ab')

slim=lambda t: np.interp(t,[.1,.3,.6,.80,.905,.93],[.97,.92,.84,.805,.85,.885])      # final review: wide at the elbow, a fifth narrower at the wrist
def cuff(side,e,w,db,bone):
    from scipy.interpolate import PchipInterpolator
    # place along the forearm, radius: flared top with a rolled rim, waist, rolled rim at the wrist, turned in at both ends
    low=[(.155,46),(.098,51),(.118,60),(.168,54.5),(.50,50),(.905,39.4),(.915,40.4),(.985,39.6),(1.0,30.5)]
    low=[(t,r*slim(t)) for t,r in low]
    X0=unit(np.cross(db,Z)); X0=X0*(1 if side=='L' else -1)*-1; Z0=np.cross(X0,db)
    n=96 if fine else 12
    if not fine: rows=[[e+t*(w-e)+(X0*cos(q)+Z0*sin(q))*r for q in circ(n)] for t,r in low]
    else:
        prof=[(.155,46),(.115,48.5),(.099,51.5),(.099,55.5),(.106,58.8),(.118,60.2),(.134,60.3),(.148,59.2),(.156,57.2),(.160,55.2),(.168,54.6),(.178,54.9)]
        body=PchipInterpolator([.178,.34,.50,.70,.884],[54.9,53,50,43.6,38.6]); prof+=[(t,float(body(t))) for t in np.linspace(.19,.872,58)]
        prof+=[(.884,38.4),(.896,38.5),(.904,38.8),(.910,39.6),(.920,40.2),(.94,40.1),(.962,40.0),(.978,39.8),(.988,39.2),(.996,36.5),(1.0,30.5),(.985,29)]      # a flat turned edge, no roll
        rng=np.random.default_rng(31 if side=='L' else 47); T=A([t for t,_ in prof]); R0=A([r for _,r in prof])*slim(T); Q=circ(n); L=np.linalg.norm(w-e); tt,qq=np.meshgrid(T*L,Q,indexing='ij'); h=np.zeros(tt.size); u,yv=(qq*48).ravel(),tt.ravel()
        inside=((T>.185)&(T<.845))[:,None]*1.
        # Folds that start at the elbow crease and at the wrist, then small creases, each on its own place.
        for a0,t0,a1,t1,sg,wd,dp in [(150,.24,255,.29,6,6,2.4),(160,.35,235,.33,-5,6,1.8),(30,.72,120,.66,5,5.5,2.0),(200,.78,290,.70,-6,5.5,2.2),(300,.80,352,.74,4,5,1.6),(60,.80,140,.81,-4,5,1.8),(100,.45,150,.56,5,7,1.2),(270,.38,320,.52,-6,7,1.2)]:
            a0,a1=a0+rng.normal(0,9),a1+rng.normal(0,9); suit.crease(h,u,yv,(np.radians(a0)*48,t0*L),(np.radians(a1)*48,t1*L),sg,wd,dp)
        for _ in range(70):
            a0=rng.uniform(5,355); t0=rng.uniform(.2,.84); l=rng.uniform(14,44); tl=rng.normal(0,.5); suit.crease(h,u,yv,(np.radians(a0)*48,t0*L),(np.radians(a0)*48+l*cos(tl),t0*L+l*sin(tl)),rng.normal(0,3),rng.uniform(1.6,3.),rng.uniform(.4,1.),.3,.4)
        # Seam along the inside of the forearm, one edge lies over the other, and the strip under the rings.
        du=(qq-pi)*48; s0=suit.ss(-1.,1.,du)*suit.ss(26,4,du)*1.9-1.1*suit.g(du-7.5,1.2)-1.2*suit.g(du+1.6,1.6)
        dq=np.minimum(qq,2*pi-qq)*48; s0+=2.2*suit.ss(17.5,15.2,dq)-.9*suit.g(dq-11.8,1.2)-1.1*suit.g(dq-19.5,2)
        r=R0[:,None]+(h.reshape(tt.shape)+s0)*inside
        stitch=((T>.136)&(T<.15))|((T>.932)&(T<.948)); r=r-1.0*stitch[:,None]+.35*np.cos(Q*22)[None]*((T>.105)&(T<.156))[:,None]
        rows=e+tt[...,None]/L*(w-e)+(X0*np.cos(qq)[...,None]+Z0*np.sin(qq)[...,None])*r[...,None]
    loft(side+'Cuff','Leather',rows,bone)

def gear(side,s):
    a='B_'+side+'_'
    th,ca,fo=a+'Thigh',a+'Calf',a+'Foot'
    ft=joints[fo]
    def wt(v):
        y=v[1]
        if y>820:return blend(th,'B_Pelvis',(y-820)/142)
        if y>365:return blend(ca,th,(y-421)/158)
        return blend(fo,ca,(y-56)/84)
    for h in suit.HOOKS:
        z=np.interp(h,[140,360,540,790],[4,2,18,21])
        x=outer(h,z,s); c=A([x+7.5*s,h,z]); d=unit(A([s,.1,.07])); w=wt([0,h,0])
        torus(side+'Rings',c,d,23,8.0,w); tab(side+'Tabs',c,d,unit(Y-d*(Y@d)),23,8.0,w)
    for i,(dx,h,z) in enumerate([(-28,15,230),(-3,16,232),(16,17,218),(32,15,201),(48,14,185)]):
        p=A([s*(176+dx),h,z])
        r=10-i
        tube(side+'Toenails','Nail',[p+[s*i*b,k,l] for b,k,l in [(0,2,-14),(0,5,4),(.4,1,18),(1,3-h,34-i)]],
             [r*.86,r,r*.65,1.1],fo,7 if fine else 3,X)
    lo,ha=a+'Forearm',a+'Hand'
    e,w=joints[lo],joints[ha]
    db=unit(w-e)
    cuff(side,e,w,db,lo)
    for t,r in [(.245,54.5),(.51,49.5),(.775,41.5)]:
        d=unit(np.cross(db,Z))*(-s); c=e+t*(w-e)+d*(r*slim(t)+3)
        torus(side+'CuffRings',c,d,18.5,6.8,lo); tab(side+'CuffTabs',c,d,-db,18.5,6.8,lo,.82)
    for i in range(5):
        name=a+'Finger'+str(i)
        d=unit(joints[name+'1']-joints[name])
        u=unit(np.cross(Z,d))*-s if i else -Y
        length=[.9,1,1.08,1,.84][i]
        p2=joints[name+'2']
        if i==0: p2=p2-11*d+A([5.2*s,-4.8,7.8])        # the thumb's flesh does not lie on its joint line: the claw started 2 mm in front of the tip
        tube(side+'Claws','Nail',[p2+(h*d+b*u)*length for h,b in [(21,-2),(37,-2),(59,0),(81,7),(99,18)]],
             [9,10,8,4,1],name+'2',9 if fine else 4,Z)

def teeth():
    for j in (1,-1):
        for i in range(-5,6):
            t=i*.213+.016*j
            c=cos(t)
            p=A([55*sin(t),1507+9*t*t,88+52*c])
            d=A([sin(t),0,c])
            wiggle=sin(i*7.31+2*j)
            tip=-3.2 if abs(i)==3 and j==1 else 2.0+2.7*wiggle+1.9*cos(i*11+j)
            if j<0 and i>2: wiggle=-sin(-i*7.31-2)*.6; tip=2.0-2.7*wiggle+1.9*cos(-i*11-1)+(3 if i==3 else 0)      # his lower left: upright like the other side (they leaned and looked like splinters), one of them shorter
            width=6.35-.4*abs(t)
            path=[p+j*Y*h+d*b+X*(wiggle*k) for h,b,k in [(21+1.4*abs(i) if j>0 else 20-1.9*abs(i),-2,0),(11+3*wiggle,0,.7),(tip,0,2.4)]]; n0=len(vertices)
            tube('Teeth','Ivory',path,[(width,4),(width,4.6),(width*(.51 if tip<0 else .86),2.9)],H,
                 10 if fine else 4,unit(np.cross(Y,d)+d*(.43*wiggle if (i,j) in ((-3,1),(2,1),(-1,-1)) else 0)),'a')
            vertices[n0:]=list(head_warp(A(vertices[n0:])))
def mane():
    def hair(p):
        s=1 if p[0]>=0 else -1
        b=f'Hair{s}_'
        y=p[1]
        if y>1540:
            anchor={H:1}
        elif y>1460:
            anchor=blend(b+'0',H,(y-1460)/80)
        else:
            anchor=blend(b+'1',b+'0',(y-1395)/65) if y>1395 else blend(b+'2',b+'1',(y-1270)/125)
        near_=.85*float(ss(-62,-22,p[2]))*float(ss(1400,1470,y)); anchor={k:w*(1-near_) for k,w in anchor.items()}; anchor[H]=anchor.get(H,0)+near_        # the front edge goes with the head, without a jump beside its neighbours (one edge stretched ten times in Attack)
        limit=np.interp(y,[1290,1390,1480,1550,1650,1720],[108,105,96,74,78,78])
        press=np.clip((-p[2]-limit)/175,0,.62)
        out={k:w*(1-press) for k,w in anchor.items()}|{'HairPress':press}
        low_=float(ss(1580,1510,y)); out['HairPress']+=out.get(H,0)*low_; out[H]=out.get(H,0)*(1-low_); return out        # third review: below the ear HairPress carries the head's share. It moves with the head in every living clip; on the corpse it lets the front edge sink to the floor
    rng=np.random.default_rng(12)
    def noise1(n,k):
        """periodic random curve round a lock, k strands"""
        q=rng.normal(size=k); x=np.arange(n)*k/n; i=x.astype(int); t=x-i; t=t*t*(3-2*t); return q[i%k]*(1-t)+q[(i+1)%k]*t
    from scipy.interpolate import PchipInterpolator
    # The hair as a rounded mass after the sprite's profile: outer line from the hairline over the crown to between the shoulder blades (z,y), half width and how far its sides reach down.
    LINE=A([(133,1654),(130,1685),(117,1717),(82,1739),(32,1749),(-21,1744),(-73,1727),(-114,1694),(-139,1646),(-147,1588),(-144,1530),(-134,1478),(-126,1430),(-124,1385),(-124,1345)],float)
    WIDE=A([12,36,49,56,60,62,64,67,70,73,78,72,64,58,54],float); DEEP=A([5,30,48,57,62,66,73,82,90,96,99,84,52,26,10],float)
    at=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LINE,axis=0),axis=1))]; line=PchipInterpolator(at,LINE); wide=PchipInterpolator(at,WIDE); deep=PchipInterpolator(at,DEEP); end=at[-1]
    from scipy.ndimage import gaussian_filter1d as calm_
    fine_=np.linspace(0,end,int(end)+1); line,wide,deep=[PchipInterpolator(fine_,calm_(g(fine_),9,axis=0,mode='nearest')) for g in (line,wide,deep)]        # no crease where the head ends and the fall begins
    def base(s_,u):
        """point, outward normal, across and along direction on the mass at arc length s_ and place u across (-1..1)"""
        s_=float(s_); q=min(s_,end); o=line(q); t=line(min(q+2,end))-line(max(q-2,0)); t=t/np.linalg.norm(t); o=o+t*(s_-q); th=u*np.radians(97); w,d=float(wide(q)),float(deep(q)); n=A([0,-t[0],t[1]]) if 0 else A([0,t[0],-t[1]]); n=n if n@A([0,o[1]-1590,o[0]+10])>0 else -n
        p_=A([0,o[1],o[0]])+X*w*sin(th)-n*d*(1-cos(th)); nn=unit(X*sin(th)/max(w,1)+n*cos(th)/max(d,1)); ac=unit(X*w*cos(th)-n*d*sin(th)); return p_,nn,ac,A([0,t[1],t[0]])
    # The mass itself: one closed body whose surface is matted hair. Game mesh and bake mesh take the same coarse function; the bake mesh adds the fine strands.
    table=np.random.default_rng(7).normal(size=(97,89))
    def vn(x_,y_):        # smooth random field, about -1.5 to 1.5
        x_,y_=np.broadcast_arrays(np.asarray(x_,float),np.asarray(y_,float)); i_,j_=np.floor(x_).astype(int),np.floor(y_).astype(int); a_,b_=x_-i_,y_-j_; a_=a_*a_*(3-2*a_); b_=b_*b_*(3-2*b_); g_=lambda i,j: table[i%97,j%89]
        return (g_(i_,j_)*(1-a_)+g_(i_+1,j_)*a_)*(1-b_)+(g_(i_,j_+1)*(1-a_)+g_(i_+1,j_+1)*a_)*b_
    TUFTS=[(78,.33,10),(96,-.05,10),(114,.05,-5),(133,.11,9),(152,-.44,9),(152,0,-5),(192,.05,11),(192,.4,7),(232,-.33,8),(232,0,-6),(272,.08,9),(312,-.2,6)]
    def relief(u,s_,fine):
        """tufts that run with the head, waver, split and cross; mm outwards"""
        x_=u*105+16*vn(s_/95,3.3)+9*vn(s_/60+u*2,11.7); front=np.interp(s_,[0,90],[.45,1]); h=5.2*vn(x_/17+20,s_/75)+2.6*vn((x_+.35*s_)/24+40,s_/60+5)
        if fine: h=h+2.0*(abs(vn((x_+.16*s_)/6.5,s_/70+9))-.6)+1.7*(abs(vn((x_-.20*s_)/5+7,s_/55+30))-.6)+.9*vn((x_+.07*s_)/2.4+50,s_/40+60)+.45*vn((x_-.1*s_)/1.3+9,s_/30+13)
        h=h-5*np.exp(-((abs(u)-.62)/.2)**2)*ss(20,60,s_)*ss(330,240,s_)        # the crown is round: no shoulders outside the sprite's outline
        h=h+sum(a_*np.exp(-((s_-c_)/17.)**2-((u-b_)/.10)**2) for c_,b_,a_ in TUFTS)        # tufts that stand off the crown and make its outline uneven
        return h*front*(1-.45*ss(.8,1,abs(u)))
    # The front edge under the ear hangs down in points of uneven length: place along the edge, forward (share of the width), down in mm; his right side, his left side.
    EDGE={-1:([330,352,394,417,440,489,513,540,569,610],[0,-.01,-.02,-.03,-.03,.01,-.03,.01,-.02,0],[0,1,3,9,4,17,-1,17,0,0]),1:([330,352,394,417,440,489,513,540,569,610],[0,-.01,0,-.02,.02,-.03,.01,-.02,.01,0],[0,-2,9,-2,19,-3,13,-2,15,0])}        # second review: two or three thin locks that hang down, other places left and right, no point towards the face
    def edge(u,r_):
        n_=ss(.80,1,abs(u)); a_,b_,c_=EDGE[1 if u>0 else -1]; return u*(1+n_*np.interp(r_,a_,b_)),n_*np.interp(r_,a_,c_)
    sa=at[10]; cols=np.linspace(-1,1,19); jag=A([10,34,0,42,12,46,2,40,-14,36,-8,48,-4,38,12,44,2,36,8]); us=np.linspace(-1,1,181) if fine else cols
    heads=np.linspace(0,sa,150) if fine else np.r_[0,18,46,78,96,114,133,152,192,232,272,312,352,394,417,440,sa]; falls=np.linspace(0,1,95)[1:] if fine else A([.14,.30,.47,.65,.83,1.])
    def mass(us_,heads,falls,detail):
        tip_y=1318+112*abs(us_)**1.4+np.interp(us_,cols,jag); tip_s=np.array([float(np.interp(-y_,-LINE[8:,1],at[8:])) if y_>1345 else end+1345-y_ for y_ in tip_y])
        rings=[]
        for k_,(t,q) in enumerate([(t,0.) for t in heads]+[(sa,q) for q in falls]):
            s_i=t+q*(tip_s-sa); uneven=1+.13*float(vn(t/42+2,1.5)*ss(sa,sa-70,t)*ss(0,60,t)); row=[]
            for u,s_ in zip(us_,s_i):
                u,dn_=edge(u,t+q*170); s_=s_+dn_*(1-q); o,n,_,_=base(s_,u); o0,n0,_,_=base(s_,0); mid_=o0-n0*float(deep(min(s_,end)))*.55
                o=o0+(o-o0)*[1,uneven,uneven]
                row.append(o+n*(float(relief(u,s_,detail))*(1-.7*q**3))+(mid_-o)*[0,.8*q**4,.8*q**4])
            s0_=t+q*(end-62-sa); o0,n0,_,_=base(s0_,0); d_=float(deep(min(s0_,end))); rings.append(row+[o0-n0*d_*np.interp(q,[0,1],[1.25,.9])])
        return A(rings)
    HC=np.r_[0,18,46,78,96,114,133,152,192,232,272,312,352,394,417,440,sa]; FC=A([.14,.30,.47,.65,.83,1.]); coarse=mass(cols,HC,FC,False); where_=np.r_[HC,sa+FC*170]
    # Second review: the front edge lies on the neck and the back instead of hanging in the air beside them.
    import importlib.util
    spec_=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast_=importlib.util.module_from_spec(spec_); spec_.loader.exec_module(fast_)
    cf_=v[f]; near_f=f[(cf_[:,:,1].min(1)>1250)&(cf_[:,:,1].max(1)<1640)&(abs(cf_[:,:,0]).max(1)<175)&(cf_[:,:,2].max(1)<70)]; move=np.zeros_like(coarse)
    for j_ in (0,18):
        e_=coarse[:,j_]; _,h_=fast_.nearest(e_*.001,v*.001,near_f,.2); T_=v[near_f[np.maximum(h_,0)]]; n_=unit(np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])); L_=np.random.default_rng(3).dirichlet([1,1,1],400); near_p=np.stack([(lambda q_: q_[np.linalg.norm(q_-e_[k_],axis=1).argmin()])(L_@T_[k_]) for k_ in range(len(e_))])
        go=near_p+n_*2.-e_; l_=np.linalg.norm(go,axis=1,keepdims=True); go=go*np.minimum(1,60/np.maximum(l_,1e-6))*(ss(372,440,where_)*np.interp(where_,[sa,sa+80,sa+170],[1,1,.75]))[:,None]; go=calm_(go,.7,axis=0,mode='nearest')
        print('mane edge to the skin, mm',l_[13:,0].round().tolist())
        for r_,dz_ in ({12:1,13:4,14:-14,15:-4} if j_==0 else {12:1,13:2,14:-14,15:-11,16:-2}).items(): go[r_,2]+=dz_        # no tooth at the height of the ear: the edge runs down and forward in one line
        for c_,k_ in enumerate((1,.72,.42,.18)): move[:,j_+c_ if j_==0 else j_-c_]+=go*k_
    if fine:
        grid=mass(us,heads,falls,True); at_=np.r_[heads,sa+falls*170]; big=np.stack([[np.interp(at_,where_,move[:,j_,c_]) for j_ in range(19)] for c_ in range(3)],-1); add=np.stack([[np.interp(us,cols,big[:,i_,c_]) for i_ in range(len(at_))] for c_ in range(3)],-1); grid[:,:len(us)]+=add
    else: grid=coarse+move
    m=grid.shape[1]; off=len(vertices); f_=[]
    for i_ in range(len(grid)-1):
        for j_ in range(m):
            l=(j_+1)%m; a1,b1=i_*m,(i_+1)*m; f_+=[(a1+j_,b1+j_,b1+l),(a1+j_,b1+l,a1+l)]
    z_=(len(grid)-1)*m; f_+=[(m-1,j_,j_+1) for j_ in range(m-2)]+[(z_+m-1,z_+j_+1,z_+j_) for j_ in range(m-2)]; f_=A(f_); pts=grid.reshape(-1,3); p0,p1,p2=pts[f_[:len(f_)//2]].transpose(1,0,2)
    if np.sum((p0-[0,1590,-20])*np.cross(p1-p0,p2-p0))<0: f_=f_[:,::-1]
    faces.extend(f_+off); materials.extend(['Crest']*len(f_)); vertices.extend(pts); labels.extend(['Mane']*len(pts)); weights.extend([hair(p_) for p_ in pts])
    def spindle(c,across,out,hw,ht,s0=0):
        """a lock that is a point at both ends; section: broad side on the head, ridge outwards"""
        c=A(c,float); hw=A(hw,float); ht=A(ht,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        if fine:
            q=np.linspace(0,t[-1],max(16,int(t[-1]/6))); f_=lambda a_: PchipInterpolator(t,a_)(q); c,across,out,hw,ht=f_(c),unit(f_(across)),unit(f_(out)),f_(hw),f_(ht); m=48; a_=circ(m); st=3; keys=[np.stack([noise1(m,k) for _ in range(st)]) for k in (8,17,30)]; pos=np.linspace(0,st-1,len(q)); lo=np.minimum(pos.astype(int),st-2); fr=pos-lo; rid=sum(z_*(key[lo]*(1-fr)[:,None]+key[lo+1]*fr[:,None]) for z_,key in zip((.16,.11,.06),keys))
            prof=np.where(np.sin(a_)>0,np.sin(a_)*1.0,np.sin(a_)*.45); grid=c[:,None]+across[:,None]*(hw[:,None]*np.cos(a_)*(1+rid))[...,None]+out[:,None]*(ht[:,None]*prof*(1+1.6*rid))[...,None]; m=len(a_)
        else:
            sec=[(1,-.25),(0,1.05),(-1,-.25)]; m=3; grid=A([[c_+ac*w_*x_+o_*h_*y_ for x_,y_ in sec] for c_,ac,o_,w_,h_ in zip(c,across,out,hw,ht)])
        inner=grid[1:-1].reshape(-1,3); pts=np.vstack([c[:1],inner,c[-1:]]); off=len(vertices); k=len(grid)-2; f_=[]; last=len(pts)-1
        for j in range(m):
            l=(j+1)%m; f_.append((0,1+j,1+l)); f_.append((last,1+(k-1)*m+l,1+(k-1)*m+j))
            for i in range(k-1): a1,b1=1+i*m,1+(i+1)*m; f_+=[(a1+j,b1+j,b1+l),(a1+j,b1+l,a1+l)]
        f_=A(f_); p0,p1,p2=pts[f_].transpose(1,0,2)
        if np.sum((p0-pts.mean(0))*np.cross(p1-p0,p2-p0))<0: f_=f_[:,::-1]
        faces.extend(f_+off); materials.extend(['Crest']*len(f_)); vertices.extend(pts); labels.extend(['Mane']*len(pts)); weights.extend([hair(p_) for p_ in pts])
    def lock(s0,u0,L,w,th,lift,du=0.,k=2,sink=5,wave=0.):
        """from inside the mass at s0 along the head; its point stands off by lift"""
        tt={2:[0,.34,.70,1],3:[0,.22,.52,.80,1],4:[0,.16,.40,.65,.86,1]}[k]; prof={2:[0,1,.72,0],3:[0,.80,1,.62,0],4:[0,.75,1,.84,.46,0]}[k]; rise={2:[-sink,0,lift*.45,lift],3:[-sink,-1,lift*.25,lift*.6,lift],4:[-sink,-1,lift*.3,lift*.6,lift*.85,lift]}[k]
        c=[];ac=[];o=[]
        for t,r in zip(tt,rise):
            p_,n,a_,_=base(s0+L*t,np.clip(u0+du*t+wave*sin(3.1*t+1),-1.05,1.05)); c.append(p_+n*r); ac.append(a_); o.append(n)
        spindle(c,A(ac),A(o),A(prof)*w,A(prof)*th)
    # Three flat locks at the hairline, clear of the mass.
    for s0,u,L,w,du in [(3,-.42,104,9,.10),(2,.10,122,8,-.10),(5,.55,96,10,-.14)]:
        q=rng.normal(size=6); lock(s0,u,L,w,4.2,3.5+1.5*abs(q[5]),du,3,1.4,.04*q[1])

def covered():
    """Skin that no pose shows: the forearm deep inside its cuff and the scalp well under the hair. The game mesh does without it."""
    c=v[f]; gone=np.zeros(len(f),bool)
    for s_,k in SIDES:
        e,w=joints['B_'+s_+'_Forearm'],joints['B_'+s_+'_Hand']; t=(c-e)@(w-e)/((w-e)@(w-e)); d=np.linalg.norm(c-e-t[...,None]*(w-e),axis=2); gone|=((t>.22)&(t<.94)&(d<64)).all(1)
    LINE=A([(136,1682),(117,1713),(82,1734),(32,1744),(-20,1739),(-64,1720),(-99,1686),(-121,1641),(-130,1586)],float); q=suit.smooth(LINE,8); t=unit(np.gradient(q,axis=0)); n=np.stack([t[:,1],-t[:,0]],1)*-1
    p_=c.reshape(-1,3); i=((p_[:,None,[2,1]]-q[None])**2).sum(2).argmin(1); dep=-((p_[:,[2,1]]-q[i])*n[i]).sum(1); 
    if np.median(dep)<0: dep=-dep
    gone|=((dep>9)&(dep<70)&(abs(p_[:,0])<np.where(p_[:,2]>60,38,44))&((p_[:,1]>1662)|((p_[:,2]<-20)&(p_[:,1]>1575)))).reshape(-1,3).all(1); return gone
hems()
outfit()
for side,s in SIDES:gear(side,s)
teeth()
mane()
verts=A(vertices)
if not fine:
    gone=covered(); print('covered faces',gone.sum()); f=f[~gone]; mats=mats[~gone]
tri=np.vstack([f,A(faces)])
if not fine:        # the band keeps the diagonals of the painted model, or its UV layout does not fit any more
    hz=np.load(W/'hem_faces.npz'); own_=np.flatnonzero(A(labels)[tri[:,0]]=='Hem'); assert len(own_)==len(hz['tri']) and A(labels).tolist().index('Hem')==hz['first'] and (np.sort(np.unique(tri[own_]))==np.unique(hz['tri'])).all(); tri[own_]=hz['tri']; faces[own_[0]-len(f):own_[-1]+1-len(f)]=hz['tri'].tolist()
materials=list(mats)+materials
if not fine and (W/'frozen.npz').exists():        # third review: laces and bracers moved a little; the other diagonal of a four-sided patch would not fit the UV layout, so the painted one stays
    old=np.load(W/'frozen.npz')['tri']; q_=np.flatnonzero((tri!=old).any(1)) if len(old)==len(tri) else A([],int)
    for k_ in q_:
        same=[set(np.r_[tri[i_],tri[i_+1]])==set(np.r_[old[i_],old[i_+1]]) and len(set(np.r_[old[i_],old[i_+1]]))==4 for i_ in (k_-1,k_)]; assert any(same),(k_,tri[k_],old[k_])
    if len(q_): print('diagonals kept as painted',len(q_)//2,sorted(set(A(labels)[old[q_,0]]))); tri[q_]=old[q_]
extra=np.zeros((len(weights),len(names)))
for i,row in enumerate(weights):
    for k,value in row.items(): extra[i,names.index(k)]=value
skin=top4(extra)
for s_,k in SIDES:        # the toes stay on the floor while the heel comes up (they had no weight at all, so the foot was one stiff board)
    i,j=names.index('B_'+s_+'_Foot'),names.index('B_'+s_+'_Toe0'); w_=ss(78,122,verts[:,2])*(verts[:,1]<115)*skin[:,i]; skin[:,i]-=w_; skin[:,j]+=w_
# Humeral rotation starts outside the collarbone. The transfer applies to both leather and skin.
for s,sign in SIDES:
    shoulder=names.index('B_'+s+'_UpperArm')
    transfer=skin[:,shoulder]*np.clip((202-abs(verts[:,0]))/50,0,1)*np.clip((verts[:,1]-1280)/78,0,1)
    skin[:,shoulder]-=transfer
    skin[:,names.index('B_'+s+'_Clavicle')]+=transfer
if not fine:        # third review: the skin went through itself in the inner elbow. The bend has its own field: a wide change of weight that begins well up the arm on the fold side, so that the skin neither folds through itself nor buries the rim of the bracer. Found by a search over every clip with both conditions and with the outline and thickness of the elbow (work/claude/elb9.py right, elb8L.py left). Skin only.
    for s,(A0_,B0_,A1_,B1_,off_,tilt_,A2_,B2_) in dict(R=(98.128,110.,1.919,.668,-7.182,-.3,1.167,1.259),L=(91.045,72.995,1.181,.546,-10.717,.429,.545,.941)).items():
        E_,S_,H_=(joints['B_'+s+'_'+n_] for n_ in ('Forearm','UpperArm','Hand')); a_1,b_1=unit(S_-E_),unit(H_-E_); m_1,n_1=unit(b_1-a_1),unit(a_1+b_1); q=verts-E_; h_1=q@n_1; c_1=q@m_1-tilt_*(q@np.cross(m_1,n_1)); hi_,lo_=np.clip(h_1,0,60),np.clip(-h_1,0,60)
        i,j=names.index('B_'+s+'_UpperArm'),names.index('B_'+s+'_Forearm'); both=skin[:,i]+skin[:,j]; far_=np.linalg.norm(q,axis=1); k_=(np.arange(len(verts))<NSKIN)&(far_<170)&(abs(verts[:,0])>200)&(verts[:,0]*E_[0]>0)&(both>.3); fade=np.clip((170-far_)/50,0,1)
        c0_=off_-A0_-A1_*hi_-A2_*lo_; t_=np.clip((c_1-c0_)/np.maximum(12,off_+B0_+B1_*hi_+B2_*lo_-c0_),0,1); w_=t_*t_*(3-2*t_)*both; w_=skin[:,j]*(1-fade)+w_*fade; skin[k_,j]=w_[k_]; skin[k_,i]=(both-w_)[k_]
skin=top4(skin)
normals=vnormals(verts,tri)
assert len(skin)==len(verts) and np.allclose(skin.sum(1),1) and len(names)<=110
if fine:
    # One more level on the body (about 1.5 mm between points), then seams, puckers, creases and the ring strip on the leather, veins on the skin.
    def subdivide(v,f,*attr):
        e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel().reshape(3,-1)+len(v); a,b,c=f.T; ab,bc,ca=inv
        return (np.vstack([v,v[u].mean(1)]),np.vstack([np.c_[a,ab,ca],np.c_[ab,b,bc],np.c_[ca,bc,c],np.c_[ab,bc,ca]]),*[np.concatenate([q,q[u].mean(1)]) for q in attr])
    body=len(f); lea=np.full(NSKIN,150.); lea[:NV]=field; lea[NV:]=0
    # Leather value of a cut face: the side it belongs to, so that no relief leaks over the edge.
    P1,F1,lea=subdivide(verts[:NSKIN],f,lea); M1=np.tile(mats,4); lab1=A(labels)[:NSKIN]
    # The dense surface has steps where Astra's strokes cross the 3 mm grid on the upper arm: even them out before the veins go on.
    arm1=np.flatnonzero((abs(P1[:,0])>150)&(P1[:,1]>1060)&(P1[:,1]<1440)); e1=np.vstack([F1[:,[0,1]],F1[:,[1,2]],F1[:,[2,0]]]); e1=np.vstack([e1,e1[:,::-1]]); num=np.maximum(1,np.bincount(e1[:,0],minlength=len(P1)))
    for _ in range(14):
        mean=np.stack([np.bincount(e1[:,0],P1[e1[:,1],c],len(P1)) for c in range(3)],1)/num[:,None]; P1[arm1]+=.55*(mean[arm1]-P1[arm1])
    N1=vnormals(P1,F1); mask=suit.ss(-1,-9,lea); on=np.flatnonzero(mask>0); h=np.zeros(len(P1)); h[on]=suit.fine(P1[on],N1[on],mask[on])
    bare=np.flatnonzero((lea>2)&(P1[:,1]<1440)); h[bare]+=suit.veins(P1[bare],N1[bare],joints)*suit.ss(2,9,lea[bare])
    P1=P1+N1*h[:,None]; P1[:,1]=np.maximum(0,P1[:,1])
    gearv=verts[NSKIN:]; gearf=tri[body:]-NSKIN+len(P1); gearl=A(labels)[NSKIN:]
    region=np.where(M1=='Leather','Leather','Skin')
    DENSE=dict(v=np.vstack([P1,gearv]).astype('f4')*.001,f=np.vstack([F1,gearf]).astype('i4'),mat=np.concatenate([M1,A(materials)[body:]]),
               kind=np.concatenate([region,gearl[gearf[:,0]-len(P1)]]))
if __name__=='__main__':
    totals=Counter(A(labels)[tri[:,0]])
    print('fine' if fine else 'game','triangles',len(tri),'body',len(f),'joints',len(names),dict(totals))
    if fine: np.savez(W/'detail_surface.npz',**DENSE); print('bake mesh',len(DENSE['v']),'points',len(DENSE['f']),'triangles')
    else: np.save(W/'normals.npy',normals.astype('f4')); (OUT/'parts.tsv').write_text('Part\tTriangles\n'+''.join(f'{k}\t{v}\n' for k,v in totals.items()))
if not fine and len(tri)>12000: print('OVER THE CEILING',len(tri))
