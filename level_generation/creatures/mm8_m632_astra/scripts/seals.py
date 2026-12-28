"""All-key supplement to see_through.py. Compare first hit to first front hit at play resolution."""
from level_review import *
from bake import raster
from collections import Counter
def welded(l,prop):
    x,f,_,jw,_=buffers(l,prop)
    # Identical position and influences stay sewn for all possible interpolated poses.
    rep=np.unique(x if prop else np.c_[x,jw[0],jw[1]],axis=0,return_inverse=True)[1].ravel()
    tri=rep[f]
    edges=Counter((i,j) for row in tri for i,j in zip(row,np.roll(row,-1)))
    assert all(v==edges[j,i] for (i,j),v in edges.items())
def ray_gap(q,f,pixel,grid):
    # The study rasterizer expands every edge by 1e-5 barycentric units. Retry
    # ambiguous samples at the exact pixel centre in double precision.
    a,b,c=(q[f]-[pixel%grid+.5,pixel//grid+.5,0]).transpose(1,0,2)
    def det(u,v):return u[:,0]*v[:,1]-u[:,1]*v[:,0]
    u,v,w=det(b,c),det(c,a),det(a,b)
    area=u+v+w
    front=(area>0)&(u>=0)&(v>=0)&(w>=0)
    back=(area<0)&(u<=0)&(v<=0)&(w<=0)
    z=u*a[:,2]+v*b[:,2]+w*c[:,2]
    def first(mask):return (z[mask]/area[mask]).min(initial=1e30)
    return first(front)-first(back)
def check(l,prop):
    welded(l,prop)
    counts=[]
    grid=96
    directions=[(j,k) for k in (-25,15) for j in range(0,360,60)]+[(0,-60),(0,60)]
    for clip in clips if not prop else ['Standing']:
        ts,world=worlds(clip)
        if prop:ts=ts[:1]
        bad=hits=peak=retested=0
        for t in ts:
            v,f,n,p=geo(l,clip,t,prop)
            v=v-v.mean(0)
            for az,el in directions:
                a,e=np.radians([az,el])
                d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
                right=np.array([np.cos(a),np.sin(a),0])
                u=np.cross(d,right)
                q=v@np.array([right,u,-d]).T
                q[:,:2]-=q[:,:2].min(0)
                q[:,:2]*=(grid-1)/q[:,:2].max()
                q[:,:2]+=.49
                z,k,_=raster(q,f,grid)
                x,y=q[f[:,1],:2]-q[f[:,0],:2],q[f[:,2],:2]-q[f[:,0],:2]
                face=x[:,0]*y[:,1]>x[:,1]*y[:,0]
                back=(k>=0)&~face[k]
                hits+=np.sum(k>=0)
                if back.any():
                    zf,_,_=raster(q,f[face],grid)
                    fail=(zf-z>25)&back
                    pixels=np.flatnonzero(fail)
                    retested+=len(pixels)
                    gaps=sum(ray_gap(q,f,p,grid)>25 for p in pixels)
                    bad+=gaps;peak=max(peak,gaps)
        counts.append(list(map(int,[len(ts),hits,bad,peak,retested])))
        if bad:print('  ',clip,'keys samples holes peak',counts[-1],flush=True)
    total=np.sum(counts,0)
    print('Bow' if prop else 'Body',l,'sewn all keys',*total[:3],'peak',np.max(counts,0)[3],'retested',total[4],flush=True)
if __name__=='__main__':
    for l in range(8):
        check(l,True);check(l,False)
