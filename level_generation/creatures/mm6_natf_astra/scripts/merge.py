"""Paint, step 3: merge.py -> work/repaint/paint_<Body|Head|Gear>.npz (col, h fine relief, best, mat) and .png. Neighbouring sets that show the same skin are brought to one tone and faded into each other; what no
picture sees takes the nearest seen colour of its own material with that material's grain."""
import sys
import psets
from project import texels,MAPS
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
O=P/'work/repaint'; N=2048; LUM=np.array([.2126,.7152,.0722]); G=ndimage.gaussian_filter
X,Nn,L,M=texels(); X=X.astype(float); n=len(X); masks=[np.load(P/f'work/bake_{w}.npz')['mask'] for w in MAPS]
MAT={'Skin':'skin','Head':'skin','Eye':'eye','Iris':'eye','Pupil':'eye','Hair':'hair','Cap':'feather','Cuff':'feather','HipFur':'fur','Loin':'cloth','LoinInside':'cloth','Panel':'cloth','Collar':'gold','Necklace':'rods','Plate':'hide','Rim':'rim','Armour':'under','Back':'under','Lining':'lining','Waist':'cord','HipCord':'cord','Legging':'cord','Band':'band',
 'shield.Green':'sgreen','shield.Tan':'stan','shield.Rib':'srib','shield.Hide':'sinside','shield.Tab':'strap','shield.Mount':'strap','shield.Hook':'grip','shield.Stitch':'stitch','shield.Grip':'grip','blade.Ivory':'bone','blade.Pommel':'bone','blade.Ring':'ring'}
names=sorted(set(MAT.values())); u,inv=np.unique(L,return_inverse=True); mat=np.array([names.index(MAT.get(x,MAT.get(x.split('.')[0],''))) for x in u])[inv]
# which picture sets speak for which part: a part of its own set is never taken from a set that only shows it along the way
OWN={'shieldin':('shield.Hide',),'trunk':('Skin','Head','Lining','Armour','Back'),'torc':None}
PLUMES=('Cap','Cap.Down','Cuff.R','Cuff.Down.R','HipFur','HipFur.Under')      # plume_paint.py colours them
num=np.zeros((n,3)); den=np.zeros(n); best=np.zeros(n); D={}
for s in psets.SETS:
    f=O/f'proj_{s}.npz'
    if not f.exists(): print('no projection for',s); continue
    q=np.load(f); k=np.ones(len(q['idx']),bool)
    if s in OWN and OWN[s]: k=np.isin(L[q['idx']],OWN[s])
    if s=='trunk': k&=~(np.isin(L[q['idx']],['Skin'])&(X[q['idx']][:,2]<.978))
    D[s]=(q['idx'][k],q['C'][k].astype(float),q['best'][k].astype(float),q['zone'][k].astype(float))
# one tone for the skin: start from the face, bring in the set that overlaps most, by a smooth field of ratios
skin=names.index('skin'); order=['face','trunk','arms','hands','legs','feet']; C0=np.zeros((n,3)); has=np.zeros(n,bool); T={}
for s in [x for x in order if x in D]:
    i,c,b,z=D[s]; k=mat[i]==skin; T[s]=np.median(c[k&(b>.5)],0)
print('skin tones',{s:(v*255).round().astype(int).tolist() for s,v in T.items()}); MT=np.mean([T[s] for s in T],0)
for s in T:
    i,c,b,z=D[s]; k=mat[i]==skin; c[k]*=np.clip(MT/T[s],.5,2)
