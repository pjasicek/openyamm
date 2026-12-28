"""Painted views (references_repaint_claude/<set>_<view>.png) -> texels of the frozen UVs. Each view is first moved onto its render, only faces that the view really sees take paint (own depth per item), views and then
sets are brought to one tone where they see the same texel. Unseen texels take the nearest seen paint of their own material with that material's own grain. -> work/claude/paint_<Body|Head>.npz
paint_project.py [--only set,set]   prints what each set covers"""
import sys
sys.argv=sys.argv[:1]
from psets import *
import raster
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
R=P/'references_repaint_claude'; O=W/'repaint'; N=2048; G=nd.gaussian_filter; Lu=A([.2126,.7152,.0722])
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def figure(im):
    a=A(im,'f4')/255; e=np.r_[a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)]; b=np.median(e,0)
    g=abs(np.stack([G(a[...,c],1.) for c in range(3)],-1)-b).max(2)<.06; lab,_=nd.label(g); e=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); size=np.bincount(lab.ravel()); g=np.isin(lab,np.r_[e[e>0],np.flatnonzero(size>1200)[1:]])&(lab>0)
    return ~nd.binary_opening(g,iterations=2)
iou=lambda a,b: (a&b).sum()/max((a|b).sum(),1)
def align(im,ref):
    fig,sil=figure(im),figure(ref); small=lambda m: G(m.astype('f4'),3)[::4,::4]; a,b=small(fig),small(sil)
    def warp(h,x): c=h/2; M=np.diag([1/x[2],1/x[3]]); return M,A([c-(c+x[0])/x[2],c-(c+x[1])/x[3]])
    cost=lambda x: ((nd.affine_transform(a,*warp(b.shape[0],[x[0]/4,x[1]/4,x[2],x[3]]),order=1)-b)**2).mean()
    best=minimize(cost,[0,0,1,1],method='Nelder-Mead',options=dict(initial_simplex=[[0,0,1,1],[12,0,1,1],[0,12,1,1],[0,0,1.02,1],[0,0,1,1.02]],maxiter=220)).x; note=''
    if abs(best[2:]-1).max()>.05 or abs(best[:2]).max()>30: best=A([0.,0,1,1]); note=' NOT MOVED'
    M,t=warp(S,best); arr=A(im,'f4')/255; al=np.stack([nd.affine_transform(arr[...,c],M,t,order=1,mode='nearest') for c in range(3)],-1); mf=nd.affine_transform(fig.astype('f4'),M,t,order=1)>.5
    print(f'  outline {iou(fig,sil):.3f} -> {iou(mf,sil):.3f} shift {best[0]:.1f},{best[1]:.1f} scale {best[2]:.3f},{best[3]:.3f}{note}',end=''); bg=np.median(np.r_[al[:8].reshape(-1,3),al[-8:].reshape(-1,3)],0); near=nd.binary_dilation((abs(al-bg).max(2)<.13)&(al[...,2]>al[...,0]+.05),iterations=2)        # the ground between fingers and teeth never comes into the paint
    return al,mf&sil&~near
