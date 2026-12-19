"""Audit the evaluated actions. Distances in mm, angles in degrees, time in seconds."""
from motion import *
from grip import clearance
m=np.load(work/'motion.npz')
bind=np.load(work/'actions.npz')['v']*1000
landmarks=json.loads((P/'review/gate.json').read_text())['landmark_vertices']
def length(v):return np.linalg.norm(v,axis=-1)
def edges(mask):
    f=T[mask]
    return np.unique(np.sort(np.vstack([f[:,p] for p in ([0,1],[0,2],[1,2])]),1),axis=0).T
arm=edges((T.max(1)>=4770)&~np.isin(tags,['Nail','Hand']))
hand=edges(np.isin(tags,['Nail','Hand']))
finger=T[(T.min(1)>=5584)&np.isin(tags,['Hand','Nail'])]
def strain(v,e):
    a,b=e
    st=length(v[:,a]-v[:,b])/length(bind[a]-bind[b])
    return np.percentile(st,99,axis=1).max(),st.max()

def occluded(v,p):
    eye=np.array([0,-4000,176000/99.944016])
    tri=np.vstack([v[T[T.max(1)>=4770]],p[pole['tri']]])
    a,b,c=(tri-eye).transpose((1,0,2))
    n=np.cross(b-a,c-a)
    dist=dot(n,a)
    occlusion=[]
    for label in ['eye','eye_R','nose','mouth','mouth_R']:
        d=v[landmarks[label]]-eye
        t=dist/np.where(abs(n@d)<1e-10,np.inf,n@d)
        i=(t>0)&(t<1)
        if not i.any():continue
        hit=t[i,None]*d
        if np.logical_and.reduce([dot(np.cross(y[i]-x[i],hit-x[i]),n[i])>=0
                 for x,y in [(a,b),(b,c),(c,a)]]).any():
            occlusion.append(label)
    return occlusion

