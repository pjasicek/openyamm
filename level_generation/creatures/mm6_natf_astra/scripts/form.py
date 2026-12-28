"""LOD0 clay in metres, Blender basis. Keep each closed component in its own material group."""
import skel
from geo import *
X,Y,Z=np.eye(3)
J,joints=skel.body()
pos={n:a for n,p,a,r,d in joints}
axes={n:r for n,p,a,r,d in joints}
low=Mesh.load(P/'work/skin_low.npz')          # skin_low.py: the sculpted body and face, reduced
V,F,_=low.p['Skin']
from anatomy import lid_move
V=np.asarray(V,float); V=V+lid_move(V)
F=np.asarray(F)
from anatomy import rib_fit,lengthen,unlengthen
from plumes import vane,tuft,lock
SEC={}; AT={}
T=Tree(V,F)
m=Mesh()
bronze=(.78,.57,.23)
bone=(.88,.813,.71)
jade=(.45,.49,.185)
lime=(.635,.64,.26)
bark=(.28,.19,.125)
plume=(.735,.687,.619)
hair=(.222,.135,.117)
m.add('Skin',V,F,(.578,.353,.229))
def put(n,c,v,f,mesh=m):
    f=tri(f)
    if n in mesh.p:
        a,b,_=mesh.p[n]
        v,f=np.vstack((a,v)),np.vstack((b,len(a)+f))
    mesh.add(n,v,f,c)
def solid(n,c,rows,mesh=m,ring=False):
    v,f=grid(rows,close_v=ring,cap0=not ring,cap1=not ring)
    put(n,c,v,outward(v,f),mesh)
def cord(n,c,path,r=.008,steps=4,up=Z,loop=False,mesh=m):
    put(n,c,*tube(path,r,S=steps,up=up,closed=loop),mesh)
def ang(n): return np.arange(n)*np.pi*2/n
def oval(o,a,b,n=14):
    return o+np.outer(np.cos(ang(n)),a)+np.outer(np.sin(ang(n)),b)
def patch(n,c,front,delta,mesh=m):
    # A sheet with an actual turned edge and a closed underside.
    v,f=grid(front,False)
    k=len(v)
    r,t=np.asarray(front).shape[:2]
    h=np.arange(k).reshape(r,t)
    e=np.r_[h[0,:-1],h[:-1,-1],h[-1,:0:-1],h[:0:-1,0]]
    # Both faces split along the same diagonal, or they cross when the cloth bends.
    faces=f+[[i+k for i in [q[0]]+q[:0:-1]] for q in f]+[[j,i,i+k,j+k] for i,j in zip(e,np.roll(e,-1))]
    a=np.vstack([v,v+np.asarray(delta).reshape(-1,3)])
    put(n,c,a,outward(a,faces),mesh)
def front(x,z):
    a=np.stack(np.broadcast_arrays(x,-.35,z),axis=-1)
    d=T.ray(a.reshape(-1,3),Y)[0]
    assert np.isfinite(d).all(),a.reshape(-1,3)[~np.isfinite(d)]
    return a+d.reshape(a.shape[:-1]+(1,))*Y
for k in 'LR':
    for n in ('Pupil','Iris','Eye'):
        v,f,c=low.p[n+'.'+k]
        put(n+'.'+k,c,v,f)
rng=np.random.default_rng(42)
def feather(n,c,piece):
    """Adds a vane or a tuft and remembers which points form one cross section."""
    v,f,sec,at=piece
    AT.setdefault(n,[]).append(at)
    old=SEC.setdefault(n,[])
    first=max((q.max() for q in old),default=-1)+1
    old.append(sec+first)
    put(n,c,v,f)
def wrapcord(n,c,path,normal,r,loop=False,mesh=None,deep=.55,q=None):
    """A round cord lying on the body: only the half that shows, its two edges sunk into what it lies on."""
    p=np.asarray(path,float)
    N=un(np.asarray(normal,float))
    g=un(np.roll(p,-1,0)-np.roll(p,1,0)) if loop else un(np.gradient(p,axis=0))
    N=un(N-g*(N*g).sum(1)[:,None])
    S=np.cross(g,N)
    q=q or [(-1,-deep),(-.62,.62),(.62,.62),(1,-deep)]; k_=len(q)
    rows=np.stack([p+S*r*a+N*r*b for a,b in q],1)
    v,f=grid(rows,close_u=False,close_v=loop)
    t=tri(f)
    a=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    own=np.repeat(N,k_,0)[t[:,0]]
    if (a*own).sum()<0: t=t[:,::-1]
    if not loop:
        assert k_==4
        e=len(v)-4
        for k0,want in ((0,-g[0]),(e,g[-1])):
            for x_ in ([k0,k0+1,k0+2],[k0,k0+2,k0+3]):
                if np.cross(v[x_[1]]-v[x_[0]],v[x_[2]]-v[x_[0]])@want<0: x_=x_[::-1]
                t=np.vstack([t,[x_]])
    put(n,c,v,t,mesh or m)
def clear(p,gap,tree=None):
    """Points brought to at least this distance outside the skin."""
    tree=tree or T
    d,_,q,_,nr=tree.near(p)
    s_=((p-q)*nr).sum(1)
    side=np.where(s_<0,-d,d)
    return p+nr*np.maximum(np.asarray(gap)-side,0)[:,None]
# --- hair: a thick bob, flat on top, straight down past the jaw, widest at the jaw, full at the nape
HZ=[1.470,1.485,1.505,1.531,1.571,1.610,1.639,1.665,1.690,1.712,1.728,1.737]
HX=[.092,.119,.1385,.1465,.1455,.1395,.1315,.1215,.1075,.0895,.0660,.0]
HB=[.066,.088,.108,.1220,.1285,.1295,.1265,.1175,.1035,.0835,.0590,.0]
HF=[.112,.126,.134,.140,.144,.146,.1435,.137,.124,.104,.077,.0]           # in front, above the band; the sides end at the cheek
CY=-.012
skull=Tree(V,F)
def hairpoint(phi,z,grow=0.):
    """outer surface of the hair at an angle from the front and a height"""
    u,d=np.sin(phi),np.cos(phi)
    x=np.interp(z,HZ,HX)+grow
    y=np.where(d>0,np.interp(z,HZ,HF)+CY*1.,np.interp(z,HZ,HB)-CY)+grow
    p=np.stack(np.broadcast_arrays(x*np.sign(u)*np.abs(u)**.90,CY-np.sign(d)*y*np.abs(d)**.90,z),-1)
    return p
