"""Paint of a far level: own chart, every texel looks along its normal at the near model and takes colour, roughness, region, glow and relief from there.
far_bake.py <1|2|3> -> work/claude/lod/uv<i>.npy, work/claude/maps/Far<i>_*.png"""
import sys,ctypes,subprocess,json
I=int(sys.argv[1]); sys.argv=sys.argv[:1]
from shape import *
from PIL import Image
RD=W.parents[0]/'reduce'; SO=RD/'far_ray.so'; SRC=Path(__file__).parent/'far_ray.c'; LD=W/'lod'; MP=W/'maps'
if not SO.exists() or SO.stat().st_mtime<SRC.stat().st_mtime: subprocess.run(['gcc','-O3','-march=native','-fopenmp','-shared','-fPIC','-o',str(SO),str(SRC),'-lm'],check=True)
RAY=ctypes.CDLL(str(SO)); RAY.tree.restype=ctypes.c_void_p; ptr=lambda a: a.ctypes.data_as(ctypes.c_void_p)
N={1:1024,2:512,3:512}[I]; SS={1:3,2:4,3:4}[I]
q=np.load(LD/f'lod{I}.npz'); v,f,n,kind=q['v']*1000,q['f'],q['n'],q['ids']
ss=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def unwrap():
    big=v.copy(); face=ss(1425,1486,v[:,1])*ss(-60,80,v[:,2]); face=np.where(np.isin(np.arange(len(v)),f[kind=='Hair']),0,face); big+=(v-[0,1490,75])*face[:,None]*{1:.9,2:1.3,3:1.6}[I]
    work=RD/f'uv{I}'; np.savez(str(work)+'_in.npz',positions=big*.001,triangles=f); venv=C_/'claude_shared/xatlas_venv/bin/python'; tool=C_/'claude_shared/xatlas_charts.py'
    r=subprocess.run([str(venv),str(tool),'charts',str(work)+'_in.npz',str(work)+'_c.npz','--max-cost','3'],capture_output=True,text=True); assert r.returncode==0,r.stderr[-800:]
    c=np.load(str(work)+'_c.npz'); np.savez(str(work)+'_p.npz',uv=c['uv'],vert=f); r=subprocess.run([str(venv),str(tool),'pack',str(work)+'_p.npz',str(work)+'_o.npz','--size',str(N),'--padding',{1:'4',2:'3',3:'4'}[I]],capture_output=True,text=True); assert r.returncode==0,r.stderr[-800:]
    u=np.load(str(work)+'_o.npz')['uv'].astype(float); u[...,1]=1-u[...,1]; return u
C_=Path(__file__).resolve().parents[2]
uv=unwrap(); np.save(LD/f'uv{I}.npy',uv.astype('f4'))
# near model: corners, normals, uv, pictures
geo={}; src=[]
for stem in ('Body','Head'): g=np.load(W/f'geo_{stem}.npz'); src.append((g['ri'],g['uv'].reshape(-1,3,2)*[1,-1]+[0,1],np.full(len(g['ri']),stem=='Head')))
TR=np.vstack([s[0] for s in src]); TU=np.concatenate([s[1] for s in src]); TH=np.concatenate([s[2] for s in src]); NN=np.load(W/'normals.npy'); lab=A(labels)[TR[:,0]]
def pic(stem,name,ch):
    p=MP/f'{stem}_{name}.png'; return np.asarray(Image.open(p).convert('RGBA' if ch==4 else 'RGB'),'f4')/255 if p.exists() else None
PIC={(s,k):None if (s,k)==('Head','mask') else pic(s,k,4 if k=='mask' else 3)      # the head of the near model has no colour region: Head_mask.png is not used there
      for s in ('Body','Head') for k in ('basecolor','orm','normal','mask','emission')}
lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
rings=np.isin(lab,['LRings','RRings']); arm_rings=np.isin(lab,['LCuffRings','RCuffRings']); hair_=lab=='Mane'; cuff_=np.isin(lab,['LCuff','RCuff','LCuffTabs','RCuffTabs']); claws_=np.isin(lab,['LClaws','RClaws']); teeth_=lab=='Teeth'; toes_=np.isin(lab,['LToenails','RToenails'])
HOLLOW=np.concatenate([A(materials)[np.load(W/f'geo_{s}.npz')['fid']]=='Hollow' for s in ('Body','Head')]); skin_=~(hair_|cuff_|claws_|teeth_|rings|arm_rings|toes_)
GROUP=dict(Skin=skin_|(rings if I==3 else False)|(toes_ if I>1 else False),Hair=hair_,Cuff=cuff_|(arm_rings if I==3 else False),Claws=claws_,Toes=toes_,Ring=skin_|cuff_|rings|arm_rings,Teeth=teeth_|HOLLOW)
R=N*SS; ys,xs,fc,bc=[],[],[],[]
for i,t in enumerate(uv*R):
    lo=np.maximum(np.floor(t.min(0)-1).astype(int),0); hi=np.minimum(np.ceil(t.max(0)+1).astype(int),R); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
    if (hi<=lo).any() or abs(d)<1e-9: continue
    y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]+.5; a=((x-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(y-t[0,1]))/d; b=((t[1,0]-t[0,0])*(y-t[0,1])-(x-t[0,0])*(t[1,1]-t[0,1]))/d; m=(a>=-1e-4)&(b>=-1e-4)&(a+b<=1.0001); r,c=np.nonzero(m); ys.append(r+lo[1]); xs.append(c+lo[0]); fc.append(np.full(len(r),i)); bc.append(np.c_[1-a[m]-b[m],a[m],b[m]])
ys,xs,fc,bc=map(np.concatenate,(ys,xs,fc,bc)); P=np.einsum('ij,ijk->ik',bc,v[f[fc]]); PN=np.einsum('ij,ijk->ik',bc,n[f[fc]]); PN/=np.linalg.norm(PN,axis=1)[:,None]; fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9
D=PN*.5+fn[fc]*.5; D/=np.linalg.norm(D,axis=1)[:,None]
w=q['w']; dom=A(names)[w[f].sum(1).argmax(1)]; finger=np.char.find(dom.astype(str),'Finger')>=0; h=np.where(finger,5.,14.); h=np.where((v[f][:,:,1].mean(1)>1420)&(kind=='Skin'),16.,h); c_=v[f].mean(1); h=np.where((kind=='Skin')&(abs(c_[:,0])<105)&(c_[:,1]>960)&(c_[:,1]<1420),36.,h); h=np.where(kind=='Ring',12.,h); h=np.where(kind=='Teeth',26.,h); h=np.where((kind=='Hair'),30.,h); h=np.where((kind=='Skin')&(v[f][:,:,1].mean(1)<830)&~finger,20.,h)[fc]
hit=np.full(len(P),-1); bar=np.zeros((len(P),2)); miss={}
from scipy.spatial import cKDTree
for k in np.unique(kind):
    ix=np.flatnonzero(GROUP[k]); t=np.ascontiguousarray(verts[TR[ix]].reshape(-1,9),'f4'); tree=ctypes.c_void_p(RAY.tree(len(ix),ptr(t))); s=np.flatnonzero(kind[fc]==k); o=np.ascontiguousarray(P[s]+D[s]*h[s,None],'f4'); d=np.ascontiguousarray(-D[s],'f4'); tm=np.ascontiguousarray(h[s]*2+12,'f4'); hh=np.empty(len(s),'i4'); uvt=np.zeros((len(s),3),'f4'); RAY.cast(tree,len(s),ptr(o),ptr(d),ptr(tm),1,ptr(hh),ptr(uvt)); RAY.drop(tree)
    ok=hh>=0; hit[s[ok]]=ix[hh[ok]]; bar[s[ok]]=uvt[ok,:2]; bad=s[~ok]; miss[str(k)]=round(100*len(bad)/len(s),1)
    if len(bad):       # nothing along the ray: the nearest point of the same part that looks the same way
        rng=np.random.default_rng(2); ix=np.flatnonzero(HOLLOW) if k=='Teeth' else ix; tv=verts[TR[ix]]; ar=np.linalg.norm(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]),axis=1); pk=rng.choice(len(ix),200000,p=ar/ar.sum()); b=rng.dirichlet((1,1,1),200000); pp=np.einsum('ij,ijk->ik',b,tv[pk]); pn=np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0])[pk]; pn/=np.linalg.norm(pn,axis=1)[:,None]+1e-9; j=cKDTree(np.c_[pp,pn*12]).query(np.c_[P[bad],D[bad]*12])[1]; hit[bad]=ix[pk[j]]; bar[bad]=b[j,1:]
