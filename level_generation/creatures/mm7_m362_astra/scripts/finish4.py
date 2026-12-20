"""Final game-light adjustment, from the graded base colour at export resolution."""
from grade import *
for part in ('head','body'):
    rgb=np.array(Image.open(work/f's4/primer/{part}_basecolor.png'))
    mask=np.array(Image.open(maps/f'{part}_mask.png'))
    f,xyz,ok=sample(part,len(rgb))
    atlas=np.load(work/f'{part}_uv.npz')
    labels=atlas['tags']
    if part=='body':
        k=np.isin(labels,['Hand','Nail','Shirt','Collar','Binding'])[f]
        k&=rgb[:,:,0].astype(int)>rgb[:,:,2]+68.
        rgb[k]=scale(rgb[k]+[7,1,-7])
    else:
        k=np.isin(labels,['Face','Neck','Ear','Brow','Lip'])[f]
        x,y,z=xyz[k].T
        u=abs(x)
        skin=1-mask[k,1:3].max(1)/255.
        cheek=band(z,1564,40)*ramp01(u,6,19)*ramp01(u,69,55)*ramp01(-y,43,78)
        tint=np.array([7,1,-7])+cheek[:,None]*[-40,-28,-5]
        rgb[k]=scale(rgb[k]+tint*skin[:,None])
    save(part,{'basecolor':rgb})
