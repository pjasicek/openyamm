"""Compact, full-resolution proofs. Only the preview GLB evaluations feed target images."""
from sample import *
from details import tile,sheet
samples=np.load(W/'sampled.npz')
tri=np.load(W/'tris.npz')['tri']
grey=np.r_[tone,np.full(len(staff_tri),.124)]
corner=np.load(W/'corner.npy')
def get(k,f):
    return np.load(W/(k+'_combined.npy'),mmap_mode='r')[f]
def normal(r,q):
    # Transform the exported corner normals by the skinned direction matrix.
    A=(weights@r.reshape(len(keys),9)).reshape(-1,3,3)
    body=unit(np.einsum('nkij,nkj->nki',A[T],corner))
    return np.vstack((body,normals(q,tri[len(T):])))
def posed(k,f,b,center,scale,w,h,dist=0,floor=False,keep=slice(None)):
    q=get(k,f)
    n=normal(samples[k+'R'][f],q)
    im=tile(b,center,scale,w,h,q,tri[keep],n[keep],grey[keep],dist)
    if floor:
        y=h/2+center[2]*scale
        ImageDraw.Draw(im).line((0,y+1,w,y+1),'#738494',1)
    return im

def clips():
    # Time in half frames. Include the hold after impact and the stand1 sections around Fidget4.
    picks={'Standing':[0,30,61,90,120], 'Walking':[0,12,26,43,58], 'Jog':[0,9,17,28,40],
           'Hit':[0,7,13,20,30], 'Fidget':[69,211,239,270,500], 'Death':[0,37,48,58,87],
           'Dead':[0,15,30,45,60]}
    for k,times in picks.items():
        w,h=270,329 if k!='Dead' else 227
        angles=[0,24,90,153,180] if k=='Dead' else [0]*5
        views=[]
        for row in range(3):
            for j,f in enumerate(times):
                clip,t=timing(k,f*.5)
                az=angles[j] if row<2 else (angles[j]-90 if k=='Dead' else 90)
                el=0
                b=basis(az,el)
                q=get(k,f)
                scale=.165 if k not in ('Death','Dead') else .124
                def center(a):
                    lo,hi=(a@b[0]).min(),(a@b[0]).max()
                    return b[0]*((lo+hi)/2)+[0,0,(h/2-9)/scale]
                if row==0:
                    u,ts=mesh(donor,donor.world(donor.sample(clip,t)))
                    u*=1000
                    u[:,2]+=932.78
                    datum=center(u)
                    baseline=h-8
                    if k in ('Death','Dead'):
                        # The unadjusted FHP skirt passes below the donor standing plane.
                        datum[2]-=265
                        baseline-=265*scale
                    im=tile(b,datum,scale,w,h,u,ts,normals(u,ts),np.full(len(ts),.351))
                    ImageDraw.Draw(im).line((0,baseline,w,baseline),'#738494')
                    label=f'{clip}   {t:.2f} s'
                else:
                    if k=='Dead' and row==1:
                        b=basis(az,59)
                        im=posed(k,f,b,[0,545,115],.108,w,h)
                    else:
                        im=posed(k,f,b,center(q),scale,w,h,floor=True)
                    label=f'{k}   {f/60:.2f} s   /   {az}°'
                views.append((label,im))
        sheet('s2/'+k,5,views)
        print(k,flush=True)
