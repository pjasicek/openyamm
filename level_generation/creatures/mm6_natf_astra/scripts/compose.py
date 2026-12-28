"""Paint, step 4: compose.py [Body Head Gear] -> work/maps/natf_{body 2048, head 1024, gear 2048}_{basecolor,normal,orm,mask}.png and work/ramps.json. Settings in paint_tune.json.
Always starts from work/repaint/paint_<atlas>.npz, never from an earlier result."""
import json,sys
from geo import *
from PIL import Image
from scipy import ndimage
sys.path.insert(0,str(P.parent/'claude_shared')); from gutter_fill import coverage,pad; from region_variants import luminance,srgb_to_linear
OUT=P/'work/maps'; OUT.mkdir(exist_ok=True); T=json.loads((P/'scripts/paint_tune.json').read_text()); L=np.array([.2126,.7152,.0722]); N=2048; G=ndimage.gaussian_filter; rgb=lambda k:np.array(k)/255
SIZE=dict(Body=2048,Head=1024,Gear=2048); COLS=('green','tan'); D=P/'work/frozen'
def noise3(p,mm,seed):
    r=G(np.random.default_rng(seed).normal(size=(64,64,64)),.8,mode='wrap'); r/=r.std()*1.6; return np.clip(ndimage.map_coordinates(r,(p/(np.asarray(mm,float)/1000)).T%64,order=1,mode='grid-wrap'),-1.2,1.2)
class Field:
    """mean colour in space, not in the picture: chart borders stay invisible"""
    def __init__(s,p,c,sig,h=.005):
        s.lo=p.min(0)-.05; s.h=h; sh=np.ceil((p.max(0)+.05-s.lo)/h).astype(int); i=np.ravel_multi_index(tuple(((p-s.lo)/h).astype(int).T),sh); b=lambda w:G(np.bincount(i,w,minlength=sh.prod()).reshape(sh).astype('f4'),sig/h); d=np.maximum(b(np.ones(len(p))),1e-5); s.f=[b(c[:,j])/d for j in range(c.shape[1])]
    def __call__(s,p): u=((p-s.lo)/s.h-.5).T; return np.stack([ndimage.map_coordinates(x,u,order=1,mode='nearest') for x in s.f],-1)
# how far the skin stands out (+) or lies in a fold (-), in mm, on the detailed skin
S_=Mesh.load(D/'detail_low.npz').p['Skin']; sv,sf=S_[0],tri(S_[1]); e_=edges(sf); vn=vnorm(sv,sf); CVX=np.stack([((sv-smooth(sv,e_,it,.6))*vn).sum(1)*1e3 for it in (12,90)],1); ST=Tree(sv,sf)
# one tone per feather and tuft: connected pieces of the game mesh, a fixed random number each
q=np.load(D/'geo_Body.npz'); vk=np.isin(q['lab'].astype(str),['Cap','Cuff.R','HipFur']); vf=q['f'][vk]; vu,vi=np.unique(np.round(q['v'][vf].reshape(-1,3)*2e4),axis=0,return_inverse=True); vi=vi.reshape(-1,3); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
VN=connected_components(coo_matrix((np.ones(2*len(vi)),(np.r_[vi[:,0],vi[:,1]],np.r_[vi[:,1],vi[:,2]])),shape=(len(vu),)*2),directed=False)[1][vi[:,0]]; VT=Tree(q['v'],vf); VR=np.random.default_rng(11).normal(size=VN.max()+1).clip(-1.6,1.6); print('feathers and tufts',VN.max()+1)
Q={w:(dict(np.load(P/f'work/bake_{w}.npz')),dict(np.load(P/f'work/repaint/paint_{w}.npz'))) for w in SIZE}
def tex(w):
    b,z=Q[w]; m=b['mask']; return b['pos'].astype(float),z['col'][m].astype(float),z['mat'][m],[str(x) for x in z['names']]
