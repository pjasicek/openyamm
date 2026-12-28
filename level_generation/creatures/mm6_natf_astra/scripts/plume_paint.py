"""Paint, step 3b: colours feathers, fur and their under layers in work/repaint/paint_Body.npz (after merge.py, before compose.py).
Every texel of a feather or lock knows its place on that piece (form.py: across and along), and takes the colour of the same place on a painted single piece (references_repaint/plume_*.png, laid out by plume_sheets.py).
Nothing is projected through gaps, so no texel is left to be guessed: the dots along the edges came from those. The under layers take a full picture, by angle and height round the body part."""
import json
from geo import *
from bake import tri_raster
from anatomy import lengthen
from PIL import Image
from scipy import ndimage
import skel
O=P/'work/repaint'; R=P/'references_repaint'; N=2048; S=1254; G=ndimage.gaussian_filter; LUM=np.array([.2126,.7152,.0722])
q=np.load(P/'work/frozen/geo_Body.npz'); g=np.load(P/'work/frozen/rig.npz',allow_pickle=True); parts=[str(x) for x in g['parts']]; sec=np.load(P/'work/form_sec.npz')
AT=np.full((len(g['v']),4),np.nan); PIECE=np.full(len(g['v']),-1); base=0
for n in ('Cap','Cuff.R','HipFur'):
    k=np.flatnonzero(g['part']==parts.index(n)); a=sec['at|'+n]; assert len(k)==len(a),(n,len(k),len(a)); AT[k]=a; s=sec[n]//4; PIECE[k]=s+base; base+=s.max()+1
LAB=q['lab'].astype(str); uv=q['uv']*[1,-1]+[0,1]; z=dict(np.load(O/'paint_Body.npz')); names=[str(x) for x in z['names']]; col,h,best=z['col'],z['h'],z['best']; J=json.loads((O/'plumes.json').read_text())
def raster(k):
    f_=[],[],[],[]
    for j,r,c,b in tri_raster(uv[k]*N,N,N,grow=1e-6): [x.append(y) for x,y in zip(f_,(np.full(len(r),j),r,c,b))]
    j,r,c,b=map(np.concatenate,f_); return k[j],r,c,b
def density(k):
    """texels per metre of the pieces"""
    p=q['v'][q['f'][k]]; a3=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum(); u=uv[k]*N; e,f=u[:,1]-u[:,0],u[:,2]-u[:,0]; return np.sqrt(np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]).sum()/a3)
def soften(a,px):
    """a picture as the atlas can show it (px: picture pixels per texel), and its fine marks alone"""
    s=max(.34*px,.3); c=np.stack([G(a[...,i],s) for i in range(3)],-1); l=c@LUM; return c,(l/np.maximum(G(l,5*px),.03)-1).clip(-.45,.45)
smp=lambda a,x,y: np.stack([ndimage.map_coordinates(a[...,i],[y-.5,x-.5],order=1,mode='mirror') for i in range(a.shape[2])],-1) if a.ndim==3 else ndimage.map_coordinates(a,[y-.5,x-.5],order=1,mode='mirror')
SH={}
def sheet_(n,px):
    if n not in SH:
        a=np.asarray(Image.open(R/f'plume_{n}.png').convert('RGB').resize((S,S),Image.LANCZOS),'f4')/255; ref=np.asarray(Image.open(O/f'plume_{n}.png').convert('RGB'),'f4')/255; bg=ref[2,2]; want=np.abs(ref-bg).max(2)>.12; b2=np.median(a[:8].reshape(-1,3),0); have=(np.abs(a-b2).max(2)>.12)&(a.sum(2)>b2.sum()+.15); print(n,'outline of the painting against the render',round(float((want&have).sum()/(want|have).sum()),3))
        ok=ndimage.binary_erosion(ndimage.binary_opening(want&have,iterations=2),iterations=4); i=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True); SH[n]=soften(a[tuple(i)],px)      # past the edge its own last colour, never the ground
    return SH[n]
rng=np.random.default_rng(21); L=[]
STR=np.stack([G(np.random.default_rng(31+i).normal(size=(512,512)),q,mode='wrap') for i,q in enumerate(((3.6,.50),(6.,.78),(9.,2.2)))]); STR=(STR/STR.std((1,2),keepdims=True)).clip(-2.2,2.2); BEND=G(np.random.default_rng(32).normal(size=(256,256)),(7.,5.),mode='wrap'); BEND/=BEND.std()
def pelt(x,t,o):
    """short irregular hairs of a pelt, in texels (a lock is about 25 wide and 75 long): (hairs, clumps); a hair is 2 to 3 texels wide and 12 to 20 long, bent, and leans out from the middle of the lock"""
    at_=lambda a,r,c: ndimage.map_coordinates(a,[r%a.shape[0],c%a.shape[1]],order=1,mode='grid-wrap'); T=t*75; c=x*12.5; u=c*(1-.25*t)-.16*T*np.sign(x)*np.abs(x)**.7*.6+.9*at_(BEND,T*.8+o*17.1,c*.8+o*31.3); return .90*at_(STR[0],T+o*61.,u+o*37.7)+.45*at_(STR[1],T+o*97.,u+o*83.1),at_(STR[2],T+o*41.,u+o*23.9)
