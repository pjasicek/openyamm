"""Paired skin and costume samples on the frozen texels of both GLBs."""
from bake import *
import view
from scipy.ndimage import gaussian_filter
for name,model,index in [('Head',g,0),('Body',g,3),('Arm',prop,0)]:
    size,y,x,p,N,col,label,uv,fm,idx=pixels(name)
    old=G('',W/'s4/before'/('mm7_m438_forearm_astra.glb' if name=='Arm' else 'mm7_m438.glb'))
    X,Y,Z=p.T
    r,h,b=col.T
    ao=np.load(W/(name+'_bake.npz'))['ao']
    skin=np.isin(label,['Skull','Torso','L arm','R arm','L foot','R foot','L heel','R heel','Club'])&(ao>.6)&(r-h<9)&(h>105)
    cloth=np.isin(label,['L trouser','R trouser','Seat','Band'])&(r-h<20)&(ao>.53)
    masks={'skin':skin}
    if name=='Body':
        masks.update(torso=skin&(label=='Torso')&(Z<1.46),arms=skin&np.isin(label,['L arm','R arm']),ribs=label=='Ribs',
                     shin=label=='Shins',splinters=label=='Stump splinters',cord=label=='Rope')
    if name=='Arm':masks.update(splinters=label=='Elbow splinters')
    print(name,'sRGB luma, SD and fine detail MAD about Gaussian sigma 2 px')
    for actor in [old,model]:
        view.g=actor if name!='Arm' else g
        for tier in range(1 if name=='Arm' else 3):
            tex=texture(actor,index,tier)
            lum=255*(tex**(1/2.2)@np.array([.27,.63,.1]))
            L=lum[y,x]
            detail=abs(L-gaussian_filter(lum,2)[y,x])
            zones=masks.copy() if tier==0 else {}
            if name!='Arm':zones['cloth']=cloth
            if name=='Body':
                zones['knee']=cloth&(Z>.48)&(Z<.58)&(Y<-.045)&(X>0)
                zones['thigh']=cloth&(X>0)&(Z>.64)&(Z<.76)&(Y<-.045)
                zones['hem']=cloth&(Z<.18)
            for region,area in zones.items():
                sample=L[area]
                assert sample.size>500
                print('B' if actor is old else 'B2','ABC'[tier],region,sample.size,round(sample.mean(),2),
                      round(sample.std(),2),round(detail[area].mean(),2))
            texture.cache_clear()