Ra={w:raster.load('paint_'+w,N) for w in ('Body','Head')}
own={w:r['part']>=0 for w,r in Ra.items()}; X=np.vstack([Ra[w]['pos'][own[w]] for w in Ra]).astype(float); Nn=np.vstack([Ra[w]['nor'][own[w]] for w in Ra]); fid=np.r_[tuple(Ra[w]['part'][own[w]] for w in Ra)]; nB=int(own['Body'].sum()); print('texels body',nB,'head',len(X)-nB)
fnorm=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]]); fnorm/=np.maximum(norm_(fnorm,axis=1),1e-12)[:,None]
fam=A([m if m not in ('Bone','Ear') else 'Skin' for m in mats]); tone=np.where(np.isin(fam,['Leather']),'Leather',fam)
total=np.zeros(len(X)); col=np.zeros((len(X),3)); best_all=np.zeros(len(X),'f4'); cover={}
ORDER=[s for s in ('chest','face','scalp','arms','hands','thumbs','feet','trunk','yoke','thighs','shins','cuffs','straps','rings','mane')]
# how much a set counts where two sets see the same place, and the materials it may paint
RANK=dict(thumbs=1.,hands=1.,feet=1.); ONLY=dict(feet=None)
def one_set(s):
    L,size=layout(s); D=SETS[s]; print(s)
    pics=[align(Image.open(R/f'{s}_{v}.png').convert('RGB').resize((S,S),Image.LANCZOS),Image.open(O/f'{s}_{v}.png').convert('RGB'))+(print(' ',v),) for v in VIEWS]
    out=[]
    for j,it in enumerate(D['items']):
        mask=it[0]; t=np.flatnonzero(mask[fid]); C=np.zeros((len(t),4,3),'f4'); w=np.zeros((len(t),4),'f4'); fk=np.flatnonzero(mask); x,n=X[t],Nn[t]
        # soft where the set ends in the middle of a material
        feather=np.ones(len(t))
        for f0 in ('Skin','Leather'):        # only where the same material goes on: a hem or the line where leather meets skin keeps its full weight
            same=body_&(fam==f0); inside=np.zeros(len(pos),bool); inside[tri[mask&same]]=True; rest=np.zeros(len(pos),bool); rest[tri[~mask&same]]=True; q=pos[inside&rest]; k=same[fid[t]]
            if len(q) and k.any(): feather[k]=ss(.002,.030,cKDTree(q).query(x[k],workers=4)[0])
        if s in ('straps','mane','cuffs','rings'): feather[:]=1
        if s in ('face','scalp'):        # round the ears and behind them only the pictures without ears count, in front only the face
            e_=cKDTree(pos[np.unique(tri[tag=='Ear'])]).query(x,workers=4)[0]; f_=np.maximum(ss(.040,.018,e_),ss(-.005,.030,x[:,1]))*ss(-.075,-.045,x[:,1])*(tag[fid[t]]!='Ear')
            ear_=(tag=='Ear')&body_; other_=(tag!='Ear')&body_&(fam=='Skin'); ed=lambda q_: {tuple(sorted(e)) for t_ in tri[q_] for e in ((t_[0],t_[1]),(t_[1],t_[2]),(t_[2],t_[0]))}; key={i_:tuple(np.round(p_,5)) for i_,p_ in enumerate(pos)}; seam_=[e for e in {tuple(sorted((key[a_],key[b_]))) for a_,b_ in ed(ear_)}&{tuple(sorted((key[a_],key[b_]))) for a_,b_ in ed(other_)}]
            line=np.vstack([A(e[0])*(1-q_)+A(e[1])*q_ for e in seam_ for q_ in np.linspace(0,1,12)]); f_=f_*ss(.002,.018,cKDTree(line).query(x,workers=4)[0]); print('   ear seam edges',len(seam_))        # some faces of the skull belong to the ear: over their border both pictures run into each other
            feather=feather*(1-.97*f_) if s=='face' else feather*np.maximum(f_,.10)
        if s=='yoke': feather*=ss(1.27,1.33,x[:,2])
        for v in range(4):
            B,c,o=L[v][j]; al,mf,_=pics[v]; d=B[2]; k=fk[fnorm[fk]@d>0]; z=np.full((S,S),-9.,'f4'); dep=pos[tri[k]]@d; gp=pixels(pos[tri[k]],B,c,o,size)
            for i,r,cc,b in raster.tri_raster(gp,S,S,0): z[r,cc]=np.maximum(z[r,cc],b@dep[i])
            z=nd.grey_closing(z,(3,3)); sil=z>-5; good=nd.binary_erosion(sil&mf,iterations=3); idx=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); a=al[tuple(idx)]
            u=pixels(x,B,c,o,size); co=[u[:,1]-.5,u[:,0]-.5]; smp=lambda m: nd.map_coordinates(m,co,order=1,mode='nearest'); step=nd.maximum_filter(z,3)-nd.minimum_filter(z,3); inn=nd.distance_transform_edt((step<.02*size)&sil)
            vis=abs(x@d-smp(z))<D['tol']; w[:,v]=vis*ss(.10,.65,n@d)*ss(.8,4.5,smp(inn))
            for q in range(3): C[:,v,q]=smp(a[...,q])
        m=fam[fid[t]]
        if s=='face':      # eyes, nose and mouth: only the front picture, the side pictures draw them a little elsewhere
            k=(1-ss(.040,.054,abs(x[:,0])))*ss(1.455,1.475,x[:,2])*(1-ss(1.625,1.645,x[:,2]))*(x[:,1]<-.05)*ss(.03,.12,w[:,0]); w[:,1:]*=(1-k)[:,None]
        gain=np.ones((4,3))
        for v,ref in ((1,[0]),(3,[0]),(2,[1,3])):
            num,den=[],[]
            for r in ref:
                q=(np.minimum(w[:,v],w[:,r])>.25)&~np.isin(m,['Eye','Hollow','Ivory'])
                if q.sum()>250: num.append(np.median(C[q,r]*gain[r],0)*q.sum()); den.append(np.median(C[q,v],0)*q.sum())
            if num: gain[v]=np.clip(np.sum(num,0)/np.maximum(np.sum(den,0),1e-4),.75,1.33)
        C*=gain[None]; p=w**np.where(np.isin(m,['Crest','Nail','Metal']),16,5)[:,None]; b=w.max(1); val=(C*p[...,None]).sum(1)/np.maximum(p.sum(1),1e-12)[:,None]
        out.append((t,val,b*feather,b)); print('   item',j,'texels',len(t),'seen well',round(float((b>.5).mean()),2),'gains',gain[1:].round(2).tolist())
    return out