skp,skc=zip(*[(p[k][::4],c[k][::4]) for w in ('Body','Head') for p,c,m,n in [tex(w)] for k in [m==n.index('skin')]]); skp,skc=np.concatenate(skp),np.concatenate(skc); MT=np.median(skc,0); SKF=Field(skp,skc,.030); print('skin median of the pictures',(MT*255).round().astype(int).tolist())
def eyes(c,p,s,which,cen):
    """round iris, dull white, soft dark ring, one small light, half shaded by the lid"""
    E=T['eye']; X=p-cen; r=np.hypot(X[:,0],X[:,2]); a=np.arctan2(X[:,2],X[:,0]); ri,rp=E['iris_mm']/1e3,E['pupil_mm']/1e3; fib=.88+.08*np.sin(a*23+3*np.sin(a*5))+.07*np.sin(a*41+1.3)+.20*ss(rp,rp*1.7,r)*(1-ss(ri*.75,ri,r)); white,iris,ring=(rgb(E[x]) for x in ('white','iris','ring')); up=ss(-.0010,.0028,X[:,2])
    q=iris[None]*fib[:,None]*(1-.30*up)[:,None]; t=(ss(.72*ri,.95*ri,r)*.85)[:,None]; q=q*(1-t)+ring*t; side=ss(.0065,.0098,np.abs(X[:,0])); w=white[None]*(1-E['lid_shade']*up-.32*side)[:,None]*(1-np.array([0,.22,.26])*side[:,None]); t=ss(ri*.90,ri*1.12,r)[:,None]; q=q*(1-t)+w*t; t=(1-ss(rp*.82,rp*1.12,r))[:,None]; q=q*(1-t)+np.array([.03,.025,.022])*t
    h=np.exp(-((X[:,0]+.32*ri)**2+(X[:,2]-.10*ri)**2)/(.15*ri)**2)[:,None]*E['light']; return q*(1-h)+np.array([.80,.80,.82])*h