for turn in range(3):      # borders: half of the step to each side, running out over 7 cm
    for a in range(len(order)):
        for b_ in range(a+1,len(order)):
            s1,s2=order[a],order[b_]
            if s1 not in D or s2 not in D: continue
            i1,c1,w1,_=D[s1]; i2,c2,w2,_=D[s2]; m1=np.full(n,-1); m1[i1]=np.arange(len(i1)); j2=np.arange(len(i2)); j1=m1[i2]; k=(j1>=0)&(mat[i2]==skin); k&=(w2>.25)&(np.where(j1>=0,w1[np.maximum(j1,0)],0)>.25)
            if k.sum()<400: continue
            q=np.flatnonzero(k); q=q[::max(1,len(q)//20000)]; p=X[i2[q]]; g=np.log(np.maximum(c2[q],.01)/np.maximum(c1[j1[q]],.01)); t=cKDTree(p)
            if turn==0: print('border',s1,s2,int(k.sum()),'step',np.abs(np.median(g,0)).round(3).tolist())
            for (i_,c_,sg) in ((i1,c1,.5),(i2,c2,-.5)):
                kk=np.flatnonzero(mat[i_]==skin); d,j=t.query(X[i_[kk]],k=48,distance_upper_bound=.07,workers=8); ok=np.isfinite(d[:,0]); kk,d,j=kk[ok],d[ok],j[ok]; w=np.where(np.isfinite(d),1/(np.minimum(d,1)+.006)**2,0); f=(g[np.minimum(j,len(g)-1)]*w[...,None]).sum(1)/w.sum(1)[:,None]; c_[kk]*=np.exp(sg*f*ss(.07,.0,d[:,0])[:,None])
for s,(i,c,b,z) in D.items(): w=(b*z)**2+1e-9; w=np.where(b>.02,w,0); np.add.at(num,i,c*w[:,None]); np.add.at(den,i,w); best[i]=np.maximum(best[i],b)
col=num/np.maximum(den,1e-12)[:,None]
fam=np.array([x if x.split('.')[0]!='Legging' else 'Legging' for x in L]); key=np.unique(fam,return_inverse=True)
grain={}
def gridgrain(m,k):
    """relative fine structure of one atlas"""
    im=np.zeros((N,N)); g=np.zeros((N,N)); r=np.flatnonzero(masks[m].ravel()); a=M==m; im.ravel()[r]=col[a]@LUM; g.ravel()[r]=k[a]; mean=G(im*g,7)/np.maximum(G(g,7),1e-3); return np.where((g>0)&(G(g,7)>.6),im/np.maximum(mean,.01),np.nan)
for j,part in enumerate(key[0]):
    if part in PLUMES: continue
    m=key[1]==j; mt=names[mat[m][0]]; c=col[m]; b=best[m]
    if mt in ('skin','hide','gold','bone','rods','fur','stan','sgreen','strap','cloth','cord'): bad_=(c[:,2]>c[:,0]*1.12)&(c[:,2]>c[:,1]*1.02); b=np.where(bad_,0,b)      # the picture's blue ground at an outline
    seen=b>.30; src=np.flatnonzero(m)[seen]; bad=np.flatnonzero(m)[~seen]
    if len(src)<300: src=np.flatnonzero((mat==mat[m][0])&(best>.30))
    if len(src)<50 and mt=='under': src=np.flatnonzero((L=='Plate.Back')&(best>.30))      # the strips under the band: the band's own hide
    if len(src)<50: print('NO SOURCE',part,mt,int(m.sum())); continue
    if len(bad):
        st=max(1,len(src)//200000); P0,C0_=X[src][::st],col[src][::st]; d,i=cKDTree(P0).query(X[bad],k=32,workers=8); w=1/(d+.006)**2; c1=(C0_[i]*w[...,None]).sum(1)/w.sum(1)[:,None]; far=ss(.03,.12,d[:,0])[:,None]; c1=c1*(1-far)+np.median(C0_,0)*far
        a=int(M[src[0]]); kk=np.zeros(n,bool); kk[src]=True; g=gridgrain(a,kk); fin=np.isfinite(g)
        if fin.sum()>5000:
            H=48; dens=ndimage.uniform_filter(fin.astype('f4'),2*H); y,x=np.unravel_index(np.argmax(dens),dens.shape); t=np.nan_to_num(g[max(y-H,0):y+H,max(x-H,0):x+H],nan=1.); t=np.r_[t,t[::-1]]; t=np.c_[t,t[:,::-1]]
            r=np.zeros(n,int)
            for q in range(3): r[M==q]=np.flatnonzero(masks[q].ravel())
            c1=c1*np.clip(t[(r[bad]//N)%t.shape[0],(r[bad]%N)%t.shape[1]],.6,1.6)[:,None]**(.2 if mt=='skin' else 1.)      # skin: the finest patch of the atlas is a wrinkled joint, which would be a scar on a smooth shoulder
        bb=np.zeros(n); bb[np.flatnonzero(m)]=b; t=ss(.10,.30,bb[bad])[:,None]; col[bad]=c1*(1-t)+col[bad]*t
    print(f'{part:16s} {mt:8s} texels {int(m.sum()):7d} filled {len(bad)/m.sum():.2f} colour {(np.median(col[m],0)*255).round().astype(int).tolist()}')
for q,w in enumerate(MAPS):
    a=M==q; im=np.zeros((N,N,3),'f4'); im[masks[q]]=col[a]; mt=np.full((N,N),-1,'i2'); mt[masks[q]]=mat[a]; be=np.zeros((N,N),'f4'); be[masks[q]]=best[a]; i=ndimage.distance_transform_edt(~masks[q],return_distances=False,return_indices=True); im=im[tuple(i)]; lum=im@LUM; h=(lum/np.maximum(G(lum,5),.03)-1).clip(-.4,.4)
    np.savez(O/f'paint_{w}.npz',col=im,h=h,best=be,mat=mt,names=names); Image.fromarray((im*255).clip(0,255).astype('u1')).save(O/f'paint_{w}.png')