res={s:one_set(s) for s in ORDER}
# one tone over the sets: skin follows the chest, leather the trunk; straps, cuffs and tabs keep their own
for s in ORDER:
    for t,val,w,b in res[s]:
        g=np.ones((len(t),3)); f_=fam[fid[t]]
        for m in np.unique(f_):
            k=f_==m; q=k&(w>.3)&(total[t]>.3)
            if m in ('Skin','Leather','Nail') and q.sum()>300: g[k]=np.clip(np.median(col[t[q]]/total[t[q],None],0)/np.maximum(np.median(val[q],0),1e-3),.70,1.42); print('tone',s,m,g[k][0].round(2),q.sum())
        val=val*g; col[t]+=val*w[:,None]; total[t]+=w; best_all[t]=np.maximum(best_all[t],w)
seen=total>.10; paint=col/np.maximum(total,1e-6)[:,None]
print('seen',round(float(seen.mean()),3))
fam_t=fam[fid]; grp=np.where(np.char.endswith(tag[fid],'Cuff'),'Cuff',fam_t); grp=np.where(np.isin(tag[fid],['Hem','RHeelHem','LHeelHem','Ear']),np.char.add(grp.astype('U12'),'E'),grp)
at=np.zeros((2,len(X)),int); img=np.zeros((2,N,N),bool); 
for i,w in enumerate(('Body','Head')): sl=slice(0,nB) if i==0 else slice(nB,None); r,c=np.nonzero(own[w]); at[0,sl],at[1,sl]=r+i*N,c
for m in np.unique(grp):
    k=grp==m; src=k&(total>.35); bad=k&(total<=.35)
    if src.sum()<60: src=k&seen
    if src.sum()<20: print('NO SOURCE',m,k.sum()); continue
    if bad.any():
        st=max(1,int(src.sum()//250000)); q=np.flatnonzero(src)[::st]; d,i=cKDTree(X[q]).query(X[bad],k=24,workers=6); p=1/(d+.004)**2; C1=(paint[q][i]*p[...,None]).sum(1)/p.sum(1)[:,None]; far=ss(.03,.11,d[:,0])[:,None]*.7; C1=C1*(1-far)+np.median(paint[q],0)*far
        big=np.zeros((2*N,N),'f4'); ok=np.zeros((2*N,N),'f4'); lum=paint@Lu; big[at[0][src],at[1][src]]=lum[src]; ok[at[0][src],at[1][src]]=1; mean=G(big,7)/np.maximum(G(ok,7),1e-3); g=np.where((ok>0)&(G(ok,7)>.6),big/np.maximum(mean,.01),np.nan); fin=np.isfinite(g)
        if fin.sum()>5000:      # the grain of the largest clean patch of the same paint, mirrored so that it tiles
            H=40; dens=nd.uniform_filter(fin.astype('f4'),2*H); y,x=np.unravel_index(np.argmax(dens),dens.shape); T=np.nan_to_num(g[max(y-H,0):y+H,max(x-H,0):x+H],nan=1.); T=np.r_[T,T[::-1]]; T=np.c_[T,T[:,::-1]]; C1*=np.clip(T[at[0][bad]%T.shape[0],at[1][bad]%T.shape[1]],.7,1.45)[:,None]
        f=ss(.08,.35,total[bad])[:,None]; paint[bad]=C1*(1-f)+paint[bad]*f
    print(f'{m:9s} texels {k.sum():7d} unseen {1-seen[k].mean():.3f} median {(np.median(paint[k],0)*255).round().astype(int).tolist()}')
for i,w in enumerate(('Body','Head')):
    sl=slice(0,nB) if i==0 else slice(nB,None); a=np.zeros((N,N,3),'f4'); a[own[w]]=paint[sl]; t_=np.zeros((N,N),'f4'); t_[own[w]]=total[sl]; np.savez(W/f'paint_{w}.npz',col=a,seen=t_); Image.fromarray((a*255).clip(0,255).astype('u1')).save(W/f'paint_{w}.png'); Image.fromarray((t_.clip(0,1)*255).astype('u1')).save(W/f'seen_{w}.png')
