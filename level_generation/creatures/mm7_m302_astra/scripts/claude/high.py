"""Detailed (bake) mesh of the Claude round: the game mesh of work/claude/shape.npz subdivided part by part, with relief in millimetres; the hands are the fine distance field itself.
Relief of cloth, leather, skin folds and boots is the Codex round's (scripts/sculpt.py), hair is new and follows each lock. high.py [parts...] writes work/claude/high.npz (bind pose)."""
from motion import *
from ren import mat_of
from scipy.sparse import coo_matrix
from numpy import sin,cos,exp,arctan2,pi
from fibres import wool
import short
HAIR=('beard','lock','tache','nape','brow')
def normals(x,f):
    a,b,c=x[f].transpose(1,0,2); n=np.cross(b-a,c-a)
    return unit(np.column_stack([np.bincount(f.ravel(),weights=q.repeat(3),minlength=len(x)) for q in n.T]))
def split(p,f,n,relax):
    """midpoint subdivision with a light pull to the neighbours; open borders keep their line"""
    for i in range(n):
        e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); a,b=e.min(1),e.max(1); u,bk,ct=np.unique(a*len(p)+b,return_inverse=True,return_counts=True); a,b=divmod(u,len(p)); m=len(f); ab,bc,ca=(bk[:m]+len(p),bk[m:2*m]+len(p),bk[2*m:]+len(p)); x,y,z=f.T; edge=np.zeros(len(p)+len(u),bool); edge[len(p):][ct==1]=True; edge[a[ct==1]]=True; edge[b[ct==1]]=True
        f=np.vstack([np.c_[x,ab,ca],np.c_[ab,y,bc],np.c_[ca,bc,z],np.c_[ab,bc,ca]]); p=np.vstack([p,(p[a]+p[b])*.5]); q=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); avg=coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),shape=(len(p),)*2).tocsr(); r=np.where(edge,0,relax)[:,None]; p=p+r*(avg@p/np.maximum(np.asarray(avg.sum(1)),1)-p)
    return p,f
def hairs(k,p,fl):
    a,L,s,on=fl.T; w=2*pi; n={'beard':5,'tache':3,'brow':1.6}.get(k,1); g=1 if k in ('nape','brow') else 0       # beard and moustache: fine strands of uneven width that only drift slowly along the lock; the short waves of the strands read as cross ripples of a rope
    a=a+(.05*sin(L/21+s*1.7)+.03*sin(L/8.3+s*2.9) if g else .05*sin(L/64+s*1.7)+.022*sin(L/37+s*2.9)); u=a+(0 if g else .055*sin(w*(a*1.7*n+s*.53)))
    one=cos(w*(u*3.1*n+s*.37)); two=cos(w*(u*8.3*n+.35*one+.21*s)+.02*L*g); three=cos(w*(u*19*n+.5*two)+(sin(L/13+s) if g else .6*sin(L/70+s)))
    r=.55*one+.42*two+.2*three if g else .26*one+.34*two+.24*three
    return r*(.55 if k=='brow' else 1.)*(.75 if k=='nape' else 1.)
