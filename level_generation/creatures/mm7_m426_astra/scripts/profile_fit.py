"""Measure the actual rear hair shape at master scale and compare the centre sections."""
from review import *
from scipy.ndimage import binary_fill_holes,label

def hair_master(i):
    im,m=reference(i)
    r,g,b=np.asarray(im,dtype=float).transpose(2,0,1)
    # Copper survives desaturation poorly. Select its hue before flattening and keep the crown component.
    cc,n=label(m&(r>1.31*g)&(g>1.3*b))
    crown=np.bincount(cc.ravel())[1:].argmax()+1
    return binary_fill_holes(cc==crown)

def back(i):
    ref,m=reference(i)
    x,y,scale=627,23,2.24
    if i==2:
        a,b=np.where(m)
        x,y,scale=(b.max()+b.min()+1)/2,a.min(),(np.ptp(a)+1)/1770
    target=hair_master(i)
    w,h=ref.size
    ids=tags=='Hair'
    mask=draw(V,T[ids],N[ids],tone[ids],camera(180),[0,0,1770],w,h,scale,offset=(x-w/2,y-h/2),ss=1)[1]
    result=(target&mask).sum()/(target|mask).sum()
    print(i,'hair iou',result,'areas',round(target.sum()/scale**2),round(mask.sum()/scale**2))
    return float(result)
def outline(i):
    im,m=reference(i)
    x,y,scale,sgn=(607,28,3.10,1) if i==8 else (646,15,3.18,-1)
    # Compare nearest outline distances in the calibrated side plane, including the crown.
    from scipy.spatial import cKDTree
    a,b=np.nonzero(m)
    xx=np.full(len(m),-1e4)
    np.maximum.at(xx,a,(b-x)*sgn/scale-22)
    z=1770-(np.arange(len(m))-y)/scale
    ref=np.stack([xx,z],1)[(xx>-50)&(z>=1440)]
    src=np.array([(section(V,'Hair',z_)[1],z_) for z_ in np.arange(1440,1770,1)])
    src=src[np.isfinite(src[:,0])]
    errors=cKDTree(src).query(ref)[0]
    reverse=cKDTree(ref).query(src)[0]
    print(i,'outline master to clay',errors.max(),'clay to master',reverse.max())
    return round(float(max(errors.max(),reverse.max())),3)
def section(v,part,z,x=None):
    tri=v[T[np.isin(tags,part)]]
    a,b=tri,np.roll(tri,1,1)
    m=(a[:,:,2]<z)!=(b[:,:,2]<z)
    a,b=a[m],b[m]
    cut=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    if x is not None:
        a,b=cut.reshape(-1,2,3).transpose(1,0,2)
        m=(a[:,0]<x)!=(b[:,0]<x)
        a,b=a[m],b[m]
        cut=a+(b-a)*((x-a[:,0])/(b[:,0]-a[:,0]))[:,None]
    if not len(cut):return np.array([np.nan]*3)
    return np.array([cut[:,1].min(),cut[:,1].max(),np.ptp(cut[:,0])])
def slices(v,levels):
    result={}
    for z in levels:
        f,b,_=section(v,'Hair',z,0)
        _,rear,w=section(v,'Hair',z)
        c=section(v,('Cloak','Border','Binding'),z,0)[1]
        l=section(v,('Neck','Skin'),z,0)[1]
        data=np.round([f,b,b-f,w,rear,c,f-c,l],1)
        result[str(z)]=[float(a) if np.isfinite(a) else None for a in data]
        print(z,*data)
    return result
if __name__=='__main__':
    slices(V,[1720,1690,1650,1600,1560,1540,1520,1500,1480,1460,1440,1420,1400,1370,1350,1300,1250,1220,1214])
    for i in [2,9]:back(i)
    for i in [8,10]:outline(i)
