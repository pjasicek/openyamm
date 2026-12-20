from performance import *
tri=np.vstack((T,staff['tri']+len(V)))
tones=np.r_[tone,np.full(len(staff['tri']),.52)]
draft='draft' in sys.argv
def readclip(role):
    name='_skin' if draft else '_actual'
    return np.load(work/(role+name+'.npy'),mmap_mode='r'),np.load(work/(role+('_stick.npy' if draft else '_wood.npy')),mmap_mode='r')
def scene(v,polemesh,yaw,size=(220,280),height=2.23,center=(0,0,.98),pitch=6,dist=0):
    q=np.vstack((v,polemesh))*.001
    cam=camera(*size,center,height,yaw,pitch,dist)
    return bg(render(q,tri,size,cam,tones,aa=1 if draft else 2))
def strip(role):
    q,p=readclip(role)
    phases=np.linspace(0,len(q)-1,7,endpoint=role not in stride).round().astype(int)
    if role=='Attack':phases=[0,24,44,55,63,68,76]
    if role=='Cast':phases=[0,18,36,49,59,63,69]
    rows=[]
    for a in (0,-90,180):
        size=(236,288)
        cells=[]
        view=camera(*size,0,1,a,9)[1]
        points=np.concatenate((q[phases],p[phases]),axis=1).reshape(-1,3)@view.T*.001
        span=max(np.ptp(points[:,0])*size[1]/size[0],np.ptp(points[:,1]))
        at=(points.min(0)+points.max(0))*.5@view
        for i in phases:
            cell=scene(q[i],p[i],a,size,1.15*span,center=at,pitch=9)
            ImageDraw.Draw(cell).text((3,4),f'{i/60:.3f}',font=font(13),fill='white')
            cells.append(cell)
        rows.append((f'{role}    /    {a}°    /    seconds',cells))
    plate(rows,(work if draft else folder)/(role+'.png'))
if __name__=='__main__':
    for role in [k for k in sys.argv[1:] if k!='draft'] or roles:strip(role)
