"""Front-only vs two-sided at every key, body and club. Expose which surfaces turn inside out."""
from compare_final import *
from collections import Counter

def confirm(screen,f,index,size):
    # The fast rasterizer expands silhouettes by 1e-5 barycentric units.
    # Retest only suspect pixels at full precision without that tolerance.
    xy=[index%size+.5,index//size+.5]
    a,b,c=screen[f].transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    x,y=(xy-a[:,:2]).T
    with np.errstate(divide='ignore',invalid='ignore'):
        w1=(x*v[:,1]-y*v[:,0])/det
        w2=(y*u[:,0]-x*u[:,1])/det
        inside=(w1>=0)&(w2>=0)&(w1+w2<=1)
        z=a[:,2]+w1*u[:,2]+w2*v[:,2]
    allz=z[inside].min(initial=np.inf)
    front=z[inside&(det<0)].min(initial=np.inf)
    return bool(front>allz+25),bool(np.isfinite(allz) and not np.isfinite(front))

def check(l,clips):
    v,b,f,j,w=level_data(l)
    f=np.ascontiguousarray(f,'i4')
    part=lab if not l else np.load(P/'work/levels.npz')[f'body{l}region']
    part=np.r_[part,np.repeat('Club',len(b))]
    edges=np.vstack([f[:,[k,(k+1)%3]] for k in range(3)])
    zed=np.sort(edges,axis=1)
    _,rev,cnt=np.unique(zed,axis=0,return_inverse=True,return_counts=True)
    flipped=np.bincount(rev.ravel(),np.sign(edges[:,1]-edges[:,0]))
    print('level',l,'single edges',sum(cnt==1),'multiple',sum(cnt>2),'directed imbalance',sum(flipped!=0),flush=True)
    # Aim rays every 10 mm, re-centred on the full animated bounds.
    size=266
    z,zf=np.empty((2,size*size),'f4')
    i,ix=np.empty((2,size*size),'i4')
    bc=np.empty((size*size,3),'f4')
    ptr=rast.ptr
    def draw(p,f,z,i):
        rast._l.rast(ptr(p),ptr(f),len(f),size,size,ptr(z),ptr(i),ptr(bc))
    count=Counter()
    bad=Counter()
    for role in clips:
        raw=bg=through=0
        for k,m in enumerate(posed(role)):
            x=body(l,m)
            n=np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])
            for angle,el in [(a,e) for a in range(0,360,60) for e in (-25,15)]+[(0,-60),(0,60)]:
                az,e=np.radians([angle,el])
                d=np.array([np.sin(az)*np.cos(e),-np.cos(az)*np.cos(e),np.sin(e)])
                right=np.array([np.cos(az),np.sin(az),0])
                uv=x@np.array([right,-np.cross(d,right),-d]).T
                uv[:,:2]=uv[:,:2]/10
                uv[:,:2]+=size/2-(uv[:,:2].max(0)+uv[:,:2].min(0))/2
                p=np.ascontiguousarray(uv,'f4')
                assert p[:,:2].min()>0 and p[:,:2].max()<size
                draw(p,f,z,i)
                draw(p,f[n@d>0],zf,ix)
                hit=(i>=0)&(zf-z>25.)
                raw+=hit.sum()
                for h in np.flatnonzero(hit):
                    yes,empty=confirm(uv,f,h,size)
                    through+=yes
                    bg+=empty
                    if yes:
                        print('depth change',role,k,'az',angle,'el',el,'part',part[f[i[h],0]],'face',i[h],'sky',empty)
                        count[part[f[i[h],0]]]+=1
                        bad[i[h]]+=1
        print(l,role,len(posed(role)),raw,through,bg)
    print(count)
    for tri,num in bad.most_common(10):
        print(num,part[f[tri,0]],tri,f[tri],np.vstack((v,b))[f[tri]].round(1).ravel())
if __name__=='__main__':
    assert final
    with (A/'visibility.txt').open('w') as stream:
        sys.stdout=stream
        print('LOD clip keys flagged confirmed_depth_over_25mm confirmed_sky')
        for l in range(4):check(l,roles)
