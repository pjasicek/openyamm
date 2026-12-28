"""Grey shapes of the far levels beside the near model. far_look.py <out.png> <level,level> <clip:frame:azimuth:elevation[:bone:size]> ...  Prints the outline overlap with the near model."""
import sys
out,lv,views=sys.argv[1],sys.argv[2].split(','),[v.split(':') for v in sys.argv[3:]]; sys.argv=['x']
from shape import *
import importlib.util
from PIL import Image,ImageDraw
sp_=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(fast)
C=dict(Skin=[.62,.6,.57],Hair=[.5,.36,.2],Cuff=[.25,.13,.09],Claws=[.05,.05,.05],Toes=[.05,.05,.05],Ring=[.4,.4,.42],Teeth=[.75,.62,.4]); base=A(rest); z=np.load(W/'clips.npz'); T=A(tri); L=A(labels); M=A(materials)
mc=np.tile(A(C['Skin']),(len(T),1)); 
for k,c in dict(Leather=[.3,.17,.11],Strap=[.25,.13,.09],Cord=[.1,.06,.04],Metal=C['Ring'],Crest=C['Hair'],Nail=C['Claws'],Ivory=C['Teeth'],Hollow=[.05,.02,.02],Eye=[.7,.7,.05]).items(): mc[M==k]=c
from scipy.spatial import cKDTree
near_=dict(near=(verts,T,skin,mc)); tree=cKDTree(verts[T].mean(1)[(T.max(1)<NSKIN)]); mcs=mc[T.max(1)<NSKIN]
for l in lv:
    q=np.load(W/'lod'/(l+'.npz')); c=A([C[i] for i in q['ids']]); v=q['v']*1000; s=q['ids']=='Skin'; c[s]=mcs[tree.query(v[q['f'][s]].mean(1))[1]]; near_[l]=(v,q['f'],q['w'],c)
rows=[]; S=int(__import__('os').environ.get('RES','380'))
for vw in views:
    c,f,a,e=vw[0],int(vw[1]),float(vw[2]),float(vw[3]); R,p=z[c+'|R'][f],z[c+'|p'][f]; row=[]; masks=[]
    at=p[names.index(vw[4])] if len(vw)>4 else None; size=float(vw[5]) if len(vw)>5 else None
    for n,(v,F_,w,col) in near_.items():
        x=np.einsum('vj,vja->va',w,np.einsum('jab,vjb->vja',R,v[:,None]-base[None])+p)*.001; x=np.c_[x[:,0],-x[:,2],x[:,1]]
        if size is None: at=(x.max(0)+x.min(0))/2; size=max(np.ptp(x,axis=0))*1.03; A0=at
        elif len(vw)>4: A0=A([at[0],-at[2],at[1]])*.001
        im=fast.draw(x,F_,col.astype('f4'),a,e,A0,size,S); row.append((im*255).astype('u1')); masks.append(np.abs(im-fast.BG**(1/2.2)).sum(2)>.03)
    rows.append((vw,row)); print('IOU',':'.join(vw[:4]),[round(float((masks[0]&m).sum()/(masks[0]|m).sum()),4) for m in masks[1:]])
im=Image.fromarray(np.concatenate([np.concatenate(r,1) for _,r in rows])); d=ImageDraw.Draw(im)
for i,(vw,r) in enumerate(rows):
    for j,n in enumerate(near_): d.text((j*S+4,i*S+3),n+' '+':'.join(vw[:4]),fill=(255,255,0))
im.save(out); print('SAVED',im.size)
