"""Paint sets of the Claude round: which faces stand in one picture, each item apart from the others and with its own view axes, so that nothing hides anything.
Shared by paint_views.py, paint_project.py. Positions in metres, Z up, front = -Y (the frame of the geo files and of fast.draw)."""
from shape import *
from scipy.spatial import cKDTree
import math
S=1254
pos=(np.load(W/'paint_verts.npy') if (W/'paint_verts.npy').exists() else verts)[:,[0,2,1]]*[.001,-.001,.001];        # the shape that the painter saw
mats=A(materials); tag=A(labels)[tri[:,0]]; nbody=len(f)
ctr=pos[tri].mean(1)
def base(az,el):
    a,e=math.radians(az),math.radians(el); d=A([sin(a)*cos(e),-cos(a)*cos(e),sin(e)]); r=A([cos(a),sin(a),0.]); return np.stack([r,np.cross(d,r),d])
body_=np.arange(len(tri))<nbody
# What belongs to a set is decided by material side, part and place, with straight cuts: the same rule sorts the faces of the game mesh and of the detailed mesh.
def region(name,side,c,lea,part,gear,nx):
    """c centres, lea body face on leather, part label, gear face is not the body"""
    own=np.where((abs(c[:,0])<.013)&(c[:,2]<.828),-nx,c[:,0])*(1 if side=='L' else -1)>0;        # the thighs touch: there the normal tells the leg
    skin=~gear&~lea; x,z=(c[:,0]*(1 if side=='L' else -1) if side else abs(c[:,0])),c[:,2]; g=lambda *n: gear&np.isin(part,[side+k for k in n] if side else n)
    return {'face':lambda: (skin&(z>1.425)&((x<.115)|np.isin(part,['Ear','Skull'])))|g('Teeth'),
            'scalp':lambda: skin&(z>1.44)&(part!='Ear')&(x<.115),        # the head without its ears: they stay out of the picture and leave no outline on the skin
            'yoke':lambda: ~gear&lea&(z>1.22),
            'mane':lambda: g('Mane'),
            'chest':lambda: skin&(z<1.44)&(z>.99)&(x<.235),
            'arms':lambda: skin&(x>.165)&(z<1.47)&(z>.945),
            'hands':lambda: (skin&(x>.26)&(z<.975)&(z>.5))|g('Claws'),
            'trunk':lambda: (~gear&lea&(z>.735))|g('Hem'),
            'straps':lambda: g('Bib','Stud','Lacing'),
            'thighs':lambda: ~gear&lea&own&(z<.935)&(z>.415),
            'shins':lambda: (~gear&lea&(x>0)&(z<.475))|g('HeelHem'),
            'feet':lambda: (~gear&(x>0)&(z<.165))|g('HeelHem','Toenails'),
            'cuffs':lambda: g('Cuff')}[name]()