SEAM=np.array([(1300,97),(1292,95),(1270,85),(1240,70),(1214,46),(1197,14),(1184,-18),(1173,-48),(1166,-76)],float)   # cap: the one seam of the sprite, (y,z) on both sides, from the crown over the ears to the root of the tail
def felt(p):
    x,y,z=p.T; q=np.stack([y,z],1); d=np.full(len(x),1e9)
    for a,b in zip(SEAM[:-1],SEAM[1:]): e=b-a; t=np.clip(((q-a)@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(q-a-t[:,None]*e,axis=1))
    E=lambda t:exp(-t*t); back=(z<-70); top=ss(1140,1165,y)
    groove=(-1.7*E(d/2.4)+.55*E((d-6)/3.4))*(~back)
    mid=(-1.1*E(x/2.2)+.35*E((abs(x)-5.5)/3.2))*ss(-60,-95,z)                              # the tail is sewn of two halves
    fold=1.6*(-E((y-1192-.25*abs(x)-.1*z)/7)+.5*E((y-1206-.25*abs(x)-.1*z)/9))*E((z+48)/36)+1.1*sin(.055*y+.03*z+.02*abs(x))*ss(-20,-70,z)*.7     # soft creases where the tail bends over
    hem=-.8*E((y-hemline(x,z)-9)/1.8)
    nap=.10*sin(.71*x+.43*y+1.3*sin(.21*z))*sin(.53*z-.37*y+1.1*sin(.19*x))
    return groove+mid+fold+hem*(~back)+nap
def hemline(x,z): return np.interp(z,[-74,-39,-1,45,91,129,164],[1134,1145,1153,1164,1177,1190,1198])
def relief(k,p):
    x,y,z=p.T
    r=abs(x)
    E=lambda t:exp(-t*t)
    def crease(t):
        return  .45*E(t-1.6)-E(t)+.36*E(t+1.6)
    if k in ('edge','Rarmhole','Larmhole','Lcuff','Rcuff'):
        return 1.25*wool(p)+.69*sin(.16*x+.18*y)*cos(.19*z)+.27*cos(.34*(x+y+z))
    if k.endswith(('sleeve','yoke')) or k=='shirt':
        arm=k!='shirt'; yo=k.endswith('yoke')
        a=z/75 if yo else arctan2(r-192,z-23) if arm else arctan2(x,z-5)
        t=y+8*sin(a*2+y*.025)+6*sin(a*3+y*.012)
        rib=(58 if arm else 118)*a+1.1*sin(.07*t)+.7*sin(3*a+.05*y); long=1.5*sin(7*a+1.3*sin(y*.021)+.6)*E((y-820)/110) if arm else 0
        hem=E((y-680)/56)
        pleat=E((y-715)/48)*np.maximum(0,cos(a))
        rf=1-ss(958,992,y) if arm else 1.
        return (.62*cos(rib)-.16*cos(2*rib))*(1+.12*sin(1.7*y))*rf+long+hem*1.5*sin(t*.2)+(2.6*pleat*crease((t-710)/7)+1.6*pleat*crease((t-735)/6))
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
        front=np.clip(z/45,-1,1)                              # smooth shaft: two soft creases over the ankle, one half way up on the inside, a seam behind
        t=y+.16*a-5*front
        soft=lambda c,w: -E((t-c)/w)+.5*E((t-c-2.*w)/(1.4*w))
        return 2.3*soft(114,7)*(.5+.5*front)+1.5*soft(150,9)*(.5-.5*front)+.9*soft(184,10)*E((a*np.sign(np.median(x))+25)/40)-.9*E(a/2.6)*(z<-30)+.5*sin(.045*y+.03*a+.02*z)
    return np.zeros(len(x))

LEVEL=dict(lock=3,beard=3,tache=4,nape=3,brow=3,edge=4,armhole=4,cuff=4,sleeve=5,yoke=5,vest=4,leg=4,boot=4,face=4,lid=3,hook=4,shirt=3,brace=3,belt=3)
def base(t): return t[1:] if t[0] in 'RL' and t[1:2].islower() else t
if __name__=='__main__':
    a=np.load(W/'shape.npz',allow_pickle=True); V,F_,T,FL=a['vl'].astype(float),a['f'],a['tags'].astype(str),a['flow']; J=np.load(W/'hands_sdf.npz'); out={}; tot=0
    for k in dict.fromkeys(T):
        if len(sys.argv)>1 and base(k) not in sys.argv[1:]: continue
        s=-1 if k[0]=='R' else 1
        if base(k)=='palm': x=J[k[0]+'high_v'].astype(float); x[:,[0,2]]*=(1-.15*ss(-16,0,x[:,1])-.18*ss(-9,2,x[:,1]))[:,None]; x=x+[s*192,538,23]; f=J[k[0]+'high_f']
        else:
            m=T==k; i=np.flatnonzero(m); f=np.searchsorted(i,F_[m[F_[:,0]]]); x=np.c_[V[m],FL[m]]; b=base(k); x,f=split(x,f,LEVEL.get(b,2),.30 if b in HAIR else .12 if b in ('laces','sole','brace','belt','lid','rivets','stud','buckle','eye','iris','pupil','ear') else .42); fl=x[:,3:]; x=x[:,:3]
            if b in HAIR: d=hairs(b,x,fl)
            elif k=='hook': d=felt(x)
            else: d=relief(k,x)
            x=x+normals(x,f)*np.asarray(d)[:,None]
        
        if base(k) in short.PARTS: x[:,1]=short.lift(x[:,1])
        out[k+'_v']=x.astype('f'); out[k+'_f']=f.astype('i'); tot+=len(f); print(k,len(f))
    np.savez(W/'high.npz',**out); print('detailed mesh',tot,'triangles')
