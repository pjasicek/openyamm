"""Blade and side cloth beside the original sprite, in centimetres at 177.1 cm body height: sprite_fit.py <export or ready>. Sprite: natfsta0 (front) and natfsta2 (right side), 253 pixels tall.
Blade: width square to its own axis in ten places from the wrist ring to the point, and the curve as the largest distance from the straight line root to point. Cloth: how much of the left thigh, seen from the front, is covered from its outer edge, per height."""
import sys
from stage import *
from PIL import Image
D=P/(sys.argv[1] if len(sys.argv)>1 else 'export'); NV=P.parent/'mm6_natf/native_variants'; PX=177.1/253
def im(k): a=np.asarray(Image.open(NV/f'natfsta{k}_796.png').convert('RGBA')).astype(int); r=np.flatnonzero((a[...,3]>0).any(1)); return a[r[0]:r[-1]+1]
def largest(m):
    from scipy.ndimage import label
    l,n=label(m,np.ones((3,3))); return l==1+np.argmax(np.bincount(l[l>0])[1:])
def along(p,w0,root,tip,area=None):
    """p: points of the blade (cm, x right, y up)"""
    a=un((tip-root)[None])[0]; t=(p-root)@a/np.linalg.norm(tip-root); k=t<.05; b=np.array([-a[1],a[0]]); q_=(p[k]-root)@b; root=root+b*(q_.max()+q_.min())/2      # middle of the root, not its corner
    a=un((tip-root)[None])[0]; L=np.linalg.norm(tip-root); n=np.array([-a[1],a[0]]); t=(p-root)@a/L; s=(p-root)@n; o=[]
    for q in np.arange(.05,1,.1):
        k=np.abs(t-q)<.025
        o.append((np.nan,np.nan) if not k.any() else (np.ptp(s[k])+w0,(s[k].max()+s[k].min())/2))
    o=np.array(o); return L,o[:,0],o[:,1]
s=Stage(D/'mm6_natf.glb',{'LeafShield':D/'mm6_natf_shield_astra.glb','ForearmBlade':D/'mm6_natf_blade_astra.glb'}).load('Standing'); body=s.pose(0); H=body[:,2].max(); K=177.1/H; bl=s.prop('ForearmBlade',0); lab=np.array([str(x) for x in s.props['ForearmBlade'][3]]); bf=s.props['ForearmBlade'][1]
for k,name,ax,sg in ((0,'front',0,1),(2,'right side',1,-1)):
    a=im(k); y,x=np.nonzero((a[...,3]>0)&(a[...,:3].min(2)>105)&(a[...,2]>a[...,0]*.80)); cand=np.zeros(a.shape[:2],bool); cand[y,x]=1
    zone=np.zeros_like(cand); zone[int(.40*253):int(.80*253)]=1
    if k==0: zone[:,60:]=0
    m=largest(cand&zone); y,x=np.nonzero(m); q=np.c_[x*PX,(253-y)*PX]; tip=q[np.argmin(q[:,1])]; root=q[np.argmax(q[:,1])]
    iv=np.unique(bf[lab[bf[:,0]]=='Ivory']); v=np.c_[bl[:,ax]*sg if ax else bl[:,0],bl[:,2]]*K
    # below the ring only: the part both pictures show
    ring=v[lab=='Ring'][:,1].min(); top=min(root[1],ring); 
    def cut(q_): return q_[q_[:,1]<top]
    fine=[]
    for f in bf[lab[bf[:,0]]=='Ivory']: b_=np.random.default_rng(1).dirichlet([1,1,1],40); fine.append(b_@v[f])
    A=cut(q); B=cut(np.concatenate(fine)); o=[]
    for z,w0 in ((A,PX),(B,0.)): o.append(along(z,w0,z[np.argmax(z[:,1])],z[np.argmin(z[:,1])]))
    print(f'blade, {name}, below {top:.0f} cm: length sprite {o[0][0]:.1f} model {o[1][0]:.1f} cm; tip height sprite {100*A[:,1].min()/177.1:.1f} % model {100*B[:,1].min()/177.1:.1f} %')
    print('   width at 5,15..95 %: sprite',o[0][1].round(1).tolist()); print('                         model ',o[1][1].round(1).tolist())
    print(f'   curve (bow of the middle line): sprite {np.nanmax(np.abs(o[0][2])):.1f} model {np.nanmax(np.abs(o[1][2])):.1f} cm; middle line at 5..95 %: sprite',np.round(o[0][2],1).tolist(),'model',np.round(o[1][2],1).tolist())
# side cloth
a=im(0); rgb=a[...,:3]; green=(a[...,3]>0)&(rgb[...,1]>rgb[...,0]*1.03)&(rgb[...,1]>rgb[...,2]*1.3); from rast import view
F=s.f; L=s.labels[F[:,0]].astype(str); col=np.zeros((len(F),3)); col[L=='Panel.L']=[0,1,0]; col[L=='Skin']=[1,0,0]; col[L=='Lining']=[1,0,0]
hide=np.char.startswith(L,'Loin'); R=1200; size=1.9; pic=view(body,F[~hide],col[~hide],0,0,(0,0,.9),size,R,ss=1,bg=(0,0,0))
sys.stdout.flush()
print('side cloth on the left thigh from the front: covered share of the thigh from its outer edge, height in % of the body')
for z in (50,48,46,44,42,40,38,36,34,32):
    r=253-round(z/100*253); fig=(a[r,:,3]>0)&(rgb[r].max(1)>8); mid=int(np.median(np.flatnonzero((a[:,:,3]>0)[200:].any(0)))) if 'mid' not in globals() else mid
    xs=np.arange(a.shape[1]); leg=[x for x in xs if x>mid and x<mid+45 and (a[r,x,3]>0)]
    g=[x for x in leg if green[r,x]]
    yy=int(R/2-(z/100*H-.9)/size*R); row=pic[yy]; pan=np.flatnonzero((row[:,1]>.1)&(row[:,0]<.05)&(row[:,2]<.05)); sk=np.flatnonzero((row[:,0]>.1)&(row[:,1]<.05)); sk=sk[sk>R/2]; pan=pan[pan>R/2]
    print(f'  {z:3d} %: sprite cloth x {[round((g[0]-mid)*PX,1),round((g[-1]-mid)*PX,1)] if g else None} cm from the middle | model cloth {[round((pan[0]-R/2)*size/R*K,1),round((pan[-1]-R/2)*size/R*K,1)] if len(pan) else None} skin {[round((sk[0]-R/2)*size/R*K,1),round((sk[-1]-R/2)*size/R*K,1)] if len(sk) else None}')
