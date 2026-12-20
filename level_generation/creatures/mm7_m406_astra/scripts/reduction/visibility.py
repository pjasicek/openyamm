"""m406 visibility.py, accelerated with the project depth buffer, sampled at every half frame."""
from concurrent.futures import ThreadPoolExecutor
from photos import W, draw, np, unit
D=W/'s5'
d=np.load(D/'mesh_in.npz')
f=d['faces']
k=np.arange(42)+.5
phi=np.arccos(1-2*k/42)
th=np.pi*(1+5**.5)*k
views=[]
for t in np.stack([np.sin(phi)*np.cos(th),np.sin(phi)*np.sin(th),np.cos(phi)],1):
    if t[2]<-.25:continue
    a=[0,0,1] if abs(t[2])<.9 else [1,0,0]
    r=unit(np.cross(a,t))
    views.append(np.stack([r,-np.cross(t,r),-t],1))
def visible(v):
    count=np.zeros(len(f),int)
    tri=np.empty((*f.shape,4),'f')
    tri[:,:,3]=np.arange(len(f))[:,None]
    for view in views:
        q=v@view/.8
        q-=q.min(0)
        w,h=(q[:,:2].max(0)+2).astype(int)
        tri[:,:,:3]=q[f]
        z=np.full((h,w),1e5,'f')
        im=np.full_like(z,-1)
        draw(w,h,im.ctypes.data,z.ctypes.data,len(f),tri.ctypes.data)
        count+=np.bincount(im[im>=0].astype(int),minlength=len(f))>=2
    return count
total=visible(d['verts']*1000)
np.save(D/'rest_visible.npy',total)
print('Rest',len(views),(total==0).sum(),flush=True)
samples=0
with ThreadPoolExecutor(4) as pool:
    for path in sorted((W/'s4').glob('*_actual.npy')):
        for seen in pool.map(visible,np.load(path)):
            total+=seen
            samples+=1
        print(path.stem,samples,'hidden',(total==0).sum(),flush=True)
assert samples==690
np.save(D/'visible.npy',total)