# One solid mass of soft clumps of very different size, the face cut out of it, then reduced: the clumps
# also turn round the edge at temple and cheek, and the outline has no regular teeth.
rngk=np.random.default_rng(31)
h_=.0036; lo_=np.array([-.172,-.182,1.452]); num=np.array([97,99,88])
G_=np.stack(np.meshgrid(*[np.arange(k_) for k_ in num],indexing='ij'),-1)*h_+lo_
def ring_at(q,lift_=0.):
    phi=np.arctan2(q[...,0],-(q[...,1]-CY))
    r0=np.hypot(q[...,0],q[...,1]-CY)
    k_=hairpoint(phi,np.clip(q[...,2]-lift_,1.470,1.7369))
    return phi,r0,np.hypot(k_[...,0],k_[...,1]-CY)
def inside_hair(q,grow):
    """how far a point lies outside the smooth bob (minus: inside)"""
    phi,r0,r1=ring_at(q,grow)
    slope=1-.55*ss(1.665,1.715,q[...,2])                                 # the flat crown: a sideways distance is too long there
    return np.maximum((r0-r1-grow)*slope,1.476+.0045*np.sin(3*phi+.7)+.0035*np.sin(7*phi+2.)-q[...,2])
def face_cut(q):
    """> 0 in front of the hair line: the whole forehead below the band's upper edge, behind the temples, behind the cheek"""
    y_=np.interp(q[...,2],[1.46,1.485,1.51,1.54,1.575,1.605,1.630,1.648],[-.034,-.040,-.046,-.053,-.062,-.073,-.090,-.112])
    y_=y_+.018*ss(.095,.135,np.abs(q[...,0]))+.007*ss(.100,.078,np.abs(q[...,0]))*ss(1.62,1.59,q[...,2])      # rounded: it falls back outside and curls in to the cheek
    return np.minimum(y_-q[...,1],1.6455-q[...,2]+.05*np.abs(q[...,0]))
def blend_max(a_,b_,k_):
    w_=np.clip(.5+.5*(a_-b_)/k_,0,1)
    return b_+(a_-b_)*w_+k_*w_*(1-w_)
body_=inside_hair(G_,-.0085)
body_=blend_max(body_,face_cut(G_),.016)
v0,f0=nets(body_,lo_,h_)
ar=np.linalg.norm(np.cross(v0[f0[:,1]]-v0[f0[:,0]],v0[f0[:,2]]-v0[f0[:,0]]),axis=1)
nn=np.cross(v0[f0[:,1]]-v0[f0[:,0]],v0[f0[:,2]]-v0[f0[:,0]])/np.maximum(ar,1e-12)[:,None]
kept,reach=[],[]
for k_ in rngk.choice(len(f0),1500,p=ar/ar.sum()):                        # large and small clumps, none on top of another
    q=v0[f0[k_]].mean(0); r_=float(rngk.choice([.024,.033,.045],p=[.30,.40,.30]))*rngk.uniform(.9,1.12)
    if q[2]<1.490: r_=min(r_,.028)
    if all(np.linalg.norm(q-p_)>.70*(r_+o_) for p_,o_ in zip(kept,reach)):
        kept.append(q-nn[k_]*(r_-rngk.uniform(.0045,.0085))); reach.append(r_)      # low, broad swellings: the outline stays a round soft mass
field=body_
for q,r_ in zip(kept,reach):
    d_=np.linalg.norm((G_-q)*[1,1,.92],axis=-1)-r_
    w_=np.clip(.5+.5*(field-d_)/.010,0,1)
    field=field*(1-w_)+d_*w_-.010*w_*(1-w_)
# nothing grows over the face, and the mass stays inside the outline of the original
field=blend_max(field,face_cut(G_)-.0075,.004)
field=np.maximum(field,inside_hair(G_,.0075))
top_=G_[...,2]+1.6*(G_[...,0]**2+(G_[...,1]-.004)**2)          # a round crown at the height it always had
field=blend_max(field,top_-1.7332,.006)
# Curls of very different size break the front edge: they fall over the upper edge of the headband and over the temples.
rngf=np.random.default_rng(5); curls=[]
def edge_curl(o_,dir_,r_,out_):
    d_=skull.ray(np.array(o_,float)[None],un(np.array(dir_,float))[None])[0][0]
    curls.append((np.array(o_)+un(np.array(dir_,float))*(d_+out_),r_))
phi_=-64.
while phi_<64:
    r_=float(rngf.choice([.0095,.0135,.0185],p=[.36,.38,.26]))*rngf.uniform(.92,1.1)
    phi_+=np.degrees(r_/.105)*rngf.uniform(.75,1.0)
    c_=np.radians(phi_); drop=rngf.uniform(-.25,.75)*r_
    edge_curl([0,-.030,np.interp(abs(phi_),[0,22,43,61],[1.6505,1.646,1.634,1.621])+drop],[np.sin(c_),-np.cos(c_),0],r_,.0045+.20*r_)
    phi_+=np.degrees(r_/.105)*rngf.uniform(.75,1.0)
for s_ in (-1,1):
    z_=1.632
    while z_>1.594:                                             # only at the temple under the band: further down they hung beside the cheek like beads
        r_=float(rngf.choice([.0095,.0125]))*rngf.uniform(.92,1.1); z_-=r_*rngf.uniform(.7,.95)
        y_=np.interp(z_,[1.46,1.485,1.51,1.54,1.575,1.605,1.630,1.648],[-.034,-.040,-.046,-.053,-.062,-.073,-.090,-.112])
        edge_curl([0,y_-rngf.uniform(-.002,.95*r_),z_],[s_,0,0],r_,.22*r_)
        z_-=r_*rngf.uniform(.7,.95)
for q,r_ in curls:
    d_=np.linalg.norm(G_-q,axis=-1)-r_
    w_=np.clip(.5+.5*(field-d_)/.0035,0,1)
    field=field*(1-w_)+d_*w_-.0035*w_*(1-w_)
print('curls on the front edge',len(curls))
dv,df=nets(field,lo_,h_)
dv=smooth(dv,edges(df),3,.5)
print('hair clumps',len(kept),'fine',len(df))
np.savez(P/'work/_hair.npz',v=dv,f=df,n=1400)
import subprocess
VP=P.parent/'claude_shared/meshlab_venv/bin/python'
subprocess.run([str(VP),str(P/'scripts/reduce_hair.py'),str(P/'work/_hair.npz')],check=True)
R_=np.load(P/'work/_hair.npz')
hv=R_['rv']; hf=np.asarray(outward(hv,R_['rf'].astype(int)))
# what lies inside the head or the neck is taken out
d_,_,q_,_,nr_=skull.near(hv)
deep=((hv-q_)*nr_).sum(1)
hf=hf[~(deep[hf]<-.0030).all(1)]
use=np.unique(hf); new=np.zeros(len(hv),int); new[use]=np.arange(len(use)); hv=hv[use]; hf=new[hf]
print('hair',len(hf))
put('Hair',hair,hv,hf)
H_=Tree(*m.p['Hair'][:2])
# --- headband: a flat ribbon lying on the brow, right round the head under the hair
deg=np.array([0,11,22,33,43,52,61,74,100,130,155.])
bphi=np.radians(np.r_[deg,180,360-deg[1:][::-1]])
bd=np.abs((np.degrees(bphi)+180)%360-180)
low_=np.interp(bd,[0,22,43,61,100,180],[1.6195,1.6150,1.6030,1.5900,1.5850,1.5750])
def brow(z,off):
    o=np.c_[0*bphi+1e-4,0*bphi-.030,z]
    r=np.c_[np.sin(bphi),-np.cos(bphi),0*bphi]
    d=T.ray(o,r)[0]
    ear=(bd>66)&(bd<125)
    d=np.where(ear,np.minimum(d,.080),d)
    return o+r*(d+off)[:,None]
