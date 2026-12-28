"""Front and right profile. Rows are native sprite y coordinates. The model slice is perpendicular to up."""
from mesh import *
from PIL import Image
v=pose('Standing',0)[0]
for i in [0,2]:
    A=np.asarray(Image.open(P.parent/f'mm7_m438/native/m438sa{i}.png').convert('RGBA'))[:,:,3]>0
    ymin,ymax=np.where(A)[0].min(),np.where(A)[0].max()
    print('view',i,'top,base',ymin,ymax+1)
    H=ymax+1-ymin
    for y in [65,67,70,78,79,80,81,82,83,84,85,86,87,88,124,127,129,189,191]:
        ids=np.where(A[y])[0]
        width=(ids.max()-ids.min()+1)/H
        z=(ymax+1-y)/H*v[:,2].max()
        f=v[tri]
        g=np.roll(f,-1,1)
        ix=(f[:,:,2]<=z)&(g[:,:,2]>z)
        l=f[ix];u=g[ix]
        pts=l+((z-l[:,2])/(u[:,2]-l[:,2]))[:,None]*(u-l)
        print(y,round(z/v[:,2].max(),4),'sprite and current',round(width,4),round(np.ptp(pts[:,i//2])/v[:,2].max(),4))