B3=np.c_[1-bar.sum(1),bar]; suv=np.einsum('ij,ijk->ik',B3,TU[hit]); head=TH[hit]
def take(stem,name,uv_):
    im=PIC[stem,name]; 
    if im is None: return None
    H=im.shape[0]; x=np.clip(uv_*H-.5,0,H-1.001); i0=x.astype(int); a=x-i0; g=lambda dx,dy: im[np.minimum(i0[:,1]+dy,H-1),np.minimum(i0[:,0]+dx,H-1)]; return (g(0,0)*((1-a[:,0])*(1-a[:,1]))[:,None]+g(1,0)*(a[:,0]*(1-a[:,1]))[:,None]+g(0,1)*((1-a[:,0])*a[:,1])[:,None]+g(1,1)*(a[:,0]*a[:,1])[:,None])
val={k:np.zeros((len(P),4 if k=='mask' else 3)) for k in ('basecolor','orm','normal','mask','emission')}
for stem,sel in (('Body',~head),('Head',head)):
    for k in val:
        x=take(stem,k,suv[sel])
        if x is not None: val[k][sel]=x
        elif k=='normal': val[k][sel]=[.5,.5,1]
def frame(tv,tu,nn):
    e1,e2=tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]; d1,d2=tu[:,1]-tu[:,0],tu[:,2]-tu[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; det=np.where(abs(det)<1e-12,1e-12,det)[:,None]; t=(e1*d2[:,1:]-e2*d1[:,1:])/det; b=(e2*d1[:,:1]-e1*d2[:,:1])/det; t-=nn*(t*nn).sum(1)[:,None]; b-=nn*(b*nn).sum(1)[:,None]; return t/(np.linalg.norm(t,axis=1)[:,None]+1e-9),-b/(np.linalg.norm(b,axis=1)[:,None]+1e-9)
sn=np.einsum('ij,ijk->ik',B3,NN[TR[hit]]); sn/=np.linalg.norm(sn,axis=1)[:,None]; st,sb=frame(verts[TR[hit]],TU[hit],sn); m=val['normal']*2-1; world=st*m[:,:1]+sb*m[:,1:2]+sn*m[:,2:]; world/=np.linalg.norm(world,axis=1)[:,None]
ft,fb=frame(v[f[fc]],uv[fc],PN); loc=np.c_[(world*ft).sum(1),(world*fb).sum(1),(world*PN).sum(1)]; loc[:,2]=np.maximum(loc[:,2],.25); s=np.linalg.norm(loc[:,:2],axis=1); lim=np.minimum(1,.8/np.maximum(s,1e-6)); loc[:,:2]*=lim[:,None]; loc/=np.linalg.norm(loc,axis=1)[:,None]; val['normal']=loc
def down(x,ch):
    im=np.zeros((R,R,ch)); c=np.zeros((R,R)); im[ys,xs]=x; c[ys,xs]=1; im=im.reshape(N,SS,N,SS,ch).sum((1,3)); c=c.reshape(N,SS,N,SS).sum((1,3)); return im/np.maximum(c,1)[...,None],c>0
from scipy.ndimage import distance_transform_edt
out={}
for k,x in val.items():
    im,own=down(lin(x) if k in ('basecolor','emission') else x,x.shape[1]); im=srgb(im) if k in ('basecolor','emission') else im
    if k=='normal': im=im/(np.linalg.norm(im,axis=2)[...,None]+1e-9)*.5+.5
    ii=distance_transform_edt(~own,return_distances=False,return_indices=True); im=im[ii[0],ii[1]]; Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1'),'RGBA' if k=='mask' else 'RGB').save(MP/f'Far{I}_{k}.png')
print('BAKE',I,N,'charts fill %.1f %%'%(own.mean()*100),'no ray %',miss,flush=True)
r=json.load(open(MP/'ramps.json')); keep=[x for x in r['materials'] if x['base']!=f'Far{I}']; body=next(x for x in keep if x['base']=='Body'); keep.append(dict(body,base=f'Far{I}',prefix=f'GhoulFar{I}',mask=f'Far{I}_mask.png'))
if '--ramps' in __import__('os').environ.get('FAR',''): r['materials']=sorted(keep,key=lambda x:x['base']); json.dump(r,open(MP/'ramps.json','w'))