band=[brow(low_-.0005,-.0015),brow(low_,.0042),brow(low_+.0310,.0040),brow(low_+.0320,-.0015)]
v,f=grid(band)
put('Band',lime,v,outward(v,f))
# --- a broad flat torc of hammered metal lying on collar bones and shoulders
a=ang(20)
q=np.c_[np.sin(a),-np.cos(a),0*a]
cx,cy=np.sin(a),-np.cos(a)
zs=np.arange(1.470,1.250,-.001)
az=np.degrees(a); az=np.abs((az+180)%360-180)
zin=np.interp(az,[0,45,90,135,180],[1.4080,1.4180,1.4330,1.4380,1.4400])
wide=np.interp(az,[0,45,90,135,180],[.047,.050,.056,.050,.046])
pi_,pm_,po_=[],[],[]
for k in range(len(a)):
    d_=T.ray(np.c_[0*zs,0*zs-.018,zs],np.tile(q[k],(len(zs),1)))[0]
    d_=np.maximum.accumulate(np.minimum(np.nan_to_num(d_,posinf=.2),.150)*(zs<zin[k])+.03)-.03
    prof=np.c_[d_,zs][zs<=zin[k]]
    l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]
    at=lambda w:np.array([np.interp(w,l_,prof[:,0]),np.interp(w,l_,prof[:,1])])
    pi_.append(at(0)); pm_.append(at(wide[k]*.5)); po_.append(at(wide[k]))
pi_,pm_,po_=(np.array(o_) for o_ in (pi_,pm_,po_))
def even(o_):
    for _ in range(4): o_=.25*np.roll(o_,1,0)+.5*o_+.25*np.roll(o_,-1,0)
    return o_
pi_,pm_,po_=even(pi_),even(pm_),even(po_)
W_=lambda rz,dr,dz:np.c_[q[:,0]*(rz[:,0]+dr),-.018+q[:,1]*(rz[:,0]+dr),rz[:,1]+dz]
nrm=un(np.c_[-(po_-pi_)[:,1],(po_-pi_)[:,0]])                 # outward in the plane of each section
off=lambda rz,h,t=0:W_(rz+nrm*h+un(po_-pi_)*t,0,0)
base=[clear(off(pi_,.0045),.0045),clear(off(pm_,.0070),.0070),clear(off(po_,.0045),.0045)]
n_out=np.c_[q[:,0]*nrm[:,0],q[:,1]*nrm[:,0],nrm[:,1]]
t_out=un(base[2]-base[0])
rows=[base[0]-n_out*.014,base[0]-t_out*.0015,base[0]+n_out*.0030+t_out*.0020,base[1]+n_out*.0012,base[2]+n_out*.0026-t_out*.0030,base[2]+t_out*.0012,base[2]-n_out*.014]
v,f=grid(rows)
collar_out=base[2]
put('Collar',bronze,v,outward(v,f))
# One formed shell. The centre tapers vertically and returns to a short valley.
u=np.array([-1,-.926,-.777,-.588,-.37,-.15,-.044,0,.044,.15,.37,.588,.777,.926,1])
rows=[]
for t in [-1,-.81,-.43,0,.43,.81,1]:
    x=.166*u*(1-.114*t**4)
    notch=np.exp(-(u/.28)**2)
    z=1.222+.009*u*u+t*(.083-.022*u**6-.037*notch)
    y=-.199+.078*(x/.166)**4+(.038-.019*u**2)*t*t+.004*t+.014*np.exp(-(u/.28)**2)
    y+=.010*np.exp(-(u/.037)**2)*(1-.7*t*t)
    rows.append(np.c_[x*(1-.02*u*u),y,z])
rows=np.array(rows)
skin_=front(rows[...,0]*.985,rows[...,2])[...,1]
tt=np.array([-1,-.81,-.43,0,.43,.81,1])[:,None]
edge_=ss(1.,.50,np.maximum(np.abs(np.broadcast_to(u,skin_.shape)),np.abs(tt)*.94))      # 0 at the rim, 1 on the cup
print('breast piece off the ribs at the rim before, mm',np.round((skin_-rows[...,1])[edge_<.02]*1e3).astype(int).tolist())
lie=np.minimum(skin_,-.045)-np.where(rows[...,2]>1.250,.0095,.0175)
for c_ in (0,1,-2,-1): lie[:,c_]=np.polyval(np.polyfit(tt[:,0],lie[:,c_],2),tt[:,0])
rows[...,1]=np.minimum(rows[...,1]*edge_+lie*(1-edge_),lie)
for _ in range(1): rows[1:-1,1:-1,1]=.6*rows[1:-1,1:-1,1]+.1*(rows[2:,1:-1,1]+rows[:-2,1:-1,1]+rows[1:-1,2:,1]+rows[1:-1,:-2,1])
v,f=grid(rows,False)
h=np.arange(len(v)).reshape(len(rows),-1)
edge=np.r_[h[0,:-1],h[:-1,-1],h[-1,:0:-1],h[:0:-1,0]]
lip=v[edge]
# Return into the ribcage behind the rim, then close across the inside.
inner=len(v)+np.arange(len(edge))
v=np.vstack([v,lip*[.95,1,1]+.030*Y])
for j,(a,b) in enumerate(zip(edge,inner)):
    f.append([edge[j-1],inner[j-1],b,a])
put('Plate',jade,v,outward(v,f))
cord('Rim',lime,lip-.004*Y,.006,3,Y,True)
# --- bone rods hanging from the torc in a dense fringe over the breast piece
# They are laid out on the finished figure, after lengthen(), so that they rest on the raised breast piece.
_v,_f=[],[]
for n_ in ('Skin','Plate','Rim','Collar'):
    a_,b_,_=m.tris([n_])
    _f.append(b_+sum(map(len,_v)))
    _v.append(lengthen(a_.copy(),n_))
