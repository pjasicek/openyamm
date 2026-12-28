"""Subdivide the bind mesh by bake group and sculpt relief in millimetres."""
from draw import *
from fibres import roots,strands,wool,knit
hair=('beard','burn','nape','brow')
from scipy.sparse import coo_matrix
from numpy import sin,cos,exp,arctan2,pi
def normals(x,f):
    a,b,c=x[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    return unit(np.column_stack([np.bincount(f.ravel(),weights=q.repeat(3),minlength=len(x)) for q in n.T]))
def split(p,f,n,relax):
    for i in range(n):
        edges=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
        a,b=edges.T
        unique,back=np.unique(np.minimum(a,b)*len(p)+np.maximum(a,b),return_inverse=True)
        a,b=divmod(unique,len(p))
        ab,bc,ca=(back+len(p)).reshape(-1,3).T
        x,y,z=f.T
        f=np.vstack([np.c_[x,ab,ca],np.c_[ab,y,bc],np.c_[ca,bc,z],np.c_[ab,bc,ca]])
        p=np.vstack([p,(p[a]+p[b])*.5])
        a,b=f.ravel(),f[:,[1,2,0]].ravel()
        avg=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(p),)*2).tocsr()
        p+=relax*(avg@p/np.asarray(avg.sum(1))-p)
    return p,f
def relief(k,p):
    x,y,z=p.T
    r=abs(x)
    E=lambda t:exp(-t*t)
    def crease(t):
        return  .45*E(t-1.6)-E(t)+.36*E(t+1.6)
    if k in ('edge','Rarmhole','Larmhole','Lcuff','Rcuff'):
        return 1.05*wool(p)+.69*sin(.16*x+.18*y)*cos(.19*z)+.27*cos(.34*(x+y+z))
    if k.endswith('sleeve') or k=='shirt':
        arm=k!='shirt'
        a=arctan2(r-192,z-23) if arm else arctan2(x,z-5)
        t=y+8*sin(a*2+y*.025)+6*sin(a*3+y*.012)
        rib=(40 if arm else 82)*a+1.6*sin(.07*t)+sin(3*a+.05*y)
        hem=E((y-680)/56)
        pleat=E((y-715)/48)*np.maximum(0,cos(a))
        return (.99*cos(rib)-.28*cos(2*rib))*(1+.19*sin(1.7*y))+hem*2.7*sin(t*.24)+(4*pleat*crease((t-710)/6)+2.4*pleat*crease((t-733)/4))
    if k in hair:
        lock,mid,fine,glint,fade=strands(k,flow)
        return (.36 if k=='brow' else 1.)*fade*(1.9*lock+.36*mid+.12*fine)
    if k=='face' or k=='lid':
        front=E((z-149)/40)
        w=y-.0012*x*x+.73*sin(x*.11)+.4*cos(.22*x+.13*y)
        eye=y-1144+.6*sin(r*.33)
        foot=sum(crease((eye+s*(r-56))/1.18) for s in (-.25,.04,.3))*E((r-73)/12)
        worry=crease((w-1168+1.6*sin(.08*x))/1.12)*(E((x+19)/21)+E((x-30)/14))
        worry+=crease((w-1176-.043*x)/1.6)*(E((x-9)/25)+.68*E((x+36)/14))
        worry+=.7*crease((w-1182-.3*cos(.17*x))/1.17)*E((x+14)/22)
        pouch=crease((eye+13-.012*(r-44)**2)/1.75)*E((r-43)/19)
        return front*(1.18*foot+1.46*worry+1.25*pouch+1.64*crease((r-8-.19*(y-1160))/1.9)*E((y-1165)/12))
    if k.endswith('leg'):
        a=r-83
        # Compressed behind the knee, drawn from the fly and the seam on the front.
        t=y+.16*a+4*cos(.046*a+.028*y)+.12*z+2.5*sin(x*.031)
        knee=3.7*crease((t-339)/4.4)*E((a-21)/53)+4.2*crease((t-382-.24*a)/6)*E((a+34)/46)
        knee+=3.8*crease((y+.34*a-366+2*cos(.067*z))/4)*E((a-41)/20)
        groin=5.1*crease((y+.38*r-565-5*cos(.052*r))/5.8)*E((r-42)/47)
        groin+=3.1*crease((y+.63*r-539-.1*z)/7)*E((r-31)/58)
        return knee+groin+.6*sin(.071*t+.032*z+sin(.055*x))
    if k=='vest':
        grain=sum(.13*sin(a*x+b*y+c*z+1.4*cos(.13*x-.23*z)) for a,b,c in
                  ((.42,.15,.57),(.23,-.52,.34),(.51,.6,-.26),(-.49,.18,.26)))
        t=y+6*cos(.038*r+.009*y)+.17*r+.016*x
        return grain+3.1*crease((t-779)/5)*E((x-76)/64)+4.2*crease((t-811-.32*r)/7)*E((x+98)/53)+2.4*crease((t-762)/5.7)*E((x+115)/37)
    if k.endswith('boot'):
        a=r-83
        t=y+.21*a+6*sin(.051*z+.05*x)+.12*z
        ankle=E((y-143)/59)
        instep=E((z-96)/45)*E((y-66)/27)
        return ankle*(2.8*sin(t*.21)+4*crease((t-113)/4)+3.5*crease((t-173)/4))+instep*(3.3*crease((z+.23*a-99)/4)+2.6*cos(.27*z+.06*a))
    if k=='hook':
        t,rib,rim,folds=knit(flow)
        return .91*cos(rib)-.21*cos(2*rib)+2.6*rim+3.16*folds
    if k=='cap':
        a=arctan2(x,z-42)
        return .62*cos(a*91+1.36*sin(.087*y))+E((y-1219)/31)*1.8*sin(.22*y+3*sin(a*4))
    return np.zeros(len(x))
base,rest,faces,_,cols,_,_,_=asset(model)
world=frame('Standing',0)[0][:len(rest)]
labels=parts[:len(rest)].copy()
for side in 'RL':
    labels[np.char.startswith(labels,side+'digit')|(labels==side+'palm')]=side+'hand'
assert (labels[faces]==labels[faces[:,:1]]).all()
out={}
for k in np.unique(labels):
    select=labels==k
    f=np.searchsorted(np.where(select)[0],faces[select[faces[:,0]]])
    levels=4 if k in ('hook','face','lid','brow','moustache','locks','beard','edge','Larmhole','Rarmhole','Rcuff','Lcuff','Rsleeve','Lsleeve','shirt','vest','Lleg','Rleg','Lboot','Rboot') else 3 if k in ('cap','burn','nape') else 2
    relax=.16 if k.endswith(('laces','sole','hand')) or k in ('buckle','stud','eye','iris','pupil','lid') else .48
    seed=np.c_[rest[select],world[select]]*1000
    if k in hair or k=='hook':seed=np.c_[seed,roots(k,len(seed))]
    data,f=split(seed,f,levels,relax)
    x,y,flow=data[:,:3],data[:,3:6],data[:,6:]
    d=relief(k,x)[:,None]
    x+=normals(x,f)*d
    y+=normals(y,f)*d
    assert np.isfinite(data).all()
    print(k,len(f),np.round([d.min(),d.max()],2))
    out[k+'_v']=(data[:,:6]*.001).astype('f')
    out[k+'_f']=f.astype('i')
    out[k+'_c']=cols[select][0]
np.savez(W/'tmp/sculpt.npz',**out)
print('detailed triangles',sum(len(q) for k,q in out.items() if k.endswith('_f')))
