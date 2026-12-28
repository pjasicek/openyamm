"""Where the eye sockets, nose and mouth lie (rest place, mm), and the sprite's mail tones"""
import numpy as np, raster, sets
from PIL import Image
R=raster.load('Head',2048); n=np.array(sets.names()).astype('U24'); pn=n[np.maximum(R['part'],0)]; pn[R['part']<0]=''
ao=np.asarray(Image.open(sets.WD/'Head_ao.png').convert('L').resize((2048,2048)),float)/255; X=R['pos']*1000; sk=pn=='Skull'
H=np.full((24,40),9.); Y=np.full((24,40),0.)
k=sk&(X[...,1]<-40); xi=((X[...,0][k]+80)/4).astype(int); zi=((1812-X[...,2][k])/6).astype(int); a=ao[k]; y=X[...,1][k]
for j in range(24):
    print(f'z {1809-6*j}',' '.join(('%2d'%round(a[(zi==j)&(xi==i)].min()*99) if ((zi==j)&(xi==i)).any() else ' .') for i in range(40)))
im=np.asarray(Image.open(sets.P/'review/lead_native/head.png').convert('RGB'),float)[:620,250:530]; im=im[5::10,5::10].reshape(-1,3); s=im.max(1)-im.min(1); g=np.abs(im-104).max(1)>6
L=im@[.2126,.7152,.0722]; mail=g&(L<150); print('sprite dark half', np.percentile(L[mail],[5,25,50,75,95]).round()); ru=mail&(im[:,0]-im[:,2]>45); print('rust share',ru.sum()/mail.sum(),im[ru].mean(0).round(), 'rest',im[mail&~ru].mean(0).round())