chest=Tree(np.vstack(_v),np.vstack(_f))
hang=lengthen(collar_out.copy(),'Collar')
def lay(p,off):
    """points in front of the chest, resting on what lies there"""
    d=chest.ray(np.c_[p[:,0],0*p[:,0]-.45,p[:,2]],Y)[0]-.45
    return np.c_[p[:,0],np.minimum(p[:,1],d-off) if p.shape[1]>2 else d-off,p[:,2]]
front_=np.argsort(collar_out[:,0])
front_=front_[collar_out[front_,1]<-.03]
rngn=np.random.default_rng(7)
# Strung end to end: each short rod lies on the body, so the string follows the bust.
for row,(count,span,l0,l1,down) in enumerate([(19,.080,.024,.027,.004),(17,.072,.020,.028,.027),(10,.038,.020,.027,.051)]):
    for i in range(count):
        x=span*(2*(i+.5)/count-1)+rngn.uniform(-.0012,.0012)
        zt=np.interp(x,hang[front_,0],hang[front_,2])-down
        l=l0+(l1-l0)*(1-(x/span)**2)+rngn.uniform(-.003,.003)
        z_=np.array([zt,zt-l*.55,zt-l])
        x_=x*np.array([1,1.0,1.0])+np.array([0,.0006,.001])*rngn.normal(0,1.2)
        p=lay(np.c_[x_,0*x_,z_],.0036)
        u_=np.linspace(0,1,7)[:,None]
        q_=p[0]+u_*(p[2]-p[0])
        p[:,1]-=max(0,(q_[:,1]-lay(q_,.0032)[:,1]).max())      # clear of the rim along its whole length
        r=rngn.uniform(.0025,.0033)
        v,f=tube(p[[0,2]],r,S=3,up=X,caps=False)
        e=len(v)-3
        put('Necklace',bone,unlengthen(v),outward(v,[list(k) for k in f]+[[e,e+1,e+2],[2,1,0]]))
# The rear band encircles the ribcage under the plate: one hide strip, its two edges turned down onto the skin.
# It is closed all round: under the armpit it is as high as in front and behind.
a=ang(18)
ray=np.c_[np.sin(a),-np.cos(a),a*0]
belt=[]
for z,off_ in [(1.142,-.006),(1.140,.012),(1.194,.012),(1.240,.012),(1.238,-.006)]:
    origin=np.tile([0.,-.042,z],(len(a),1))
    belt.append(origin+ray*(T.ray(origin,ray)[0]+(off_-.006*np.sin(a)**6 if off_>0 else off_-.010*np.sin(a)**6)-.024*ss(.41,.70,np.cos(a)))[:,None])
v,f=grid(belt)
put('Plate.Back',(.24,.23,.123),v,outward(v,f))
# Compress the skin under the band at the soft back of each armpit, then hold it inside the band all round.
rib_fit(V)
phi_=np.arctan2(V[:,0],-(V[:,1]+.042))%(2*np.pi)
for k in np.flatnonzero((V[:,2]>1.125)&(V[:,2]<1.262)&(np.abs(V[:,0])>.07)):
    ring_=np.stack([belt[q][:,:2] for q in (1,2,3)])+[0,.042]
    rr=np.hypot(ring_[...,0],ring_[...,1]); own=np.array([np.interp(phi_[k],np.r_[a,2*np.pi],np.r_[r_,r_[0]]) for r_ in rr]); lim=np.interp(V[k,2],[1.140,1.194,1.240],own)-.0045
    now=np.hypot(V[k,0],V[k,1]+.042)
    if lim<now<lim+.020: V[k,:2]=[V[k,0]*lim/now,(V[k,1]+.042)*lim/now-.042]
# Belts. Ankle cords and loops on the outside of the right thigh.
for j in range(4):
    a=ang(14)
    a=a-.17*np.sin(2*a)*-1
    z=.984+.0245*j-.009*np.cos(a)
    o=np.c_[0*a+1e-4,0*a-.030,z]
    ray=np.c_[np.sin(a),-np.cos(a),0*a]
    d=T.ray(o,ray)[0]
    d=np.maximum(d,.25*np.roll(d,1)+.5*d+.25*np.roll(d,-1))
    wrapcord('Waist',lime,o+ray*(d+.0046)[:,None],ray,.0118,True,deep=1.05)
for j in range(3):
    for k,s in [('L',1),('R',-1)]:
        q=ang(10)
        near=V[(np.abs(V[:,2]-(.111+.016*j))<.012)&(s*V[:,0]>0)]
        o=np.tile([(near[:,0].min()+near[:,0].max())/2,(near[:,1].min()+near[:,1].max())/2,.111+.016*j],(10,1))
        ray=np.c_[np.sin(q),-np.cos(q),0*q]
        d=T.ray(o,ray)[0]
        d=np.maximum(d,.25*np.roll(d,1)+.5*d+.25*np.roll(d,-1))
        wrapcord('Legging.'+k,lime,o+ray*(d+.0020)[:,None],ray,.0085,True,q=[(-1,-1.1),(0,.80),(1,-1.1)])
def thigh(s,a,z,ease):
    # Project bindings onto the outer surface of the thigh, including its taper.
    o=np.c_[s*(.107+.12*(.81-z)),-.021+0*a,z]
    ray=np.c_[s*np.cos(a),np.sin(a),a*0]
    d=T.ray(o,ray)[0]
    assert np.isfinite(d).all()
    return o+ray*(d+ease)[:,None]
# Four cords lie on the thigh: from the groin down round the outside, up again behind.
def thighcord(n,s,a,z,r,sink=.0034):
    e_=np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])
    p=thigh(s,a,z,sink-.016*(e_==0))
    o=np.c_[s*(.107+.12*(.81-z)),-.021+0*a,z]
    wrapcord(n,lime,p,(p-o)*[1,1,.0],r)
for n_,(z0,z1,z2) in enumerate([(.880,.858,.874),(.846,.806,.842),(.822,.752,.806),(.786,.690,.758)]):
    a=np.linspace(-2.25,1.85,12)
    z=np.where(a<-.42,z0+(z1-z0)*np.sin(np.clip((a+2.25)/1.83,0,1)*np.pi/2),z2+(z1-z2)*np.cos(np.clip((a+.42)/2.27,0,1)*np.pi/2)**1.3)
    if n_<3:
        # The rear ends climb out of sight under the tail of the pelt, the front ends behind the loin cloth.
        a,z=np.r_[-2.72,a],np.r_[z0+[.030,.034,.040][n_],z]
        thighcord('HipCord.R',-1,a,z,.0098)
    else:
        a,z=np.r_[a,2.45,3.14],np.r_[z,.742,.752]
        o=np.c_[-(.107+.12*(.81-z)),-.021+0*a,z]
        p_=thigh(-1,a,z,.0034)
        print('lowest thigh cord, inner reach mm',np.round(np.linalg.norm(p_-o,axis=1)*1000))
        wrapcord('HipCord.R',lime,p_,(p_-o)*[1,1,0],.0098,True,deep=.85)