PICK={-1:[(n,i) for n in ('feather_a','feather_b') for i in range(12)],**{k:[(n,i) for n in ('lock_a','lock_b') for i,x in enumerate(J[n]) if x['kind']==k] for k in range(4)}}; BROWN={('feather_a',2),('feather_a',10),('feather_b',4),('feather_b',7)}
total=0
for n in ('Cap','Cuff.R','HipFur'):
    k=np.flatnonzero(LAB==n); d=density(k); j,r,c,b=raster(k); f=q['f'][j]; at=(AT[f]*b[...,None]).sum(1); pc=PIECE[f[:,0]]; assert (PIECE[f]==pc[:,None]).all() and np.isfinite(at).all(); kind=np.round(at[:,3]).astype(int); under=at[:,2]>.5; out=np.zeros((len(r),3)); hh=np.zeros(len(r)); fur=n=='HipFur'
    for p in np.unique(pc):
        m=pc==p; kd=int(kind[m][0])
        while True:
            nm,i=PICK[kd][rng.integers(len(PICK[kd]))]
            if (nm,i) not in BROWN or rng.random()<.35: break
        x0,y0,x1,y1=J[nm][i]['box']; hw=(x1-x0)/2/1.09; w_mm=np.median([.020,.017,.022]); px=(y1-y0)/(.115 if n!='HipFur' else .10)/d; a,fine=sheet_(nm,px); X,T=at[m,0]*.97,np.clip(at[m,1]*.985+.004,0,1)
        if not fur and rng.random()<.5: X=-X
        sx,sy=(x0+x1)/2+X*hw,y0+T*(y1-y0); cc=smp(a,sx,sy); f1=smp(fine,sx,sy); t=at[m,1]
        tone=np.exp((.085 if fur else .10)*rng.normal(0,1,1).clip(-1.7,1.7)); warm=1+(.012 if fur else .009)*rng.normal(size=3).clip(-1.5,1.5)
        shade=1-(.60 if fur else .55)*(1-ss(0,.52 if fur else .42,t)); shade*=1-(.22 if fur else .30)*ss(.70,1.,np.abs(at[m,0]))       # darker towards root and edge: the gaps between the rows
        if fur:
            # The picture gives the hue and a little of its broad light and dark; the hairs are drawn, dark between the clumps and in the gaps.
            l_=cc@LUM; hr,cl=pelt(at[m,0],t,p); cc=cc*(np.maximum(l_,.02)/np.median(l_))[:,None]**-.88*np.exp(.20*hr+.06*cl-.26*np.maximum(-hr-.5,0))[:,None]; f1=.10*f1+.14*hr
        shade*=1+(.16 if fur else .05)*ss(.45,1.,t); shade=np.where(under[m],shade*.74,shade)
        out[m]=cc*tone*warm*shade[:,None]; hh[m]=f1
    col[r,c]=out; h[r,c]=hh; best[r,c]=1; total+=len(r); print(n,'pieces',len(np.unique(pc)),'texels',len(r),'px per m',round(d/.96252),'median',(np.median(out[~under],0)*255).round().astype(int).tolist())
E_=np.array({x[0]:x[2] for x in skel.body()[1]}['ForearmBlade'],float); AX=np.array({x[0]:x[3] for x in skel.body()[1]}['ForearmBlade']); E_=lengthen(E_[None].copy())[0]
for n,pic,w in (('HipFur.Under','fur',.26),('Cap.Down','down',.22),('Cuff.Down.R','down',.22)):
    k=np.flatnonzero(LAB==n); d=density(k); j,r,c,b=raster(k); X=(q['v'][q['f'][j]]*b[...,None]).sum(1); a=np.asarray(Image.open(R/f'plume_{pic}.png').convert('RGB').resize((S,S),Image.LANCZOS),'f4')/255; px=S/w/d; a,fine=soften(a,px)
    if n=='HipFur.Under': u=np.arctan2(X[:,0],-(X[:,1]+.041))*.15; v=1.0-X[:,2]
    elif n=='Cap.Down': Y=X-[-.118,0,0]; u=np.arctan2(Y[:,1],-Y[:,0])*np.maximum(np.hypot(Y[:,0],Y[:,1]),.05); v=np.hypot(Y[:,0],Y[:,1])+1.45-X[:,2]
    else: Y=(X-E_)@AX; u=np.arctan2(Y[:,0],Y[:,2])*.045; v=.25-Y[:,1]
    x,y=u*S/w+S/2,v*S/w; f1=smp(fine,x,y); col[r,c]=smp(a,x,y)*.66; h[r,c]=f1; best[r,c]=1; total+=len(r); print(n,'texels',len(r),'px per m',round(d/.96252),'median',(np.median(col[r,c],0)*255).round().astype(int).tolist())
b_=np.load(P/'work/bake_Body.npz'); pl=np.isin(b_['names'].astype(str)[b_['part']],['Cap','Cap.Down','Cuff.R','Cuff.Down.R','HipFur','HipFur.Under']); assert abs(int(pl.sum())-total)<200,(pl.sum(),total)
z.update(col=col,h=h,best=best); np.savez(O/'paint_Body.npz',**z); Image.fromarray((col*255).clip(0,255).astype('u1')).save(O/'paint_Body.png')