REG={}
for which in sys.argv[1:] or list(SIZE):
    b,z=Q[which]; M=b['mask']; pos,col,mat,mn=tex(which); lab=np.array([str(x).split('.',1)[1] if which=='Gear' else str(x) for x in b['names']])[b['part']]; h=z['h'][M].astype(float); occ=b['occ'].astype(float); seen=ss(.10,.45,z['best'][M].astype(float)); ao=1-occ; nb=b['normal'].astype(float).copy(); n=len(pos); orm=np.zeros((n,3)); mask=np.zeros((n,3)); dye=np.full(n,-1); rel=np.zeros(n); S=SIZE[which]
    sk=np.isin(mat,[mn.index('skin')]); cv=np.zeros((n,2))
    if sk.any(): _,i_,_,w_,_=ST.near(pos[sk],.05); cv[sk]=np.einsum('ij,ijk->ik',w_,CVX[sf[i_]])
    for i,name in enumerate(mn):
        m=mat==i
        if not m.any(): continue
        p=pos[m]
        if name=='eye':
            for s in 'LR':
                e=m&np.char.endswith(lab,'.'+s); ir=np.isin(lab,['Iris.'+s,'Pupil.'+s]); e.any() and col.__setitem__(e,eyes(col[e],pos[e],s,which,pos[ir].mean(0) if ir.any() else pos[e].mean(0)))
            orm[m]=[.3,.3,0]; continue
        t={**T['mats']['default'],**T['mats'].get(name,{})}; c=col[m]; tg=rgb(t['target'])
        occ[m]=np.minimum(occ[m],t['ao_max'])*(1-t['ao_seen']*seen[m]); nb[m,:2]*=t['bump']      # the pictures carry their own shade in the gaps; baked shade of the sculpt on top of it made black blotches where sculpt and game mesh do not lie on each other
        c=c*(1+t['sharp']*h[m])[:,None]      # the fine marks of the picture, which the step down to the atlas made weak
        if name=='skin': c=c*np.clip((MT/np.maximum(SKF(p),.02))**t['even'],.6,1.7); ref=MT
        else:
            if t['even']: st=max(1,m.sum()//300000); md=np.median(c,0); c=c*np.clip((md/np.maximum(Field(p[::st],c[::st],t['even_m'])(p),.02))**t['even'],.6,1.7)
            ref=np.maximum(np.median(c[~(np.char.endswith(lab[m],'Under')|(np.char.find(lab[m],'Down')>0))],0),.02)      # feathers and locks set the tone, their under layer keeps its distance to them
        yel=np.clip(c[:,0]/np.maximum(c[:,1],.01)/max(float(np.median(c[:,0])/max(np.median(c[:,1]),.01)),.01)-1,-1,1); c=c*(tg/ref); lum=c@L; mid=tg@L; c=c*(np.clip(mid+t['contrast']*(lum-mid),.015,1)/np.maximum(lum,1e-4))[:,None]; lum=c@L; c=lum[:,None]+t['sat']*(c-lum[:,None])
        if name=='skin':
            hd=ss(1.42,1.47,p[:,2]); K={x:T['skin_form'][x]+(T['skin_form_head'][x]-T['skin_form'][x])*hd for x in ('fine','big')}; d_=K['fine']*np.clip(cv[m,0]/.5,-1.5,1)+K['big']*np.clip(cv[m,1]/2.5,-1.5,1.2); c=c*(1+d_)[:,None]; dk=np.clip(-d_,0,.6)[:,None]; c=c*(1-dk*np.array([0,.18,.30])); lt=np.clip(d_,0,.5)[:,None]; c=c*(1+lt*np.array([.12,.02,-.12]))
        if t.get('vary'): c=c*np.exp(t['vary']*VR[VN[VT.near(p)[1]]])[:,None]
        dn=lab[m]=='LoinInside'; c=c*np.where(dn,T['inner'],1.)[:,None]
        c=c*(1-t['ao']*ss(0,.85,occ[m])[:,None]*np.array([.92,1.,1.06]))
        if name=='skin': lum=np.maximum(c@L,1e-3); fl=.46*mid; c=c*(np.where(lum<2*fl,fl+lum**2/(4*fl),lum)/lum)[:,None]
        col[m]=c; orm[m]=np.c_[np.full(m.sum(),t['spec']),np.clip(t['rough']-.30*h[m],.15,1),np.full(m.sum(),t['metal'])]; rel[m]=t['relief']
        if t.get('dye'):
            mask[m,COLS.index(t['dye'])]=1; dye[m]=COLS.index(t['dye'])
            if t['dye']=='green': mask[m,1]=np.clip(t['gold']+T['mottle']*np.clip(ss(-.02,.16,yel)+.45*ss(.15,.9,noise3(p,(9,9,9),5)),0,1),0,1)      # worn and stained places lean to the second dye, as on the man's bands and shield
        cc=np.clip(c,0,1); mx=cc.max(1); print(f'{which} {name:8s} px {m.sum():7d} luma {(cc@L).mean():.3f} sd {(cc@L).std():.3f} sat {np.mean((mx-cc.min(1))/np.maximum(mx,.01)):.3f} median {(np.median(cc,0)*255).round().astype(int).tolist()} target {t["target"]}')
    for j,r in enumerate(COLS):
        k=dye==j
        if k.any(): REG.setdefault(r,[]).append(np.clip(col[k],0,1)[::3])
    near=tuple(ndimage.distance_transform_edt(~M,return_distances=False,return_indices=True)); grid=lambda a:(lambda g:(g.__setitem__(M,a),g[near])[1])(np.zeros((N,N,a.shape[1]),'f4'))
    hh=G(grid(h[:,None])[...,0],.7); ng=grid(nb); ng[...,:2]+=np.stack([-ndimage.sobel(hh,1),ndimage.sobel(hh,0)],-1)/8*grid(rel[:,None]); ng/=np.maximum(np.linalg.norm(ng,axis=2,keepdims=True),1e-6)
    q=np.load(D/f'geo_{which}.npz'); cov=coverage(q['uv'].reshape(-1,3,2)*[1,-1]+[0,1],S,S)
    def save(a,f,size):
        im=np.stack([np.asarray(Image.fromarray(a[...,c].astype('f4')).resize((S,S),Image.BOX if S<N else Image.NEAREST)) for c in range(a.shape[2])],-1); im=pad((np.clip(im,0,1)*255+.5).astype('u1'),cov); Image.fromarray(im).resize((size,size),Image.LANCZOS if size!=S else Image.NEAREST).save(OUT/f)
    stem='natf_'+which.lower(); save(grid(col),f'{stem}_basecolor.png',S); save(ng*.5+.5,f'{stem}_normal.png',S if S==1024 else T['normal_px'] if which=='Body' else 1024); save(grid(orm),f'{stem}_orm.png',1024 if S==2048 else 512); save(grid(mask),f'{stem}_mask.png',1024 if S==2048 else 512)
# looks: the lightness of the dyed paint through the three native palettes
if len(sys.argv)==1:
    enc=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055); TI=('natf_a','natf_b','natf_c'); ramps={v:[] for v in TI}
    for r in COLS:
        c=np.concatenate(REG[r]); lum=luminance(c); lo,hi=np.percentile(lum,[.5,99.5]); x=np.linspace(lo,hi,16); q3=np.percentile(lum,[6,50,95])
        for v in TI: t=srgb_to_linear(rgb(T['regions'][r][v])); o=np.stack([np.interp(x,np.r_[0,q3,1],np.r_[t[0,j]*.35,t[:,j],min(1,t[2,j]*1.35)]) for j in range(3)],-1); ramps[v].append(dict(range=[round(float(lo),6),round(float(hi),6)],colors=np.round(np.clip(o,0,1),6).tolist())); print(r,v,(enc(np.array([np.interp(q3[1],x,o[:,j]) for j in range(3)]))*255).round().tolist())
    (P/'work/ramps.json').write_text(json.dumps(ramps,indent=1))