# The cloth on the other thigh hangs free from the belt: three soft folds, a rounded lower edge that swings clear of the leg, a real back.
# Lower edge read off natfsta0: from the groin (8 cm beside the middle at 49 % of the height) in one arc to the outside of the thigh at 40 %.
a=np.r_[-1.97,-1.80,-1.60,-1.36,-1.06,-.70,-.30,.12,.52,.90,1.28]
hem=np.interp(a,[-1.97,-1.86,-1.65,-1.38,-1.06,-.80,-.45,.35],[.835,.808,.754,.702,.664,.647,.638,.638])+.105*np.clip((a-.35)/.93,0,1)**1.8
inner_=ss(-1.97,-1.40,a)          # 0 at the edge beside the loin cloth: there it lies close on the leg
def flap(t,lift):
    z=.925+(hem-.925)*t
    drop=t**1.3
    fold=drop*(.0150*np.sin(5.2*a+.9+.5*t)+.0040*np.sin(9.3*a-1.2+1.1*t))
    # both side edges come back to the leg, the belly of the cloth stands off it
    free=np.cos(np.clip(a/1.62,-1,1)*np.pi/2)**.5
    return thigh(1,a,z,.0035+.0065*inner_+lift*(.6+.4*inner_)+drop*(.0190*free)+fold*free*(1-.7*ss(-.4,-1.0,a)*(1-t)))
ts_=(0,.25,.50,.75,.93,1.)
outer=[flap(t,.0120 if t==.93 else .0058) for t in ts_]          # the hem is rolled
inner=[flap(t,0.) for t in ts_]
v,f=grid(outer,False)
k=len(v); h=np.arange(k).reshape(len(ts_),len(a))
faces=[list(q) for q in f]+[[q[0]+k,q[3]+k,q[2]+k,q[1]+k] for q in f]
e=np.r_[h[0,:-1],h[:-1,-1],h[-1,:0:-1],h[:0:-1,0]]
faces+=[[j_,i_,i_+k,j_+k] for i_,j_ in zip(e,np.roll(e,-1))]
v=np.vstack([v,np.array(inner).reshape(-1,3)])
put('Panel.L',jade,v,outward(v,faces))
_v,_f,_=m.tris(['Skin','Panel.L','HipCord.R'])
skirted=Tree(_v,_f)
# --- hip pelt: a dark under layer and two rows of narrow plumes, a long point in front, a thick tail behind
def zroot(a):
    x=np.abs(.167*np.sin(a))
    return np.where(np.cos(a)>0,np.interp(x,[0,.030,.075,.130,.17],[.900,.908,.946,.978,.982]),.982)
def zend(a):
    x=np.abs(.195*np.sin(a))
    return np.where(np.cos(a)>0,np.interp(x,[0,.022,.045,.080,.115,.20],[.722,.762,.800,.832,.858,.866]),np.interp(x,[0,.045,.09,.14,.20],[.742,.752,.788,.836,.866]))
def hipat(a,t):
    s,c=np.sin(a),np.cos(a)
    z=zroot(a)*(1-t)+zend(a)*t
    k=np.clip((.985-z)/.16,0,1.5)
    out=np.array([s,-c,0.])
    tail=max(0,-c)**2
    rx=.166+.030*np.sin(min(k,1)*np.pi/2)
    ry=.112+.030*np.sin(min(k,1)*np.pi/2)+.012*tail*min(k,1)
    return np.array([0,-.041+.013*min(k,1),0])+out*[rx,ry,0]+Z*z
a=ang(24)
root=np.array([hipat(t,-.05) for t in a]);mid=np.array([hipat(t,.42) for t in a]);end=np.array([hipat(t,.80) for t in a])
end[:,2]+=.007*np.cos(12*a)
end+=(np.array([0,-.030,0])-end)*[.05,.05,0]
_,_,q_,_,nr_=T.near(root)
root,mid,end=q_+nr_*.008,clear(clear(mid,.013),.008,skirted),clear(clear(end,.006),.008,skirted)
v,f=grid([root,mid,end,mid*[.82,.82,1]+[0,-.006,0]],close_v=True)
t_=tri(f); own_=(t_<48).all(1)
# The inner wall splits its quads like the outer one, or they cross when the pelt bends.
out_=t_[(t_<72).all(1)]; t_=np.vstack([out_,np.where((out_>=24)&(out_<48),out_+48,out_)[:,::-1]]); own_=(t_<48).all(1)                            # the outer wall, root to middle: it must look away from her
nn=np.cross(v[t_[:,1]]-v[t_[:,0]],v[t_[:,2]]-v[t_[:,0]]); cc_=v[t_].mean(1)-[0,-.03,0]
flip=((nn*cc_*[1,1,0]).sum(1)[own_]).sum()<0
print('pelt under layer turned round:',flip)
put('HipFur.Under',(.56,.515,.46),v,t_[:,::-1] if flip else t_)
# Shaggy fur: pointed strands of uneven length, three layers deep. In front they run from the hips down to the long middle
# point, behind they run together in five bunches.
rngh=np.random.default_rng(11)
BUNCH=np.radians([118,147,180,213,242])
def flow(a,q,pull):
    """angle of a strand at q of its length"""
    d=(a+np.pi)%(2*np.pi)-np.pi
    if np.cos(a)>0: return a-d*pull*.30*q**1.2
    b=BUNCH[np.argmin(abs(BUNCH-a%(2*np.pi)))]
    return a+(b-a%(2*np.pi))*pull*(.40 if q<.9 else .60)*q
for j,(count,t0,lo,hi,w,l0) in enumerate([(33,.05,.85,1.15,.0238,.003),(31,-.04,.59,.93,.0232,.009),(30,-.09,.32,.60,.0212,.014)]):
    for i in range(count):
        a=2*np.pi*(i+.37*j+rngh.uniform(-.28,.28))/count
        a=(a-.22*np.sin(a))%(2*np.pi)
        inner=max(0,np.cos(a))**6; tail=max(0,-np.cos(a))**3
        t_0=t0-(.05*max(0,np.cos(a))**2 if j else 0)
        e=rngh.uniform(lo,hi)+(.13*inner if j==0 else 0)+.06*tail
        w_=w*rngh.uniform(.78,1.22)*(1-.24*inner+.34*tail)
        pull=rngh.uniform(.55,1.15); sway=rngh.uniform(-.05,.05); off=rngh.uniform(0,.007); kink=rngh.uniform(-.005,.005)
        p=[]
        for q_,d_ in ((0,-.009),(.36,.004),(.72,.005),(1.,.000+rngh.uniform(-.002,.007))):
            b=flow(a,q_,pull)+sway*q_*q_
            p.append(hipat(b,t_0+(e-t_0)*q_)+np.array([np.sin(b),-np.cos(b),0])*(l0+off+d_+(kink if q_==.72 else 0)))
        p=np.array(p); gap=.003*j
        p[1:]=clear(p[1:],[.010+gap,.010+gap,.007+gap])
        over_=.006*ss(.05,.08,p[1:,0])*(p[1:,1]<.02)            # over the side cloth: a little more air
        p[1:]=clear(p[1:],np.array([.013+gap,.013+gap,.010+gap])+over_,skirted)
        if j:
            _,_,q_,_,nr_=T.near(p[:1])
            p[0]=q_[0]+nr_[0]*(.001 if j==2 else .004)
        feather('HipFur',plume,lock(p,np.array([np.sin(a),-np.cos(a),0]),w_,kind=int(rngh.integers(4)),lean=rngh.uniform(-.25,.25),tw=rngh.uniform(-.35,.35)))
