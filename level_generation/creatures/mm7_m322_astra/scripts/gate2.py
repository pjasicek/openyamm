"""Audit exported GLB world poses at 60 Hz. Distances in mm, angles in degrees."""
from sample import *
sys.path.insert(0,str(C/'claude_shared/postprocess'))
import stride_audit
results=dict(joints=len(keys),triangles=len(T),weights=int(np.count_nonzero(weights,axis=1).max()),
             grip_gap_mm=check(closed()),clips={})
samples=np.load(W/'sampled.npz')
data=np.load(W/'motion.npz')
edge=np.unique(np.sort(np.vstack((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1),axis=0)
part={}
for name,ids in [('arm',region('Arm','Guard','Wrap','Hand','Nail')),('hand',region('Hand','Nail')),
                 ('hair',hair),('breeches',region('Trousers'))]:
    part[name]=edge[np.isin(edge,ids).all(1)].T
def stretch(q,edges):
    i,j=edges
    ref=np.linalg.norm(v[i]-v[j],axis=1)
    rate=np.linalg.norm(q[:,i]-q[:,j],axis=2)/ref
    return [float(np.percentile(rate,99,axis=1).max()),float(rate.max())]
def jump(r):
    delta=r[1:]@r[:-1].transpose(0,1,3,2)
    a=Rotation.from_matrix(delta.reshape(-1,3,3)).as_rotvec().reshape(-1,len(keys),3)*180/pi
    return [float(np.linalg.norm(d,axis=2).max()) for d in (a,np.diff(a,axis=0))]
def limits(a):return [float(a.min()),float(a.max())]
def coords(k):return np.load(W/(k+'_combined.npy'),mmap_mode='r')
def measure(role,n):
    r,x,q=samples[role+'R'],samples[role+'X'],coords(role)
    assert len(q)==n*2+1
    assert np.max(abs(x[::2]*.001-data[role+'X']))<.00001
    floor=q[:,:len(v),2].min(1)
    rod=q[:,len(v):,2].min(1)
    # A rigid palm/shaft transform means the exact BVH and distance tests carry over
    # to every frame. Verify that rigidity for each vertex past the wrist ramp.
    check_ids=np.unique(np.concatenate([row for path in paths for row in path]))
    local=(q[:,check_ids]-x[:,None,J['LeftHand']])@r[:,J['LeftHand']]
    rigid_error=np.max(np.linalg.norm(local-(v[check_ids]-H['LeftHand']),axis=2))
    pole_local=(q[:,len(v):]-x[:,None,J['LeftHand']])@r[:,J['LeftHand']]@basis3
    grip_error=max(rigid_error,np.max(np.linalg.norm(pole_local-pole,axis=2)))
    face_local=(q[:,face]-x[:,None,J['B_Head']])@r[:,J['B_Head']]
    face_error=np.max(np.linalg.norm(face_local-(v[face]-H['B_Head']),axis=2))
    entry=dict(seconds=float(model.clip_times(role)[-1]),frames=len(q),floor_mm=limits(floor),
               staff_mm=limits(rod),head_z=limits(x[:,J['B_Head'],2]),pelvis_x=limits(x[:,0,0]),
               shoulder_tilt=limits(np.degrees(np.arcsin(unit(x[:,J['LeftArm']]-x[:,J['RightArm']])[:,2]))),
               face_rigidity_mm=float(face_error),grip_rigidity_mm=float(grip_error),jump_and_delta_deg=jump(r),
               stretch_p99_max={k:stretch(q,ij) for k,ij in part.items()})
    for sd,s in sides:
        a=angles(r,x,sd)
        u,b,c=[x[:,J[sd+k]] for k in ('Thigh','Shin','Foot')]
        knee=np.degrees(np.arccos(dot(unit(b-u),unit(c-b)).clip(-1,1)))
        twist=r[:,J[sd+'ForeArm']].transpose(0,2,1)@r[:,J[sd+'Twist']]
        entry[sd]=dict(elbow=limits(a[:,0]),deviation=limits(a[:,1]),extension=limits(a[:,2]),off_axis=limits(a[:,3]),
            twist=limits(np.degrees(Rotation.from_matrix(twist).magnitude())),knee=limits(knee),
            knee_frames=[int(knee.argmin()),int(knee.argmax())],sole=limits(q[:,feet[sd],2].min(1)))
    if role=='Dead':
        entry['supports_mm']={k:float(q[0,region(k),2].min()) for k in ('Trousers','Hair','Sole','Hand')}
        assert max(entry['supports_mm'].values())<20
    if role in ('Walking','Jog'):
        stride,contact=stride_audit.measure(model,role)
        entry.update(stride=stride,contact=contact,foot_stride=stride_audit.measure_feet(model,role),
                     both_airborne_above_5mm=int((floor>5).sum()))
    if role in ('Standing','Walking','Jog','Fidget'):
        entry['loop_mm']=float(abs(q[0]-q[-1]).max())
    entry['frame_error']=float(data[role+'err']) if role!='Dead' else 0
    return entry
for role,(_,n) in roles.items():
    row=results['clips'][role]=measure(role,n)
    print(role,'arm,hand',np.round(list(row['stretch_p99_max'].values())[:2],3),'jump',np.round(row['jump_and_delta_deg'],2),
          'grip',round(row['grip_rigidity_mm'],4),'floor',np.round(row['floor_mm'],2),flush=True)
look=coords('Look')
results['look']=dict(yaw_pitch=turns,hair_stretch=stretch(look,part['hair']),
                     width=limits(np.ptp(look[:,hair,0],axis=1)),rest_width=float(np.ptp(v[hair,0])))
results['hold_delta_mm']=float(np.max(abs(coords('Dead')-coords('Death')[-1])))
results['poses']=sum(i['frames'] for i in results['clips'].values())
if 'test' not in sys.argv:
    hits=json.loads((W/'contacts.json').read_text())
    assert all(not a['hits'] and a['count']==len(coords(k)) for k,a in hits.items())
    results['intersections']={k:a['hits'] for k,a in hits.items()}
(W2/'measurements.json').write_text(json.dumps(results,indent=2))
assert results['hold_delta_mm']<.01 and not results['grip_gap_mm']['self_hits']
for k,g in results['clips'].items():
    assert g['frame_error']<1e-6 and g.get('loop_mm',0)<.01
    assert g['floor_mm'][0]>=-20 and (k=='Jog' or g['floor_mm'][1]<=20)
    assert g['staff_mm'][0]>=-.1 and (k not in ('Standing','Dead') or g['staff_mm'][1]<5)
    assert max(g['face_rigidity_mm'],g['grip_rigidity_mm'])<.01
    assert g['stretch_p99_max']['arm'][0]<2 and g['stretch_p99_max']['hand'][1]<4.5
    for sd,s in sides:
        a=g[sd]
        lo,hi=(-20,32) if s>0 else (-18,25)
        assert lo<=a['deviation'][0] and a['deviation'][1]<=hi
        assert max(abs(d) for d in a['extension'])<=55 and a['off_axis'][1]<4 and a['twist'][1]<=90
        assert (s<0 or a['elbow'][0]>=12) and a['elbow'][1]<=140
assert results['clips']['Jog']['both_airborne_above_5mm']>0
print(results['poses'],'poses passed.')
