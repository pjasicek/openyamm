import numpy as np
from PIL import Image
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus/'
m=np.load(P+'work/mesh_clips.npz'); g=np.load(P+'work/rig.npz'); PT=np.array([str(x) for x in g['parts']])[g['part']]; F=m['f']; fam=np.array([s.split('.')[0] for s in PT[F[:,0]]]); W=g['w'] if 'w' in g.files else None; print([k for k in g.files])
for k in ('Standing','Walk','Run','Attack','Fidget'):
    tot=[]
    for fr in range(0,len(m[k]),max(1,len(m[k])//6)):
        X=m[k][fr]; S=500; z=np.full((S,S),-9.); who=np.full((S,S),-1)
        T=X[F]
        for i in np.flatnonzero(np.isin(fam,['Skin','Skirt','Belt','Tunic'])&(T[...,2].mean(1)>.6)&(T[...,2].mean(1)<1.05)):
            t=T[i]; u=(t[:,0]+.5)*S; v=(1.15-t[:,2])*S*1.0; n=np.cross(t[1]-t[0],t[2]-t[0])
            if n[1]<=0: continue
            lo=np.floor([u.min(),v.min()]).astype(int).clip(0,S-1); hi=np.ceil([u.max(),v.max()]).astype(int).clip(0,S-1)
            yy,xx=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; d=(u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0])
            if abs(d)<1e-9: continue
            b=((xx-u[0])*(v[2]-v[0])-(u[2]-u[0])*(yy-v[0]))/d; c=((u[1]-u[0])*(yy-v[0])-(xx-u[0])*(v[1]-v[0]))/d; q=(b>=0)&(c>=0)&(b+c<=1); Z=t[0,1]+b*(t[1,1]-t[0,1])+c*(t[2,1]-t[0,1]); q&=Z>z[yy,xx]; z[yy[q],xx[q]]=Z[q]; who[yy[q],xx[q]]=i
        sk=np.isin(who,np.flatnonzero(fam=='Skirt')); s=(who>=0)&(fam[who]=='Skin')
        # skin pixels with skirt above and below in the same column
        above=np.maximum.accumulate(sk,0); below=np.maximum.accumulate(sk[::-1],0)[::-1]; hole=s&above&below; tot.append(int(hole.sum()))
        if k=='Standing' and fr==0:
            im=np.zeros((S,S,3),'u1'); im[sk]=(40,150,70); im[s]=(40,90,140); im[hole]=(255,0,0); Image.fromarray(im).save(P+'work/tmp/back.png')
            if hole.any(): vv=np.unique(F[np.unique(who[hole])]); yy=np.argwhere(hole); print('z',1.15-yy[:,0].min()/S,1.15-yy[:,0].max()/S,'x',(yy[:,1]/S-.5).min().round(3),(yy[:,1]/S-.5).max().round(3))
    print(k,tot)