# A wide front cloth hanging in folds, its hem torn.
rows=[]
torn=np.array([.010,-.004,.013,-.010,.004,-.014,.006,-.006,.012])
for t in np.linspace(0,1,11):
    x=np.linspace(-1,1,9)
    z=.871-.483*t-.026*t**5+torn*t**7
    fold=(.0050+.0125*t)*np.sin(5.6*x+.5+.9*t)+(.0020+.0045*t)*np.sin(11.*x-1.1+2.2*t)
    rows.append(np.c_[(.058+.012*np.sin(np.pi*min(t*1.15,1)*.5))*x*(1-.03*np.sin(6*t))+.004*np.sin(7*t),-.147-fold+.007*x*x,z])
patch('Loin',jade,rows,Y*.0055)
# --- shoulder: tiers of narrow plumes that spring from the collar, roll over the shoulder and hang on the arm
O=np.array([-.118,.000,0.])
PRO={0:[(-.012,1.418),(.060,1.462),(.128,1.438),(.173,1.374),(.189,1.278)],90:[(-.010,1.412),(.046,1.442),(.092,1.398),(.112,1.336),(.116,1.268)],150:[(-.004,1.404),(.022,1.414),(.052,1.374),(.066,1.330),(.070,1.292)]}
def cape(t,s_):
    """t: degrees round the shoulder from outward (0) to front (-) and back (+); s_: 0 at the collar, 1 at the lower edge"""
    k=abs(t)
    A=[np.array(PRO[x]) for x in (0,90,150)]
    c=A[0]*(1-k/90)+A[1]*(k/90) if k<90 else A[1]*(1-(k-90)/60)+A[2]*((k-90)/60)
    c=spline(np.c_[c,0*c[:,0]],0,[np.clip(s_,0,1)])[0]+((un(np.r_[c[-1]-c[-2],0])*.45+[0,-.55,0])*(s_-1)*.42 if s_>1 else 0)
    r=np.radians(t)
    q=-X*np.cos(r)+Y*np.sin(r)
    return O+q*c[0]+Z*c[1],q
def capen(t,s_):
    p,q=cape(t,s_);e=1e-2
    g=un(cape(t,min(s_+e,1))[0]-cape(t,max(s_-e,0))[0])
    n=un(np.cross(np.cross(g,q+Z*.6),g))
    return p,n
ts=np.linspace(-150,150,13)
rows=[]
for s_,d in [(0,-.006),(.25,-.004),(.52,-.005),(.70,-.008),(.82,-.006)]:
    rows.append(clear(np.array([capen(t,s_-(.10*(i_%2) if s_==.82 else 0))[0]+capen(t,s_)[1]*d for i_,t in enumerate(ts)]),.004))
inn=np.array([capen(t,.70)[0]-capen(t,.70)[1]*.040 for t in ts])
_,_,q_,_,nr_=T.near(inn); rows.append(q_-nr_*.004)
v,f=grid(rows,False)
t_=tri(f);nn=np.cross(v[t_[:,1]]-v[t_[:,0]],v[t_[:,2]]-v[t_[:,0]])
cc_=v[t_].mean(1)-np.array([-.20,0,1.33])
put('Cap.Down',(.34,.30,.27),v,t_ if (nn*cc_).sum()>0 else t_[:,::-1])
rngc=np.random.default_rng(5)
over=Tree(*m.tris(['Skin','Plate','Rim','Plate.Back','Collar'])[:2])       # the plumes lie on the breast piece, not in it
for j,(count,s0,s1,w,lift) in enumerate([(21,.56,1.09,.0186,.000),(20,.38,.90,.0186,.0022),(18,.20,.71,.0180,.0042),(15,.03,.53,.0172,.0055),(12,-.12,.35,.0165,.0060)]):
    for i in range(count):
        t=-150+300*(i+.5*(j%2)+.25+rngc.uniform(-.12,.12))/count
        e=s1+rngc.uniform(-.03,.13)-.27*ss(-75,-115,t)*s1            # in front they end above the breast piece
        if j==0 and t<-84: e=min(e,s0+(.20 if t<-96 else .26))         # the foremost end above the rim, not on the steep side of the cup
        sw=rngc.uniform(-7,7)
        l=lift+rngc.uniform(0,.003)
        us=(0,.33,.68,1.)
        pp=[capen(t+sw*u,s0+(e-s0)*u) for u in us]
        rise=rngc.uniform(-.002,.0035)
        path=np.array([p+n*(l+dl) for (p,n),dl in zip(pp,(-.006,.0030,.0040,rise))])
        path[1:]=clear(path[1:],.006)
        path[1:]=clear(path[1:],.0075,over)
        for k_ in (1,2,3):                                 # in front of the chest: on top of cup and rim over its whole width
            if path[k_,1]<-.030 and path[k_,2]<1.335:
                o_=path[k_]+np.array([-w,-w/2,0,w/2,w])[:,None]*X
                d_=over.ray(np.c_[o_[:,0],0*o_[:,0]-.45,o_[:,2]],Y)[0]-.45
                d_=d_[np.isfinite(d_)&(d_<.0)]
                if len(d_): path[k_,1]=min(path[k_,1],max(d_.min()-.0055,path[k_,1]-.022))
        feather('Cap',plume,vane(path,np.array([n for _,n in pp]),w*rngc.uniform(1.18,1.46),lean=rngc.uniform(-.22,.22),tw=rngc.uniform(-.12,.12),root=j>=3))
# --- forearm: plumes grow from the wrist ring and stand up and out towards the elbow
a=pos['ForearmBlade']; up=axes['ForearmBlade'][:,1]; out=axes['ForearmBlade'][:,2]; side=np.cross(up,out)
el=pos['B_R_Forearm']; up=un(el-a); out=un(out-up*(out@up)); side=np.cross(up,out)
def arm(t,u):
    q=out*np.cos(t)+side*np.sin(t)
    d=T.ray((a+up*u)[None],q[None])[0][0]
    return a+up*u,q,float(np.clip(d,.018,.052))
