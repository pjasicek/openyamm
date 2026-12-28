import numpy as np, raster, sets
from PIL import Image
R=raster.load('Head',1024); im=np.asarray(Image.open(sets.WD/'maps/m628_head_basecolor.png').convert('RGB')); n=np.array(sets.names())
for part in ('Skull','Dark.mouth','Lining.coif'):
    k=(R['part']>=0)&(n[np.maximum(R['part'],0)]==part); X=R['pos'][k]*1000; c=im[k]
    for y0,y1 in ((-70,-50),(-90,-70),(-125,-90)):
        print(part,'y',y0,y1)
        for z in range(1770,1730,-5):
            r=[]
            for x in range(-52,-10,5):
                q=(abs(X[:,0]-x)<2.5)&(abs(X[:,2]-z)<2.5)&(X[:,1]>y0)&(X[:,1]<y1); r.append('%3d'%c[q].mean() if q.any() else '  .')
            print(z,' '.join(r))
