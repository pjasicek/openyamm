"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by pviews.py, project.py and merge.py.
A part is a label of the game mesh; skin is cut into zones by its place, and neighbouring zones overlap so that their colours can be brought to one tone."""
from geo import *
import skel
from anatomy import lengthen
_J,_JT=skel.body(); _p={x[0]:np.asarray(x[2],float) for x in _JT}; _p={k:lengthen(v[None].copy())[0] for k,v in _p.items()}
def zones(p):
    """weights 0..1 of the skin zones at points of the rest pose"""
    p=np.asarray(p,float); o={}; arm=np.zeros(len(p)); hand=np.zeros(len(p))
    for s in 'LR':
        S,E,H=(_p[f'B_{s}_{n}'] for n in ('UpperArm','Forearm','Hand')); a,b=E-S,H-E; la,lb=np.linalg.norm(a),np.linalg.norm(b); a,b=a/la,b/lb
        t=(p-S)@a; lat=np.linalg.norm(p-S-np.clip(t,0,la)[:,None]*a,axis=1); u=(p-E)@b; latb=np.linalg.norm(p-E-np.clip(u,0,lb+.2)[:,None]*b,axis=1)
        w=np.maximum(ss(.020,.085,t)*ss(.105,.080,lat),ss(-.03,.0,u)*ss(.16,.12,latb)); hd=ss(lb-.055,lb-.005,u)*ss(.17,.13,latb); o['Arm.'+s]=w*(1-hd); o['Hand.'+s]=hd; arm=np.maximum(arm,w); hand=np.maximum(hand,hd)
    z=p[:,2]; foot=ss(.125,.075,z); leg=ss(.935,.875,z)*(1-foot)*(1-arm); o['Trunk']=(1-arm)*ss(.84,.90,z)*ss(1.500,1.455,z)
    for s,g in (('L',1),('R',-1)): k=p[:,0]*g>0; o['Leg.'+s]=leg*k; o['Foot.'+s]=foot*k
    o['Face']=ss(1.405,1.450,z)*(np.abs(p[:,0])<.13); return o
SKIN=('Skin','Head')
FULL=dict(front=(0,0),left=(90,0),back=(180,0),right=(-90,0))
def V(*n,el=0): return {k:(FULL[k][0],el) for k in n}
FEET=dict(front=(0,38),left=(90,30),back=(180,30),right=(-90,30))
# items: lists of labels, 'zone:X' for skin
SETS=dict(
 face=dict(items=[['zone:Face','Eye.L','Eye.R','Iris.L','Iris.R','Pupil.L','Pupil.R']],views=dict(front=(0,0),left=(90,0),right=(-90,0),tl=(42,0),tr=(-42,0))),
 hair=dict(items=[['Hair']],views={**FULL,'top':(0,78)}),
 trunk=dict(items=[['zone:Trunk','Plate','Rim','Plate.Back','Armour','Back','Lining','Collar']],views=FULL),
 arms=dict(items=[['zone:Arm.R'],['zone:Arm.L']],views=FULL),
 hands=dict(items=[['zone:Hand.R'],['zone:Hand.L']],views=FULL),
 legs=dict(items=[['zone:Leg.R'],['zone:Leg.L']],views=FULL),
 feet=dict(items=[['zone:Foot.R'],['zone:Foot.L']],views=FEET),
 cloth=dict(items=[['Loin','LoinInside'],['the first side cloth']],views=V('front','left','back')),      # its pictures also show the narrow side cloth of STOP B, which is not used any more
 panel=dict(items=[['Panel.L']],views=FULL),
 torc=dict(items=[['Collar'],['Necklace']],views={k:(a[0],28 if k!='back' else 18) for k,a in FULL.items()}),
 plate=dict(items=[['Plate','Rim','Plate.Back']],views=FULL),
 cords=dict(items=[['Waist'],['HipCord.R']],views=FULL),
 bands=dict(items=[['Band'],['Legging.R'],['Legging.L']],views=FULL),
 shield=dict(items=[['shield.Green','shield.Tan','shield.Rib'],],views=dict(top=(0,0),low=(0,0))),
 shieldin=dict(items=[['shield.Hide','shield.Tab','shield.Stitch','shield.Mount','shield.Hook','shield.Grip']],views=dict(top=(0,0),low=(0,0))),
 straps=dict(items=[['shield.Tab','shield.Stitch','shield.Mount','shield.Hook','shield.Grip']],views=dict(a=(0,0),b=(0,0))),
 blade=dict(items=[['blade.Ivory','blade.Pommel','blade.Ring']],views=FULL))
# second round: oblique views for what the straight ones did not see (seen.py); each has its own picture scale, so that the older pictures stay valid
EXTRA=dict(panel=dict(fl=(45,0)),straps=dict(up=(0,0),down=(0,0),side=(0,0),rear=(0,0)),cords=dict(ftop=(0,50),btop=(180,50),low=(0,-45)),
 trunk=dict(ftop=(15,55),btop=(165,55)),cloth=dict(right=(-90,0)),plate=dict(top=(0,50),low=(0,-45)),hair=dict(flow=(0,-40),blow=(180,-45)))
for s_,e_ in EXTRA.items(): SETS[s_]['views']={**SETS[s_]['views'],**e_}
# Feathers and fur have no pictures of their own any more: plume_sheets.py, plume_paint.py.
# These sets were painted on the mesh of STOP B. Their pictures stay valid: they are laid out and hidden by that mesh, and a point of the new face looks up the place it came from (lids).
KEPT=('face','trunk','arms','hands','legs','feet','cloth','torc','plate','cords','bands','shield','shieldin','straps'); FIRST=P/'work/frozen_4'
def folder(s): return FIRST if s in KEPT else P/'work/frozen'
# the shield is 1.6 m tall: two pictures, one half each, that overlap by 85 mm (range along the leaf)
RANGE={(s,v):q for s in ('shield','shieldin') for v,q in (('top',(-.345,.55)),('low',(-1.2,-.26)))}
def part_of(s,v,p):
    """weight of a view along the leaf"""
    if (s,v) not in RANGE: return np.ones(len(p))
    y=np.asarray(p)[:,1]; return ss(-.336,-.274,y) if v=='top' else ss(-.269,-.331,y)
def axes(az,el): a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=np.array([np.cos(a),np.sin(a),0]); return d,r,np.cross(d,r)
# blade and shield in their own axes: the shield's Z looks away from the hand, Y up the leaf; the blade's Y runs along it
def gearaxes(s,v):
    X,Y,Z=np.eye(3)
    if s=='shield': return Z,X,Y
    if s=='shieldin': return -Z,-X,Y
    if s=='straps':
        if v in 'ab': return (-Z,-X,Y) if v=='a' else (un(-Z*.55+X*.83),un(-X*.55-Z*.83),Y)
        d,u=dict(up=(Y-Z*.45,Z+Y*.45),down=(-Y-Z*.45,-Z+Y*.45),side=(-Z*.35-X,Y),rear=(Z-X*.35,Y))[v]; d,u=un(d),un(u); return d,np.cross(u,d),u
    a={'front':0,'left':90,'back':180,'right':-90}[v]*np.pi/180; d=X*np.cos(a)+Z*np.sin(a); u=Y; return d,np.cross(u,d),u
def view_axes(s,v): return gearaxes(s,v) if s in ('shield','shieldin','straps','blade') else axes(*SETS[s]['views'][v])
def itemof(s,labels,centre):
    """number of the item each face or texel belongs to, -1: not in this set; and its weight"""
    it=np.full(len(labels),-1); w=np.zeros(len(labels)); labels=np.asarray(labels,str); sk=np.isin(labels,SKIN); Zn=zones(centre[sk]) if any('zone:' in x for i in SETS[s]['items'] for x in i) and sk.any() else {}
    for i,names in enumerate(SETS[s]['items']):
        for n in names:
            if n.startswith('zone:'):
                q=np.zeros(len(labels)); q[sk]=Zn[n[5:]]; k=q>w; it[k]=i; w[k]=q[k]
            else: k=labels==n; it[k]=i; w[k]=1
    return it,w
def layout(s,v,f,it):
    """per view: axes, and for each item its centre and place in the picture (metres); one size for all views"""
    n=len(SETS[s]['items']); whole=[v[np.unique(f[it==i])] for i in range(n)]; out={}; need=0
    if s=='cloth': q=np.load(FIRST/'geo_Body.npz'); whole[1]=q['v'][np.unique(q['f'][q['lab']=='Panel.L'])]
    for name in SETS[s]['views']:
        pts=whole
        if (s,name) in RANGE: pts=[x*[1,0,1]+np.clip(x[:,1:2],*RANGE[s,name])*[0,1,0] for x in whole]
        d,r,u=view_axes(s,name); w=np.array([[np.ptp(x@r),np.ptp(x@u)] for x in pts]); c=np.array([((x@r).min()+(x@r).max())/2*r+((x@u).min()+(x@u).max())/2*u for x in pts]); gap=.10*w[:,0].mean(); tot=w[:,0].sum()+gap*(n-1); o=np.zeros((n,2)); p=-tot/2; order=range(n) if (d@np.array([0,-1,.01]))>=-.5 else range(n-1,-1,-1)
        for i in order: o[i,0]=p+w[i,0]/2; p+=w[i,0]+gap
        out[name]=dict(d=d,r=r,u=u,c=c,o=o); full=max(tot,w[:,1].max())
        if name in EXTRA.get(s,{}): out[name]['size']=full*1.07
        else: need=max(need,full)
    for a in out.values(): a.setdefault('size',need*1.07)
    return out,need*1.07
_all={}
def high(at=P/'work/frozen'):
    """the sculpt: points, faces, labels as in the game mesh"""
    _hi=_all.setdefault(str(at),{})
    if not _hi:
        V_,F_,L_,C_=[],[],[],[]; o=0
        for m in ('low','blade','shield'):
            for n,(v,f,c) in Mesh.load((at if at.exists() else P/'work')/f'detail_{m}.npz').p.items():
                f=np.asarray(f); V_.append(np.asarray(v,float)); F_.append(f+o); o+=len(v); L_.append(np.full(len(f),(m+'.' if m!='low' else '')+n)); C_.append(np.tile(np.asarray(c,float),(len(f),1)))
        _hi.update(v=np.concatenate(V_),f=np.concatenate(F_),lab=np.concatenate(L_).astype(str),col=np.concatenate(C_))
        # the hip cloth has no sculpt of its own: the skin under it is that cloth, in the pictures too
        LV,LF,LL=low(at); k=np.isin(LL,['Skin','Lining']); t=Tree(LV,LF[k]); lk=LL[k]; c=_hi['v'][_hi['f']].mean(1); j=np.flatnonzero((_hi['lab']=='Skin')&(c[:,2]>.70)&(c[:,2]<1.08)); i=t.near(c[j],.05)[1]; j=j[lk[i]=='Lining']; _hi['lab']=_hi['lab'].astype('U24'); _hi['lab'][j]='Lining'; print('hip cloth faces',len(j))
    return _hi
def low(at=P/'work/frozen'):
    """the frozen game mesh of all three atlases, corner points as in the bake"""
    if not at.exists():      # before the freeze: the same points and labels from the rigged mesh
        g=np.load(P/'work/rig.npz',allow_pickle=True); V,F,lab=g['v'],g['f'],g['parts'][g['part'][g['f'][:,0]]].astype('U24'); c=V[F].mean(1); lab[(lab=='Skin')&(c[:,2]>1.425)&(abs(c[:,0])<.115)]='Head'; lab[(lab=='Loin')&(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,1]>1e-8)]='LoinInside'; V,F,L=[V],[F],[lab]; o=len(V[0])
        for m in ('blade','shield'):
            for n,(v,f,_) in Mesh.load(P/f'work/{m}.npz').p.items(): f=tri(f); V.append(v); F.append(f+o); o+=len(v); L.append(np.full(len(f),m+'.'+n))
        return np.concatenate(V),np.concatenate(F),np.concatenate(L).astype(str)
    V_,F_,L_=[],[],[]; o=0
    for w in ('Body','Head','Gear'): g=np.load(at/f'geo_{w}.npz'); V_.append(g['v']); F_.append(g['f']+o); o+=len(g['v']); L_.append(g['lab'].astype(str))
    return np.concatenate(V_),np.concatenate(F_),np.concatenate(L_)