# The blade in the axes of its socket (X across, Y up the forearm, Z away from it): middle line and half thickness by height.
from scipy.interpolate import PchipInterpolator
RH=.030                                                    # the ring sits over the lower feathers, above the wrist
BH=[-.552,-.46,-.36,-.262,-.20,-.15,-.10,-.05,0,.03,.06,.10,.15,.172,.24]
BZ=[.0510,.0610,.0680,.0695,.0672,.0632,.0578,.0520,.0475,.0465,.0490,.0565,.0635,.0665,.0665]
BT=[.0010,.0065,.0110,.0150,.0160,.0160,.0158,.0155,.0145,.0140,.0140,.0135,.0125,.0110,.0110]
BZ=PchipInterpolator(BH,BZ)
def blade_in(h): return np.where(h>.150,.0665-.0255,BZ(np.clip(h,-.55,.24))-np.interp(h,BH,BT))          # the face that lies on the arm, blade and knob
AX=axes['ForearmBlade']; BO=pos['ForearmBlade']
def press(p):
    q=(np.asarray(p,float)-BO)@AX; k=ss(.044,.030,np.abs(q[:,0]+.002))*(q[:,1]>-.03)*(q[:,1]<.232); lim=blade_in(q[:,1])-.0035; q[:,2]=np.where(q[:,2]>lim,q[:,2]+(lim-q[:,2])*k,q[:,2]); return q@AX.T+BO
def under_blade(p): q=(p-BO)@AX; return bool(((np.abs(q[:,0])<.046)&(q[:,2]>0)).any())
rows=[]
for u,g in [(.008,-.004),(.05,.010),(.110,.015),(.150,.012),(.160,-.011)]:
    rows.append(press([ (lambda o,q,d:o+q*(d+g))(*arm(t,u)) for t in ang(12)]))
v,f=grid(rows)
put('Cuff.Down.R',(.56,.515,.46),v,outward(v,f))
# A broad ruffled bunch: feathers of uneven length lie on one another, and many of them stand off the arm.
rngu=np.random.default_rng(9)
knob=np.load(P/'work/blade.npz')['Pommel|v']; hub=a+axes['ForearmBlade']@knob.mean(0); hubr=np.linalg.norm(knob-knob.mean(0),axis=1).max()
elbow=J['lowerarm01.R'][0]; crook=un(un(J['upperarm01.R'][0]-elbow)+up*0-up*(un(J['upperarm01.R'][0]-elbow)@up)+np.array([0,-1.,0])*.6)
for j,(count,u0,l0,w,lift,far) in enumerate([(13,.128,.098,.0168,.009,.017),(15,.098,.108,.0168,.010,.022),(15,.064,.112,.0168,.015,.031),(14,.030,.110,.0165,.016,.036),(12,-.012,.100,.0155,.010,.026)]):
    for i in range(count):
        t=2*np.pi*(i+.5*(j%2)+rngu.uniform(-.24,.24))/count
        q0=out*np.cos(t)+side*np.sin(t); inside=ss(.35,.9,q0@crook)
        l=l0*rngu.uniform(.74,1.22)*(1-(.38 if j==0 else .10 if j==1 else .32)*inside)
        stand=rngu.uniform(.25,1.)*(1.12 if rngu.random()<.33 else .75)*(1-.35*inside)
        turn=rngu.uniform(-.22,.22)
        while True:
            path=[]
            for x,h in ((0,-.004),(.33,lift*.8),(.68,lift*.8+far*.48*stand),(1.,lift*.6+far*stand)):
                o,q,d=arm(t+turn*x,min(u0+l*x,.222))
                path.append(o+q*(d+h))
            path=press(np.array(path))                      # under the blade they lie flat, beside it they stand up
            path[1:]=clear(path[1:],.0068)                 # pressed flat, but never into the arm: blade and knob lie on them
            break
        feather('Cuff.R',plume,vane(path,np.tile(q0,(4,1)),w*rngu.uniform(.80,1.2)*min(1,l/.075),lean=rngu.uniform(-.25,.25),tw=rngu.uniform(-.40,.40)*(0 if under_blade(np.array(path)) else 1)))
ringPath=[]
ringO=a+up*RH
for _ in range(4):                                         # the middle of the wrist itself, not of the blade's strap
    hit=np.array([ringO+q*T.ray(ringO[None],q[None])[0][0] for q in (out*np.cos(t)+side*np.sin(t) for t in ang(24))])
    ringO=(hit.max(0)+hit.min(0))/2; ringO+=up*(RH-(ringO-a)@up)
for t in ang(18):
    q=out*np.cos(t)+side*np.sin(t); ringPath.append((ringO,q,T.ray(ringO[None],q[None])[0][0]))
ringD=np.array([d for _,_,d in ringPath]); ringD=np.maximum(ringD,.25*np.roll(ringD,1)+.5*ringD+.25*np.roll(ringD,-1))
print('wrist ring radius mm',np.round(ringD*1e3).astype(int).tolist())
ringPath=np.array([o+q*(d+.0060) for (o,q,_),d in zip(ringPath,ringD)])
# One ring round wrist and blade together: it is what holds the blade.
from scipy.spatial import ConvexHull
wq=(ringPath-BO)@AX; h0=float(wq[:,1].mean()); bz,bt=float(BZ(h0)),np.interp(h0,BH,BT); bw=.0265
hu=np.vstack([wq[:,[0,2]],[[-bw*1.1,bz],[-bw*.62,bz+bt*.80],[bw*.62,bz+bt*.98],[bw*.98,bz+.002],[bw*.62,bz-bt*.9]]]); hu=hu[ConvexHull(hu).vertices]
d_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([hu,hu[:1]]),axis=0),axis=1))]; u_=np.linspace(0,d_[-1],240,endpoint=False); lp=np.c_[np.interp(u_,d_,np.r_[hu[:,0],hu[0,0]]),np.interp(u_,d_,np.r_[hu[:,1],hu[0,1]])]
for _ in range(60): lp=.25*np.roll(lp,1,0)+.5*lp+.25*np.roll(lp,-1,0)
nl=np.roll(lp,-1,0)-np.roll(lp,1,0); nl=un(np.c_[nl[:,1],-nl[:,0]]); nl*=np.sign((nl*(lp-lp.mean(0))).sum())
lp=lp+nl*.0078; lp=lp[np.linspace(0,240,22,endpoint=False).astype(int)]
ringPath=np.c_[lp[:,0],np.full(len(lp),h0),lp[:,1]]@AX.T+BO
np.savez(P/'work/form_sec.npz',**{n:np.concatenate(q) for n,q in SEC.items()},**{'at|'+n:np.concatenate(q) for n,q in AT.items()})
# Skin that lies close under collar, breast piece, band and cords goes a little deeper, so that no fold of it comes through.
_sv,_sf,_=m.p["Skin"]; _sv=_sv.copy()
for n_,z0,z1,y0,cy_,in_ in (('Collar',1.320,1.45,-.035,-.010,.013),('Waist',.968,1.075,-9,-.030,.007)):
    r_=np.hypot(_sv[:,0],_sv[:,1]-cy_); ray_=np.c_[_sv[:,0]/r_,(_sv[:,1]-cy_)/r_,0*r_]
    ro_=.5-Tree(*m.tris([n_])[:2]).ray(np.c_[0*r_,0*r_+cy_,_sv[:,2]]+ray_*.5,-ray_)[0]
    k_=(_sv[:,2]>z0)&(_sv[:,2]<z1)&(_sv[:,1]>y0)&np.isfinite(ro_)&(r_>ro_-in_)&(r_<ro_+.014)
    _sv[k_]=(_sv-ray_*(r_-ro_+in_)[:,None])[k_]
    print('skin sunk under',n_,int(k_.sum()),'points')