def wrap(q):
    # Guard grip gate, fitted to the actual 19 mm shaft rather than the halberd.
    wrap=[]
    for rows in rings[5:]:
        p=q[np.concatenate(rows[1:])]
        x,y,_=p[length(p[:,:2])<35].T
        wrap.append(int(len(np.unique(np.degrees(np.arctan2(y,x))//15))*15))
    return wrap

def cover(q):
    # Front cover between the four finger roots. Sample the skin at 2 mm pitch.
    longids=np.concatenate([np.concatenate(d[1:]) for d in rings[6:]])
    z=np.array([q[d[1]].mean(0)[2] for d in rings[6:]])
    low,high=z.min(),z.max()
    n=round((high-low)/5)
    occ=np.zeros((n,10),bool)
    for t in finger[np.isin(finger,longids).all(1)]:
        a,b,c=q[t]
        count=max(1,int(np.ceil(max(length(a-b),length(a-c),length(b-c))/2)))
        i,j=np.tril_indices(count+1)
        x,y,h=(a+np.outer(i/count,b-a)+np.outer(j/count,c-b)).T
        # The shaft is +Z. The palm is on the outside of the right fist.
        angle=np.degrees(np.arctan2(.933*x-.361*y,-.361*x-.933*y))
        take=(h>=low)&(h<=high)&(angle>=40)&(angle<140)&(np.hypot(x,y)<44)
        occ[np.minimum(n-1,((h[take]-low)/(high-low)*n).astype(int)),((angle[take]-40)/10).astype(int)]=True
    return occ.mean()*100

out={}
standing=np.load(work/'Standing_actual.npy')[0]
fixture=Model(Glb(work/'candidate.glb'))
installed=Model(Glb(root/'assets_source/worlds/mm6/models/mm6_pmn2.glb'))
assert set(roles)==set(fixture.clips)==set(installed.clips)|{'Fidget'}
for k,end in roles.items():
    v=np.load(work/(k+'_actual.npy'))
    p=np.load(work/(k+'_stick.npy'))
    X=m[k+'X']*1000;R=m[k+'R']
    assert len(v)==end+1
    assert abs(max(fixture.clip_times(k))-end/60)<1e-6
    if k!='Fidget':
        assert abs(max(installed.clip_times(k))-end/60)<.01,k
    aa,hh=strain(v,arm),strain(v,hand)
    delta=length(v[0]-v[-1]).max()
    speed=Rotation.from_matrix((R[1:]@trans(R[:-1])).reshape(-1,3,3)).as_rotvec()
    speed=np.rad2deg(speed.reshape(len(R)-1,-1,3))
    fastest=np.unravel_index(length(speed).argmax(),speed.shape[:2])
    d=out[k]=dict(seconds=end/60,frames=len(v),arm_p99_max=aa,hand_p99_max=hh,
         max_step_deg=length(speed).max(),max_step_joint=keys[fastest[1]],max_step_frame=float(fastest[0])/2,
         max_second_difference_deg=length(np.diff(speed,axis=0)).max(),endpoint_delta_mm=float(delta),
         floor_range_mm=[float(v[:,:,2].min()),float(v[:,:,2].min(1).max())],
         staff_low_mm=float(p[:,:,2].min()))
    local=trans(R[:,np.maximum(0,parent)])@R
    steps=Rotation.from_matrix((local[1:]@trans(local[:-1])).reshape(-1,3,3)).magnitude()
    d['max_relative_step_deg']=float(np.degrees(steps.max()))
    if k=='Death':
        d['knee_flex_deg']=[]
        for _,_,thigh,knee,foot in legs:
            u=X[:,knee]-X[:,thigh]
            w=X[:,foot]-X[:,knee]
            bend=np.arccos(np.clip(dot(u,w)/(length(u)*length(w)),-1,1))
            d['knee_flex_deg'].append(float(np.degrees(bend.max())))
        d['first_contact_f']=[float(np.flatnonzero(v[:,i:j,2].min(1)<1)[0]/2)
                              for i,j in [(3316,3512),(2620,3100),(0,2364)]]
        assert min(d['knee_flex_deg'])>=50 and np.all(np.diff(d['first_contact_f'])>0)
    if k=='Dead':
        d['head_floor_mm']=float(v[0,:2364,2].min())
        assert abs(d['head_floor_mm'])<1
        assert np.max(length(v[0]-np.load(work/'Death_actual.npy')[-1]))<.03
    if k=='Fidget':
        d['weight_shift_mm']=float(X[0,hips,0]-X[:,hips,0].min())
        d['world_yaw_deg']=float(Rotation.from_matrix(R[:,head]).as_euler('xyz',degrees=True)[:,2].max())
        d['butt_lift_mm']=float(p[:,:,2].min(1).max())
        assert 30<=d['weight_shift_mm']<=50 and 50<=d['butt_lift_mm']<=80
    # Bring the entire hand back to the grip frame. This tests that thumb, palm
    # and every flexion row stay registered to the shaft throughout all ten clips.
    q=(v-X[:,staff:staff+1])@R[:,staff]
    rigidity=length(q[:,5584:]-(V[5584:]-heads[staff])).max()
    d['grip_rigidity_mm']=rigidity
    d['wrap_deg']=wrap(q[0])
    d['front_cover_pct']=cover(q[0])
    d['shaft_gap_mm']=min(clearance(u[:,[2,0,1]]+[0,-34.06,94],finger,19).min() for u in q)
    d['wrist_deg']=[]
    for s,forward in enumerate([unit(A[30]-A[4]),unit(np.array([-.387,-1.,0.]))]):
        j=hands[s]
        fore=X[:,j]-X[:,limbs[s][4]]
        axis=R[:,j]@forward
        d['wrist_deg'].append(np.degrees(np.arccos(np.clip(dot(axis,fore)/length(fore),-1,1))).max())
    if k in ['Attack','Cast']:
        obscured={f:h for f,(y,w) in enumerate(zip(v,p)) if (h:=occluded(y,w))}
        d['obscured_at_60hz']=obscured
        d['face_clear_pct']=100*(1-len(obscured)/len(v))
        at=fixture.world(fixture.sample(k,.98))
        d['release_axis']=(at[staff,:3,1]@C.T).tolist()
        d['release_socket_mm']=(1000*at[club,:3,3]@C.T).tolist()
        d['nearest_staff_x_in_return_mm']=float(p[59:,:,0].max())
        assert d['release_axis'][1]<-.98
        assert d['nearest_staff_x_in_return_mm']<-200
        assert max(d['max_step_deg'],d['max_relative_step_deg'])<=22
    d['deltoid_mm']=max(float(length(v[:,np.array(cap)[[11,12,13,0,1,2]]]-
               v[:,np.array(section['cape'][-1])[np.arange(6,17,2)*sg]]).max())
               for cap,sg in zip(section['armholes'],[1,-1]))
    if k=='Standing':
        from scipy.spatial import cKDTree
        a,b,c=v[0,T[tags=='Neck']].transpose((1,0,2))
        u,w=np.tril_indices(41)
        neck_points=a[:,None]+(b-a)[:,None]*u[None,:,None]/40+(c-b)[:,None]*w[None,:,None]/40
        collar=cKDTree(neck_points.reshape(-1,3)).query(v[0,[2500,2508,2516]])[0]
        d['collar_left_back_right_mm']=collar.tolist()
        assert np.all(collar<=[20,15,20])
        d['ankles_mm']=length(X[0,legs[0][-1]]-X[0,legs[1][-1]])
        d['offset_mm']=X[0,holes[1][0],0]-X[0,staff,0]
    print(k,'stretch',round(aa[0],3),'grip',round(d['shaft_gap_mm'],3),round(d['front_cover_pct'],1),
          'wrist',np.round(d['wrist_deg'],1),'step',round(d['max_step_deg'],2),'face',d.get('face_clear_pct'))
(review/'metrics.json').write_text(json.dumps(out,indent=2))
for k,d in out.items():
    assert d['deltoid_mm']<=15,k
    assert d['arm_p99_max'][0]<=2 and d['arm_p99_max'][1]<=1.6 and d['hand_p99_max'][1]<4.5,k
    assert min(d['floor_range_mm'])>=-.01 and max(d['floor_range_mm'])<20 and d['staff_low_mm']>=0,k
    assert d.get('face_clear_pct',100)>=80 and d['max_step_deg']<45,k
    assert d['grip_rigidity_mm']<.04 and d['shaft_gap_mm']>=0 and d['front_cover_pct']>=35,k
    if k=='Standing':
        assert 220<=d['ankles_mm']<=280 and 300<=d['offset_mm']<=450
    if k!='Death':assert d['endpoint_delta_mm']<.03,k
    if k in ('Attack','Cast','Hit','Fidget','Death'):
        assert length(np.load(work/(k+'_actual.npy'))[0]-standing).max()<.03,k
    if k in ('Walking','Standing','Jog'):
        assert max(d['wrist_deg'])<=(25 if k=='Jog' else 16),k
for group in ('skin','actual','neutral'):
    report=json.loads((review/f'contact_{group}.json').read_text())
    assert all(not x['hits'] for x in report.values()),group
