"""Audit half frames on the evaluated Blender skin. Dimensions below are in physical mm."""
from bind import *
from grip import clearance
from outline import curves,hair_edge
s5='s5' in sys.argv
folder=P/('review/s5' if s5 else 'review/s4')
samples_dir=work/'s5' if s5 else work
def evaluated(role):
    return np.load(samples_dir/(role+'_actual.npy' if s5 else 's4_'+role+'.npy'))
from fist import setup,measure
V+=np.load(work/'palm_delta.npy')*1000/scale
meshes=[setup(i) for i in [0,1]]
data=np.load(work/('s5/actions.npz' if s5 else 'motion.npz'))
old=np.load(work/('s5/motion.npz' if s5 else 'old.npz'))
S,L=keys.index('Staff'),keys.index('LeftHand')
hand=T[np.isin(tags,['Nail','Hand'])&(T[:,0]<start+size)]
palm=~np.isin(hand,[v for path in rings[:5] for row in path[1:] for v in row]).any(1)
fingers=np.unique(rings[1:5])
def grip_check(frame):
    dist=clearance(frame,hand,15.5125/scale)*scale
    wrap=[]
    for path in rings[:5]:
        yz=frame[np.ravel(path),1:]-grip[1:]
        y,z=yz[np.linalg.norm(yz,axis=1)<35].T
        wrap.append(15*len(np.unique(np.degrees(np.arctan2(z,y))//15)))
    # The playbook front cover bins use a 5 mm grid along the shaft and 10 degrees around it.
    lo,hi=np.sort([frame[rings[i][1],0].mean()*scale for i in [1,4]])
    bins=round((hi-lo)/5)
    x,y,z=((frame[fingers]-grip)*scale).T
    az=np.degrees(np.arctan2(-y,-z))
    use=(np.hypot(y,z)<15.5125+25)&(np.hypot(y,z)>15.5125-3)
    occupancy=np.histogram2d(x[use],az[use],bins=(bins,10),range=((lo,hi),(40,140)))[0]
    return [dist.min(),dist[palm].min(),100*(occupancy>0).mean(),*wrap]

edges=np.unique(np.sort(np.vstack((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1),axis=0)
def stretch(v,side):
    arm=W[:,[keys.index(side+g) for g in ['Arm','Elbow','ForeArm','Twist','Hand']]].sum(1)>.3
    a,b=edges[arm[edges].all(1)].T
    m=np.linalg.norm(v[:,a]-v[:,b],axis=-1)/(scale*np.linalg.norm(V[a]-V[b],axis=-1))
    return np.percentile(m,99,axis=1).max(),m.max()

def jerk(r,names):
    part=['Head']+[sd+m for sd in sides for m in ['Arm','ForeArm','Hand','Foot']]
    a=r[:,[names.index(k) for k in part]]
    step=Rotation.from_matrix((a[1:]@trans(a[:-1])).reshape(-1,3,3)).as_rotvec().reshape(-1,len(part),3)
    return [round(float(np.rad2deg(np.linalg.norm(u,axis=2).max())),3) for u in (step,np.diff(step,axis=0))]

def delivery(x,names,role):
    def joint(k):return x[:,names.index(k)]
    line=joint('LeftArm')-joint('RightArm')
    yaw=np.rad2deg(np.arctan2(line[:,1],line[:,0]))
    tilt=np.rad2deg(np.arccos(unit(joint('Socket_Staff_Head')-joint('Staff'))[:,2].clip(-1,1)))
    point=joint('Socket_Staff_Head' if role=='Attack' else 'Socket_Palm_R')
    return np.c_[point,yaw,tilt]

# rounded.py stops on the first intersecting pair and records the completed poses.
checks=json.loads((folder/'bind.json').read_text())
assert checks['contacts']=={role:n+1 for role,n in roles.items()} and checks['look']==144
report=dict(bones=len(keys),triangles=len(T),max_weights=int(np.count_nonzero(W,axis=1).max()),
            poses=sum(roles.values())+len(roles),look_poses=len(np.load(samples_dir/'Look_combined.npy',mmap_mode='r')),
            contact_checks=checks['contacts'],clips={})
home=evaluated('Standing')[0]
def mm(v):return round(float(v),5)
def bend_angle(v):
    edge=unit(np.diff(v,axis=-2))
    return mm(np.rad2deg(np.arccos(dot(edge[...,1:,:],edge[...,:-1,:]).clip(-1,1))).max())

def projected_turns(v,rim,hem):
    results={}
    for name,row,angle,_ in curves(rim,hem):
        a=np.radians(angle)
        plane=[[np.cos(a),0],[np.sin(a),0],[0.,1.]]
        results[name]=max(results.get(name,0.),bend_angle(v[...,row,:]@plane))
    return results

hem=s['cape'][-1]+s['hem'][29:29+len(s['cape'][-1])]
report['hair_edge_deg']=projected_turns(V,hair_edge(T,tags,V),[])
report['hem_rest_deg']=projected_turns(V,[],hem)
report['finger_bend_deg']=[bend_angle(V[np.array(rows)[[0,3,6]]].mean(1)) for rows in rings[6:]]
assert max(report['hair_edge_deg'].values())<=35 and max(report['hem_rest_deg'].values())<=30
assert np.max(np.abs(np.array(report['finger_bend_deg'])-[15,25,30,35]))<3

for role,n in roles.items():
    x=data[role+'X']*1000
    r=data[role+'R']
    v=evaluated(role)
    pole_v=np.load(samples_dir/(role+'_combined.npy'),mmap_mode='r')[:,len(V):]
    assert len(v)==n+1
    assert np.allclose(((x[:,S]-x[:,L])[:,None]@r[:,L])[:,0]@basis/scale,grip)
    assert np.allclose(r[:,S,:,2],-r[:,L]@basis[:,0])
    samples=np.array([grip_check((a-b)@m@basis/scale) for a,b,m in zip(v,x[:,L],r[:,L])])
    gap,palm_gap,front,*wrap=samples.min(0)
    floor=v[:,:,2].min(1)
    rod=pole_v[:,:,2].min(1)
    stretch99,maximum=np.max([stretch(v,side) for side in sides],axis=0)
    step=jerk(r,keys)
    entry=dict(seconds=mm(n/60),poses=n+1,floor_mm=[mm(floor.min()),mm(floor.max())],staff_min_mm=mm(rod.min()),
           shaft_min_mm=mm(gap),palm_max_mm=mm(samples[:,1].max()),cover_min_pct=mm(front),wrap_min_deg=list(map(int,wrap)),
           arm_p99=mm(stretch99),arm_max=mm(maximum),step_change_deg=step)
    for side in sides:
        k=keys.index(side+'Hand')
        idx=sides.index(side)
        turns=[measure((a-b)@m@np.diag([1-2*idx,1,1])@basis,meshes[idx])
               for a,b,m in zip(v,x[:,k],r[:,k])]
        entry[side+'_corners']=np.min(turns,axis=0).round(2).tolist()
        print(role,side,np.min(turns),flush=True)
        assert np.min(turns)>=100,(role,side,entry)
        fore=r[:,keys.index(side+'ForeArm')]
        twist=r[:,keys.index(side+'Twist')]
        axis=unit(H[side+'Hand']-H[side+'Elbow'])
        q=Rotation.from_matrix(trans(fore)@twist).as_quat()
        roll=(2*np.rad2deg(np.arctan2(q[:,:3]@axis,q[:,3]))+180)%360-180
        entry[side+'_twist_deg']=mm(abs(roll).max())
        entry[side+'_twist_step_deg']=mm(abs(np.diff(roll)).max())
        assert abs(roll).max()<=90
        if side=='Left' or role!='Cast':
            for digit in digits:
                assert np.allclose(r[:,keys.index(side+digit+'3')],r[:,keys.index(side+'Hand')])
    if role!='Dead':
        if s5:entry['stage4b_step_change_deg']=jerk(old[role+'R'],keys)
        else:entry['installed_step_change_deg']=jerk(old[role][:,:,:,:3],old['names'].tolist())
    if role in ('Attack','Cast'):
        if s5:original=delivery(old[role+'X']*1000,keys,role)
        else:original=delivery(old[role][:,:,:,3]*1000,old['names'].tolist(),role)
        new=delivery(x,keys,role)
        assert len(new)==len(original)
        cols='x_mm,y_mm,z_mm,shoulder_deg,tilt_deg'.split(',')
        labels=['stage4b','stage5'] if s5 else ['installed','astra']
        header=','.join(f'{name}_{c}' for name in labels for c in ['time_s']+cols)
        np.savetxt(folder/(role+'.csv'),np.c_[np.linspace(0,n/60 if s5 else 1.125,n+1),original,np.arange(n+1)/60,new],
                   delimiter=',',fmt='%.6f',header=header,comments='')
        hit=int(new[:,1].argmin())
        entry['peak_s']=mm(hit/60)
        entry['release']=np.round(new[hit],3).tolist()
        entry['feet_drift_mm']=mm(np.abs(x[:,[keys.index(side+'Foot') for side in sides]]-
                                  x[0,[keys.index(side+'Foot') for side in sides]]).max())
        if s5:assert hit==dict(Attack=32,Cast=33)[role]
        assert .53<=hit/60<=.55 and entry['feet_drift_mm']<.01
    if role=='Standing':
        entry['hem_deg']=projected_turns(v,[],hem)
        entry['knee_deg']=max(bend_angle(x[:,[keys.index(side+j) for j in ('UpLeg','Knee','Foot')]]) for side in sides)
        assert max(entry['hem_deg'].values())<=30 and entry['knee_deg']<=8
        entry['ankle_mm']=mm(np.linalg.norm(x[0,keys.index('LeftFoot')]-x[0,keys.index('RightFoot')]))
        entry['shoulder_mm']=mm(abs(x[:,keys.index('LeftShoulder'),2]-x[:,keys.index('RightShoulder'),2]).max())
        assert 180<=entry['ankle_mm']<=260 and entry['shoulder_mm']<10 and abs(rod).max()<.01
    if role in ('Walking','Jog'):
        entry['hem_trail_mm']=mm((v[:,hem,1]-home[hem,1]).max())
        if role=='Walking':assert entry['hem_trail_mm']<=250
    if role=='Death':
        left=np.unique(hand)
        entry['hand_floor_mm']=mm(v[-1,left,2].min())
        if s5:
            right=np.unique(T[np.isin(tags,['Nail','Hand'])&(T[:,0]>=start+size)])
            entry['right_hand_floor_mm']=mm(v[-1,right,2].min())
            assert min(entry['hand_floor_mm'],entry['right_hand_floor_mm'])>=-.01
            assert max(entry['hand_floor_mm'],entry['right_hand_floor_mm'])<1
        entry['prop_motion_after_94_mm']=mm(np.abs(pole_v[94:]-pole_v[-1]).max())
        entry['hand_motion_after_94_mm']=mm(np.abs(v[94:,left]-v[-1,left]).max())
        if s5:assert max(entry['hand_motion_after_94_mm'],entry['prop_motion_after_94_mm'])<.01
    if role=='Dead':
        entry['seam_mm']=mm(np.abs(v-evaluated('Death')[-1]).max())
    elif role in ('Standing','Walking','Jog'):
        entry['seam_mm']=mm(np.abs(v[-1]-v[0]).max())
    else:
        entry['seam_mm']=mm(np.abs(v[[0] if role=='Death' else [0,-1]]-home).max())
    print(role,entry['poses'],'poses, arm p99',entry['arm_p99'],'seam mm',entry['seam_mm'])
    report['clips'][role]=entry
(folder/'gate.json').write_text(json.dumps(report,indent=2))
for k,a in report['clips'].items():
    assert a['shaft_min_mm']>=0 and a['palm_max_mm']<1 and a['cover_min_pct']>=35,(k,a)
    assert min(a['wrap_min_deg'][1:])>=150
    assert a['arm_p99']<2.0 and a['seam_mm']<.01,(k,a)
    assert max(map(abs,a['floor_mm']))<=20 and a['staff_min_mm']>=-.01
