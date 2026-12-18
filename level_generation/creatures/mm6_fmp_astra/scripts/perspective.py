"""Depth test horizontal cuts through the iris centres and the resting lip seam."""
from jaw import *
from inputs import Glb,Model
from scipy.spatial import cKDTree
def mesh(name,q):
    if name=='fmp':return q,T,tags
    path=P.parent/f'mm6_{name}_astra'
    a=np.load(path/'work/bound.npz')
    mesh=Model(Glb(path/'export'/f'mm6_{name}_astra.glb')).primitives[1]
    ref=a['v'][a['tri']].mean(1)
    bind=mesh['positions'][:,[0,2,1]]*[1,-1,1]
    f=mesh['triangles']
    pos=np.load(w/f'company/{name}_head.npz')
    assert np.array_equal(f,pos['tri'])
    dist,ids=cKDTree(ref).query(bind[f].mean(1))
    assert dist.max()<.00001,(name,dist.max(),a['v'].max(),bind.max())
    return pos['v']*1000,f,a['tag'][ids]

def span(v,t,g,h):
    tri=v[t]
    m=(tri[:,:,2].min(1)<h)&(tri[:,:,2].max(1)>=h)
    s=sections(tri[m],h)
    x=np.arange(s[:,:,0].min(),s[:,:,0].max(),.05)
    a,b=s.transpose(1,0,2)
    u=(x-a[:,0,None])/(b-a)[:,0,None]
    d=np.where((u>=0)&(u<=1),a[:,1,None]+u*(b-a)[:,1,None],-np.inf)
    ok=np.isin(g[m][d.argmax(0)],['Face','Lip','Eye','Iris','Brow','Lash','Limbus','Pupil'])&np.isfinite(d.max(0))
    return round(np.ptp(x[ok]),2)
def pose(name,v,t,g,metres,angle):
    eye,lip=[v[np.unique(t[g==k])].mean(0) for k in ['Iris','Lip']]
    center=np.array([0,-18,eye[2]-12])
    a=np.deg2rad(angle)
    across=np.array([np.cos(a),np.sin(a),0])
    cam=center+metres*1000*np.array([np.sin(a),-np.cos(a),0])
    cam[2]=eye[2]
    forward=(center-cam)/np.linalg.norm(center-cam)
    up=np.cross(across,forward)
    def project(p):
        x,y,h=((p-cam)@np.array([across,forward,up]).T).T
        return np.stack([x/y,1/y,h/y],-1)*1080/(2*np.tan(np.pi/6))
    p=project(v)
    widths=np.array([span(p,t,g,project(point)[2]) for point in (eye,lip)])
    return dict(widths=widths.tolist(),ratio=round(widths[1]/widths[0],4),center=center.tolist(),camera=cam.tolist())
def check(q):
    results={}
    for name in ['pfem','fmp','pman']:
        model=mesh(name,q)
        for d in [1,1.5]:
            for a in [0,-25,25]:
                r=pose(name,*model,d,a)
                print(name,d,a,r['widths'],r['ratio'])
                results[f'near_{name}_{d}_{a}']=r
    # Hair softens the transition on the left side of the eye line in 06.
    master=(834-434)/(862-417)
    for d in [1,1.5]:
        r=results[f'near_fmp_{d}_0']
        old=np.load(src/'Standing_actual.npy',mmap_mode='r')[0]
        r['old_ratio']=pose('fmp',old,T,tags,d,0)['ratio']
        assert r['ratio']>r['old_ratio']
        r['master_ratio']=master
        r['passes_front']=bool(r['ratio']>=max(master,results[f'near_pman_{d}_0']['ratio'],results[f'near_pfem_{d}_0']['ratio']))
        # Project the two allowed 06 extents at fixed depth onto the lip scanline.
        c=np.array(r['camera'])
        f=np.array(r['center'])-c
        f/=np.linalg.norm(f)
        lip=q[np.unique(T[tags=='Lip'])].mean(0)
        limits={}
        for y in [-87,-72,-57,-40]:
            point=c+(lip-c)*((y-c[1])/(lip[1]-c[1]))
            row=projected(point[None,:])[0,1]
            L,R=edges(V[tissue],row)
            width=((R-L)/3.35+4)/np.cos(np.pi/60)
            projected_width=width*1080/(2*np.tan(np.pi/6)*((point-c)@f))
            limits[y]=dict(z=point[2],max_width_mm=width,max_ratio=projected_width/r['widths'][0])
        r['same_depth_limits']=limits
    (out/'perspective.json').write_text(json.dumps(results,indent=2))
def user_camera():
    from scipy.optimize import least_squares
    marks=json.loads((w/'mesh.json').read_text())['landmark_vertices']
    pts=dict(eye_R=[131,222],eye=[216,222],corner_R=[145,310],corner=[204,310],
             nose=[174,268],seam=[174,311],chin=[175,361],brim=[193,131])
    def project(p):
        d,angle,cx,h,focal,tilt=p
        a=np.deg2rad(angle)
        b=np.deg2rad(tilt)
        perp=V[:,0]*np.sin(-a)+(V[:,1]+18)*np.cos(a)
        depth=d+perp*np.cos(b)-(V[:,2]-h)*np.sin(b)
        px=175.5+focal*((V[:,0]*np.cos(a)+(V[:,1]+18)*np.sin(a))-cx)/depth
        py=208.5-focal*((V[:,2]-h)*np.cos(b)+perp*np.sin(b))/depth
        return np.array([px,py]).T
    def err(p):
        pix=project(p)
        diff=(pix[[marks[k] for k in pts]]-np.array(list(pts.values()))).ravel()
        return np.r_[diff,pix[:,1].min()-33,
                     pix[np.unique(T[tags=='Crown']),0].min()-60,pix[np.unique(T[tags=='Crown']),0].max()-281]
    fit=least_squares(err,[850,-1,0,1510,1040,8],bounds=([420,-6,-12,1480,550,0],[2000,6,12,1550,2600,26]))
    print(pts,fit.x,fit.fun.round(1))
    (out/'camera.json').write_text(json.dumps(dict(fit=fit.x.tolist(),picks=pts,residuals=fit.fun.tolist()),indent=2))
if __name__=='__main__':
    check(np.load(w/'Standing_actual.npy')[0])
    user_camera()