def details():
    sheet('s2/turntable',4,[(f'Standing   /   {az}°',
           posed('Standing',0,basis(az),[0,-50,857],.305,331,554,floor=True)) for az in range(0,360,45)])
    sheet('s2/shoulders',3,[(f'{k}   /   {f/60:.2f} s',
          posed(k,f,basis(az,7),samples[k+'X'][f,J['Chest']]+[0,0,13],.54,484,344))
          for k,f,az in [('Standing',0,180),('Walking',37,163),('Jog',23,201),
                         ('Fidget',223,180),('Hit',15,180),('Death',39,165)]])
    views=[]
    for sd,s in sides:
        for i,(k,f,az,el) in enumerate([('Standing',0,-43,12),('Walking',26,5,0),('Jog',10,95,-6)]):
            if s<0:az=[6,-142,-55][i]
            x=samples[k+'X'][f]
            center=x[J['Sword']] if s>0 else x[J['RightMiddle1']]
            views.append((f'{sd}   /   {k}   {f/60:.2f} s',posed(k,f,basis(az,el),center,1.79,447,415)))
    sheet('s2/hands',3,views)
    views=[]
    for sd,s in sides:
        records=[]
        for k in roles:
            a=angles(samples[k+'R'],samples[k+'X'],sd)
            records.extend((row[1],row[2],k,i) for i,row in enumerate(a))
        for mode,record in [('min',min(records)),('max',max(records)),('flex',max(records,key=lambda item:abs(item[1])))]:
            dev,ext,k,i=record
            p=samples[k+'X'][i]
            e,w,m,l,h=[p[J[sd+j]] for j in ('ForeArm','Hand','Middle1','Pinky1','Index1')]
            d=unit(m-w)
            normal=unit(np.cross(d,h-l))
            u=unit(np.cross(normal,d))
            b=np.array([u,d,-normal]) if mode!='flex' else np.array([normal,d,u])
            keep=np.r_[(s*v[T,0].mean(1)>184)&(v[T,2].mean(1)>730),np.full(len(staff_tri),s>0)]
            im=posed(k,i,b,w,1.2,438,423,keep=keep)
            trace=project(np.stack((e,w,m)),b,w)[:,:2]*1.2+[219,211.5]
            ImageDraw.Draw(im).line(list(map(tuple,trace)),fill='#6de7d7',width=2)
            views.append((f'{sd}  {k} {i/60:.2f} s   {dev:+.1f}°   /   {ext:+.1f}°',im))
    sheet('s2/wrists',3,views)
    views=[]
    for k in ('Walking','Jog'):
        x=samples[k+'X']
        a,e,w=[x[:,J['Left'+j]] for j in ('Thigh','Shin','Foot')]
        flex=np.degrees(np.arccos(dot(unit(e-a),unit(w-e)).clip(-1,1)))
        for f,az in [(flex.argmin(),83),(flex.argmax(),83),(flex.argmax(),145)]:
            views.append((f'{k}   /   {f/60:.2f} s    {flex[f]:.1f}°',
                          posed(k,f,basis(az),e[f],.84,434,440,
                                keep=np.flatnonzero((v[T,0].mean(1)>0)&(v[T,2].mean(1)<1000)))))
    sheet('s2/knees',3,views)
    views=[]
    for k in ('Standing','Walking','Jog'):
        q=np.load(W/(k+'_combined.npy'),mmap_mode='r')
        for label,f in [('butt',q[:,len(v):,2].min(1).argmin()),('sole',q[:,:len(v),2].min(1).argmax())]:
            if k=='Standing' and label=='sole':f=60
            low=q[f,len(v):,2].argmin()+len(v)
            center=q[f,low].copy() if label=='butt' else np.array([0,55,0])
            center[2]=135
            az=-13 if label=='butt' else 90
            sc=.80 if label=='butt' else .325
            im=posed(k,f,basis(az),center,sc,424,319,floor=True)
            views.append((f'{k}  {label}   /   {f/60:.2f} s',im))
    sheet('s2/floor',3,views)
    views=[]
    for a,e,d in [(23,42,3000),(96,9,4000),(90,0,5000),(0,84,4000)]:
        b=basis(a,e)
        cen=np.array([0,550,83])
        pts=project(get('Dead',0),b,cen,d)
        scale=min(714/np.max(abs(pts[:,0]))*.49,551/np.max(abs(pts[:,1]))*.49)
        im=posed('Dead',0,b,cen,scale,714,551,d,e==0)
        views.append((f'Dead   {d/1000:.0f} m   /   {a}°   +{e}°',im))
    sheet('s2/grounded',2,views)
def comparison():
    images=[]
    for name in ('mm6_pfem','mm7_m322','mm6_dru1'):
        if name=='mm7_m322':
            im=posed('Standing',0,basis(0),[0,0,875],.385,413,748,4000)
        else:
            m=Model(Glb(R/f'assets_source/worlds/mm6/models/{name}.glb'))
            a,t0=mesh(m,m.world(m.sample('Standing',0)))
            a*=1000
            im=tile(basis(0),[0,0,875],.385,413,748,a,t0,normals(a,t0),np.full(len(t0),.35),4000)
        images.append((name+'   /   Standing    4 m',im))
    sheet('s2/lineup',3,images)
    images=[]
    for i,angle in [(6,0),(7,-25),(10,-84)]:
        hd=master(i)
        im=Image.new('RGB',hd.size,'#2b333d')
        im.paste(hd,mask=hd.getchannel('A'))
        images.append((f'{i:02}   /   master',im.resize((428,428),Image.Resampling.LANCZOS)))
    x=samples['StandingX'][0,J['B_Head']]
    for angle in (0,-25,-84):
        images.append((f'Standing   /   {angle}°    1 m',
                       posed('Standing',0,basis(angle,3),x+[0,4,50],1.22,428,428,1000)))
    sheet('s2/masters',3,images)
    images=[]
    for i,(a,e) in enumerate(turns):
        if abs(a)!=60 or abs(e)!=35:continue
        q=get('Look',i)
        for az in (a,180):
            im=tile(basis(az),[0,9,1507],.648,348,416,q,tri,normals(q,tri),grey)
            images.append((f'{a:+}°   /   {e:+}°   •   view {az}°',im))
    sheet('s2/stress',4,images)
if __name__=='__main__':
    for op in (clips,details,comparison):
        if len(sys.argv)==1 or op.__name__ in sys.argv:op()