m.p['Skin']=(_sv,_sf,m.p['Skin'][2])
m.save(P/'work/low.npz')
print({n:len(tri(f)) for n,(v,f,c) in m.p.items()},len(m.tris()[1]))
# The leaf shield. X runs towards the elbow, Y points up the leaf, Z away from the back of the hand.
shield=Mesh()
# Upright walk measures 0.864 to 0.876 crown to sole. Broad above the grip, then a long taper.
t=np.linspace(-1,1,21); t=.45*t+.55*np.sin(t*np.pi/2)          # closer together at the two tips
y=.8015*t-.3025                                                # the leaf hangs lower on the arm than its grip
width=.002+.2105*(1-t*t)**.73*(1+.46*t)
centre=.108-.0535*t
for s,c in [(-1,jade),(1,(.664,.472,.243))]:
    def leaf(u):
        x=centre+s*width*u
        fold=.074*width*u+.022*ss(.113,-.022,x)
        return np.c_[x,y,.089-fold-.016*t*t+.0018*u*np.sin(36*t)]
    rows=[leaf(u) for u in (0,.55,1)]
    patch('Green' if s<0 else 'Tan',c,rows,-.006*Z,shield)
    patch('Hide',bark,np.array(rows)-.006*Z,-.008*Z,shield)
cord('Rib',bronze,leaf(0),.010,5,X,mesh=shield)
# Fit all six stitched tabs to the inner face of the hide in socket space.
hide=Tree(*shield.p['Hide'][:2])
def tab(x,y,w):
    def on_hide(x,y):
        a=np.stack(np.broadcast_arrays(x,y,0.),axis=-1)
        h=hide.ray(a.reshape(-1,3),Z)[0]
        assert np.isfinite(h).all(),(x,y)
        return a+Z*h.reshape(a.shape[:-1]+(1,))
    p=np.linspace(-w,w,4)+x
    rows=[on_hide(p,y+dy)+.002*Z for dy in (-.019,0,.019)]
    patch('Tab',(.391,.236,.127),rows,-.011*Z,shield)
    for k in (-1,1):
        for u in (-.61,0,.61):
            c=on_hide(x+w*u+np.array([-.004,.004]),y+k*.014)-.009*Z
            cord('Stitch',(.72,.57,.34),c,.0016,3,Z,mesh=shield)
    return on_hide(x,y)[2]-.004
for x,r in [(.145,.045),(.034,.032)]:
    path=[[-r,tab(x,-r,.029)],[-r,.006]]
    path.extend([[r*np.sin(t),-(r-.009)*np.cos(t)] for t in np.linspace(-np.pi/2,np.pi/2,9)])
    path.extend([[r,.006],[r,tab(x,r,.029)]])
    rows=[]
    for j,(y0,z) in enumerate(path):
        delta=un(np.subtract(path[min(j+1,len(path)-1)],path[max(j-1,0)]))
        normal=[0,-delta[1],delta[0]]
        rows.append([[x+.021*d,y0,z]+.004*h*np.array(normal) for d,h in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    solid('Mount',bronze,rows,shield)
for s in [-1,1]:
    x=-.082-.010*s
    path=[[x,.064*s,-.022],[x+.009,.071*s,.003],[x+.042,.074*s,.03],[-.018,.074*s,tab(-.018,.074*s,.018)]]
    cord('Hook',bark,path,[.012,.013,.014,.009],6,X,mesh=shield)
# The thumb end lies farther from the wrist. Waist the wooden grip under the little finger.
cord('Grip',bark,[[-.072,-.072,-.020],[-.077,-.026,-.020],[-.082,0,-.022],[-.089,.028,-.023],[-.092,.072,-.023]],
     [.009,.0069,.010,.009,.009],10,X,mesh=shield)
shield.save(P/'work/shield.npz')
blade=Mesh()
# Curved section with a thick spine and a distinct cutting bevel on the thumb edge.
rows=[]
for t in np.r_[.012,.040,.075,np.linspace(.115,1,21)]:
    h=.179-.731*t                                              # tip at 23 % of body height in Standing
    w=(.001+.024*(1-t**1.74))*(.50+.50*ss(.020,.150,t)); neck=ss(.150,.030,t)          # the root narrows to a round neck that runs into the knob
    z=float(BZ(h))                                             # tip where the accepted blow has it; between ring and tip one even bow of 2 cm as on natfsta0
    g=w*.49*np.interp(t,[0,.25,.6,.78,.92,1],[1.2,1.25,1.62,1.62,1.25,1.]); g=g*(1-neck)+w*.86*neck
    a1,a2,b1=(.48+.10*neck),(.78-.20*neck),(.33/.49+.33*neck)
    x=.015*np.sin(np.pi*np.clip((RH-h)/(RH+.552),0,1))          # seen from the side it bows forwards (natfsta2)
    rows.append([[x-w*(1.19-.19*neck),h,z],[x-w*a1,h,z+g*b1],[x+w*a2,h,z+g],[x+w,h,z],[x+w*a2,h,z-g],[x-w*a1,h,z-g*b1]])
solid('Ivory',bone,rows,blade)
solid('Pommel',bone,[oval([0,h-.028,float(BZ(h-.028))],X*w,Z*w,14) for h,w in [(.146,.0125),(.160,.0158),(.174,.0200),(.187,.0242),(.200,.0262),(.212,.0236),(.221,.0165),(.226,.006)]],blade)
cord('Ring',bone,(ringPath-pos['ForearmBlade'])@axes['ForearmBlade'],.0068,6,Y,True,blade)
blade.save(P/'work/blade.npz')
