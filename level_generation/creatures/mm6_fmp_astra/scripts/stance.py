import numpy as np
drop=29.5
# Inward settling and vertical drop from the raised bind shoulders, in metres.
settle=[(-.003,-.014),(-.009,-.019),(-.019,-.025),(-.027,-.025),(-.031,-.016),(-.014,-.008),(-.006,0),(-.006,.005),(-.007,.008)]
def index(k):
    if k<80:return k//16
    return min(8,5+max(0,(k-104)//12))
def relief(j,k):
    n=16 if j<5 else 12
    a=2*np.pi*(k if j<5 else k-80)/n
    return max(0.,-np.cos(a))**.7
weights=(.08,.18,.38,.60,.83,1.,1.,1.,1.)
targets=np.array([.344,.398,.421,.452,.091])
def widths(v,tri,tag):
    values=[]
    for f in [.2,.22,.24,.3,.34]:
        edges=tri[np.isin(tag,['Sleeve'] if f==.34 else ['Sleeve','Blouse','Bodice'])]
        a=v[edges].reshape(-1,3)
        b=v[np.roll(edges,1,1)].reshape(-1,3)
        z=v[:,2].max()-1.6497*f
        mask=(a[:,2]<z)!=(b[:,2]<z)
        a,b=a[mask],b[mask]
        x=a[:,0]+(z-a[:,2])*(b[:,0]-a[:,0])/(b[:,2]-a[:,2])
        values.append(float(np.ptp(x if f<.34 else x[x>0])))
    return values