side_x=lambda v,t: np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])[:,0]
LOW=(ctr,mats=='Leather',tag,~body_,side_x(pos,tri))
def pick(*n,side=None): return body_*False|np.isin(tag,[side+k for k in n] if side else n)
def rings():
    """every ring for itself, looked at along its own axis; the frame comes from the ring's flat shape"""
    out=[]
    for s in 'RL':
        for ring,tab in (('Rings','Tabs'),('CuffRings','CuffTabs')):
            k=np.flatnonzero(pick(ring,side=s)); q=np.flatnonzero(pick(tab,side=s)); count=7 if ring=='Rings' else 3
            assert len(k)%count==0 and len(q)%count==0
            for i in range(count):
                a=k[i*len(k)//count:(i+1)*len(k)//count]; b=q[i*len(q)//count:(i+1)*len(q)//count]; pts=pos[np.unique(tri[a])]; c=pts.mean(0)
                n=np.linalg.svd(pts-c)[2][2]; n=n if n@A([c[0]-(.13 if s=='L' else -.13)*(ring=='Rings')-(.33 if s=='L' else -.33)*(ring!='Rings'),c[1],0.])>0 or abs(n[0])<.3 else -n
                if n[0]*(1 if s=='L' else -1)<0: n=-n
                u=unit(A([0,0,1.])-n*n[2]); m=np.zeros(len(tri),bool); m[a]=m[b]=True; assert norm_(ctr[b].mean(0)-c)<.04,(s,ring,i,ctr[b].mean(0),c)
                out.append((m,np.stack([np.cross(u,n),u,n])))
    return out
norm_=np.linalg.norm
REP=[0,10,7,17]        # rings that are painted: his right leg, left leg, right cuff, left cuff; the others take their paint in their own frame
one=lambda n: [(region(n,None,*LOW),None,None)]
two=lambda n: [(region(n,q,*LOW),None,q) for q in 'RL']
Q=(0,90,180,-90)
SETS=dict(face=dict(items=one('face'),az=Q,el=0,tol=.003),scalp=dict(items=one('scalp'),az=(180,118,0,-118),el=8,tol=.003),mane=dict(items=one('mane'),az=Q,el=14,tol=.0025),chest=dict(items=one('chest'),az=Q,el=12,tol=.004),
    arms=dict(items=two('arms'),az=Q,el=0,tol=.004),hands=dict(items=two('hands'),az=Q,el=0,tol=.0018),thumbs=dict(items=two('hands'),az=(45,135,-135,-45),el=20,tol=.0018,region='hands'),
    yoke=dict(items=one('yoke'),az=Q,el=48,tol=.003),trunk=dict(items=one('trunk'),az=Q,el=0,tol=.004),straps=dict(items=one('straps'),az=Q,el=10,tol=.003),thighs=dict(items=two('thighs'),az=Q,el=0,tol=.004),shins=dict(items=two('shins'),az=Q,el=0,tol=.004),
    feet=dict(items=two('feet'),az=Q,el=28,tol=.003),cuffs=dict(items=two('cuffs'),az=Q,el=8,tol=.003),rings=dict(items=[(m,o,None) for m,o in rings()],az=(0,50,180,-50),el=10,tol=.0018,cols=2))
VIEWS=('front','left','back','right')
def axes(s,item,view):
    D=SETS[s]; b=base(D['az'][view],D['el']); own=item[1]
    if own is None: return b
    local=A([[1.,0,0],[0,0,1.],[0,-1.,0]])        # item frame: x right, y up, z towards the camera -> the frame of base(): x right, -y towards the camera, z up
    return b@local.T@own if False else A([[row[0],row[2],-row[1]] for row in b])@own
def layout(s):
    """per view and item: axes (r,u,d), centre, place in the picture; one scale for all views"""
    D=SETS[s]; its=D['items']; count=4 if s=='rings' else len(its); cols=D.get('cols',count); out=[]; w=np.zeros(2)
    for v in range(4):
        row=[]
        for it in its:
            B=axes(s,it,v); q=pos[np.unique(tri[it[0]])]@B.T; lo,hi=q.min(0),q.max(0); w=np.maximum(w,(hi-lo)[:2]); row.append((B,((lo+hi)/2)[:2]))
        out.append(row)
    rows=math.ceil(count/cols); cell=w*1.10; size=max(cols*cell[0],rows*cell[1])*1.03
    place=[A([(i%cols-(cols-1)/2)*size/cols if cols>1 else 0.,((rows-1)/2-i//cols)*size/rows if rows>1 else 0.]) for i in range(count)]
    if s=='rings': place=[place[(0 if i<10 else 1)+(2 if i%10>6 else 0)] for i in range(20)]
    return [[(B,c,place[i]) for i,(B,c) in enumerate(row)] for row in out],size
def pixels(p,B,c,o,size): q=p@B[:2].T-c+o; return np.stack([(.5+q[...,0]/size)*S,(.5-q[...,1]/size)*S],-1)
