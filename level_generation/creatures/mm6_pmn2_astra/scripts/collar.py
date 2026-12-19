"""Check both sides of the actual triangles, including all eight extreme looks."""
from strips import *
import json
assert folder.name=='s3a'
cells=[]
center=[.01,0,1.49]
size=(318,182)
t=tri[:len(surface['tri'])]
# If the lining were missing, a ray could exit through the yoke or see a reversed face.
lining=(surface['tags']=='Lining')&(t.min(1)>=2460)&(t.max(1)<3100)
def depths(q):
    p=np.ascontiguousarray(q,dtype='f')
    w,h=np.multiply(size,2).tolist()
    buf=np.zeros((h,w),'f')
    z=np.full_like(buf,20.)
    clay(w,h,buf.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    return z,buf
stats=[]
for k in range(9):
    q=pose('Standing',0) if not k else frame('Look',(k-1)/2)
    for angle in range(0,360,10):
        im,project=render(q,angle,*size,center,.208,distance=2,eye=eye,mask=slice(0,len(t)))
        if not k:cells.append((im,f'{angle}°'))
        p=project(q)[t]
        p[:,:,:2]*=2
        # Interpolate inverse depth to avoid false reversals on steep triangles.
        p[:,:,2]=-1/p[:,:,2]
        data=np.dstack([p,np.broadcast_to(lining[:,None],t.shape)])
        front,inside=depths(data)
        back,_=depths(data[:,::-1])
        opened=int((back<front-2e-6).sum())
        visible=int((inside>.5).sum())
        if visible or opened:print(k,angle,opened,visible)
        stats.append([k,angle,opened,visible])
panel('collar','Standing     /     neckline at 2 m     ·     10° intervals',cells,6)
(folder/'collar.json').write_text(json.dumps(dict(columns=['look','angle','backfaces','lining'],samples=stats)))
print('collar',len(stats),np.sum(np.array(stats)[:,2:],axis=0))
assert not np.any(np.array(stats)[:,2:])
