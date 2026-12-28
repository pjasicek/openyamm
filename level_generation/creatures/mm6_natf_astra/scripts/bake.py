"""Sample each sculpt onto its matching UV triangles. Save tangent detail, local occlusion and feather coordinates."""
import sys,json,hashlib
from geo import *
from detail import islands
W=P/'work'
D=W/'frozen'

def tri_raster(p, H, W, grow=.02):
    """yields face, rows, cols, barycentrics of the pixels of 2D triangles p (F,3,2) in pixels"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]

def frame(p,uv,n):
    derivatives=np.linalg.solve(uv[:,1:]-uv[:,:1],p[:,1:]-p[:,:1])
    dx,dy=derivatives[:,0],derivatives[:,1]
    t=un(dx[:,None]-n*(dx[:,None]*n).sum(2,keepdims=True))
    b=np.cross(n,t)
    return t,-b*np.sign((b*dy[:,None]).sum(2,keepdims=True))      # dy runs down the image; the game (fs_model.sc) and glTF want green = up
def feather(v,f):
    count,g=islands(v,f)
    out=np.zeros_like(v)
    for j in range(count):
        ok=g==j
        a=v[ok]-v[ok].mean(0)
        _,frame=np.linalg.eigh(a.T@a)
        y,x,t=(a@frame).T
        if t[np.argmax(abs(t))]<0:t=-t
        x-=.002*np.sin(52*t+2*j)
        out[ok]=np.c_[x,t,np.full(len(t),j)]
    return out
def relief(which):
    metrics=json.loads((P/'review/claude/uv.json').read_text())
    assert next(row for row in metrics if row['material']==which)['fragment_without_vanes_pct']<=3, 'UV fragments'
    N=2048          # head and gear are sampled at twice their size
    g=dict(np.load(D/f'geo_{which}.npz'))
    uv=g['uv']*[1,-1]+[0,1]
    p=g['v'][g['f']]
    tn,bn=frame(p,uv,g['n'])
    face=np.full((N,N),-1,'i4')
    coord=np.zeros((N,N,3),'f4')
    for j,r,c,b in tri_raster(uv*N,N,N,grow=1.e-6):
        face[r,c]=j
        coord[r,c]=b
    mask=face>=0
    F=face[mask]
    weights=coord[mask]
    labs=g['lab']
    names=np.unique(labs)
    part=np.searchsorted(names,labs)[F].astype('i2')
    pos=np.zeros((len(F),3),'f4')
    quill=np.zeros_like(pos)
    normal=np.zeros_like(pos); smooth0=np.zeros_like(pos)
    high=np.zeros_like(pos)
    elev=np.zeros(len(F),'f4')
    occ=np.zeros_like(elev)
    for j,label in enumerate(names):
        k=np.where(part==j)[0]
        if not len(k):continue
        model,name=label.split('.',1) if which=='Gear' else ('low',label)
        if name in ['Head','Back','Armour','Lining']:name='Skin'
        if name=='LoinInside':name='Loin'
        v,f,_=Mesh.load(D/f'detail_{model}.npz',[name]).p[name]
        tree=Tree(v,f)
        plume=name.split('.')[0] in ('Cap','Cuff')
        if plume:q=feather(v,f)
        for ix in np.array_split(k,1+len(k)//125000):
            ids=F[ix]
            interp=lambda a:np.einsum('ijk,ij->ik',a[ids],weights[ix])
            point=interp(p)
            n=un(interp(g['n']))
            t=un(interp(tn))
            b=un(interp(bn))
            dist,fid,source,bary,hn=tree.near(point)
            hn=un(hn)
            c=(hn*n).sum(1)
            hn=un(n+ss(.15,.55,c)[:,None]*(hn-n))
            if name in ('Pommel','Eye','Iris','Pupil'):hn=n
            pos[ix]=point; smooth0[ix]=n
            high[ix]=hn
            normal[ix]=np.stack([(hn*a).sum(1) for a in (t,b,n)],1)
            elev[ix]=1000*((source-point)*n).sum(1)
            if plume:quill[ix]=np.einsum('ijk,ij->ik',q[f[fid]],bary)
            # Finite reach avoids shadows cast across the jaw, throat and upper arms.
            if name in ('Eye','Iris','Pupil','Pommel'):continue
            u=un(np.cross(hn,np.where(abs(hn[:,2:])<.9,[0,0,1],[1,0,0])))
            w=np.cross(hn,u)
            reach=.011 if name=='Hair' or label=='Head' else .026
            for i in range(12):
                a=2.39996*i
                s=(i+.5)/12
                direction=hn*np.sqrt(1-s)+(u*np.cos(a)+w*np.sin(a))*np.sqrt(s)
                d,h,_=tree.ray(source+hn*.00026,direction,reach)
                occ[ix]+=np.where(h>=0,ss(reach,0,d),0)/12
        print(label,len(k),np.round(pos[k].min(0),4),np.round(pos[k].max(0),4),flush=True)
    assert np.isfinite(normal).all() and np.isfinite(occ).all()
    np.savez(W/f"bake_{which}.npz",normal0=smooth0,mask=mask,names=names,part=part,pos=pos,quill=quill,normal=normal,high=high,elev=elev,occ=occ)
if __name__=='__main__':
    for name,value in json.loads((D/'manifest.json').read_text()).items():
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==value
    for target in sys.argv[1:]:relief(target)
