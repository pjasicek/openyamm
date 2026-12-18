"""Audit reduced Blender poses. Time in seconds, length in metres, rotation in degrees."""
from motion import *
from scipy.spatial.transform import Slerp
from scipy.spatial import cKDTree
import hashlib,sys
report=P/'review'
d=np.load(work/'bound.npz')
verts,tri,tag,edges,weights=[d[k] for k in ('v','tri','tag','e','W')]
motion=np.load(work/'motion.npz')
collision=json.loads((work/'contacts.json').read_text())
def ids(*tags): return np.unique(tri[np.isin(tag,tags)])
def lengths(q): return np.linalg.norm(q[edges[:,0]]-q[edges[:,1]],axis=1)
L=lengths(verts)
assert L.min()>0
def mask(*tags): return np.isin(edges,ids(*tags)).all(1)
arm=mask('Arm','Cuff','Sleeve')
hand=mask('Hand','Nail')
sole=ids('Sole')
grip=ids('Hand','Nail')
names=['Head']+[k+s for s,_ in sides for k in ['Upper','Fore','Hand','Foot']]
def jerk(m):
    def delta(m): return m[1:]@m[:-1].transpose(0,2,1)
    def peak(m):
        return round(float(np.degrees(np.arccos(np.clip((m.trace(axis1=1,axis2=2)-1)*.5,-1,1))).max(initial=0)),3)
    steps=delta(m)
    return [peak(steps),peak(delta(steps))]
def angles(m,axis):
    rv=Rotation.from_matrix(m).as_quat()
    angle=np.unwrap(2*np.arctan2(rv[:,:3]@unit(axis),rv[:,3]))
    return np.degrees(angle-angle[0])
def sole_probe(q):
    result=[]
    for s in [1,-1]:
        p=q[:,sole[verts[sole,0]*s>0]]
        # Per-foot contact check only. Binding strides come from stride_audit on the export.
        v=np.diff(p[:,:,1],axis=0)*60
        z=np.maximum(p[1:,:,2],p[:-1,:,2])
        speed=[float(np.median(u[h<.014])) for u,h in zip(v,z) if (h<.014).sum()>=3 and np.median(u[h<.014])>0]
        assert len(speed)>=8
        result.append(dict(contacts=len(speed),speed_m_s=round(float(np.median(speed)),4)))
    return result
def peak(data): return [round(float(max(x[j] for x in data.values())),3) for j in (0,1)]
def distances(q):
    p=[q[grip[verts[grip,0]*s>0]] for s in (1,-1)]
    return cKDTree(p[0]).query(p[1])[0].min()*1000
def hashfile(path): return hashlib.sha256(path.read_bytes()).hexdigest()
result=dict(blend_sha256=hashfile(work/'rig.blend'),bones=len(keys),triangles=len(tri),vertices=len(verts),
            bind_nonmanifold=int(d['bad']),bind_intersections=int(d['crosses']),
            max_influences=int((weights>0).sum(1).max()),worst_sum_error=float(abs(weights.sum(1)-1).max()),
            lengths_source_and_fit_m=proportions,clips={})
assert len(tri)<=12000 and not d['bad'] and not d['crosses']
assert len(keys)<=110 and result['max_influences']<=4
assert np.all(weights[ids('Brass','Belt'),0]>.9999)
assert np.all(weights.sum(0)>0) and result['worst_sum_error']<.001
assert not weights[ids('Skin','Neck','Chemise')][:,[i for i,k in enumerate(keys) if k.startswith(('Upper','Counter'))]].any()
mirrors=[(k,k[:-1]+'R') for k in keys if k.endswith('L')]
mirrors.extend((digit+'L'+j,digit+'R'+j) for digit in digits for j in '123')
mirrors.extend((f'Skirt{i}.{j}',f'Skirt{8-i}.{j}') for i in [1,2,3] for j in '123')
result['joint_symmetry_max_mm']=float(max(np.linalg.norm(p[l]*[-1,1,1]-p[r]) for l,r in mirrors for p in (H,B))*1000)
assert result['joint_symmetry_max_mm']<=3
# Confirm that the reduction protected every face, hair and finger triangle.
counts=json.loads((work/'mesh.json').read_text())['material_triangles']
for name in 'Face Brow Eye Lip Lash Ear Pupil Iris Limbus Hair Band Braid Tie Hand Nail'.split():
    assert (tag==name).sum()==counts[name],name
stand0=np.load(work/'Standing.npy')[0]
corpse=np.load(work/'Death.npy')[-1]
for role,(clip,n) in clips.items():
    q=np.load(work/(role+'.npy'))
    assert len(q)==2*n+1==collision[role]['samples']
    r,x=motion[role+'R'],motion[role+'X']
    duration=n/30
    c=dict(seconds=round(duration,6),frames=[0,n],source=clip,contacts=collision[role])
    if clip:
        c['source_seconds']=float(source.clip_times(clip)[-1])
        c['world_copy_max_component_error']=float(motion[role+'err'])
    c['seam_mm']=round(float(1000*max(np.linalg.norm(q[i]-base,axis=1).max() for i,base in
                [(0,q[-1] if role in loop else corpse if role=='Dead' else stand0),
                 (-1,q[0] if role in loop else corpse if role in ('Death','Dead') else stand0)])),4)
    if role in ('Walking','Running'):
        c['feet']=sole_probe(q)
        c['steps_per_min']=round(120/duration,3)
    if role=='Standing':
        gaps=[distances(p) for p in q]
        c['hand_vertex_gap_mm']=[round(float(g),3) for g in [min(gaps),max(gaps)]]
    if role=='Attack':
        # Palm reach along -Y. Measure the metacarpal surface rather than a fingertip.
        palm=grip[(verts[grip,0]<0)&(verts[grip,2]>.85)]
        y=-q[:,palm,1].mean(1)
        c['impact_s']=round(np.argmax(y)/60,5)
        c['palm_reach_m']=round(float(y.max()),4)
    floor=q[:,sole,2].min(1)
    if role in ('Death','Dead'):
        c['settled_mm']={k:round(float(q[-1,ids(k),2].min()*1000),3)
                         for k in ('Sole','Hair','Braid','Hand','Arm','Hem lower')}
        assert max(map(abs,c['settled_mm'].values()))<=20
    c['floor_mm']=[round(float(1000*k),3) for k in (floor.min(),floor.max())]
    c['whole_min_mm']=round(float(q[:,:,2].min()*1000),4)
    c['height_m']=round(float(q[:,:,2].max()),4)
    ratios=np.array([lengths(frame)/L for frame in q])
    c['arm_p99']=round(float(np.percentile(ratios[:,arm],99,axis=1).max()),4)
    c['hand_max']=round(float(ratios[:,hand].max()),4)
    wrist=[]
    for side,s in sides:
        U,F,A=[r[:,keys.index(k+side)] for k in ['Upper','Fore','Hand']]
        h=frames[side][:,0]
        swing_angle=np.degrees(np.arccos(np.clip(((F@h)*(A@h)).sum(1),-1,1)))
        rv=Rotation.from_matrix(F.transpose(0,2,1)@A).as_quat()
        twist=np.degrees(2*np.arctan2(abs(rv[:,:3]@h),abs(rv[:,3])))
        roll=angles(U,B['Upper'+side]-H['Upper'+side])
        wrist.append([swing_angle.max(),twist.max(),abs(np.diff(twist)).max(),abs(np.diff(roll)).max()])
    for k,j in zip(('wrist_swing','forearm_twist','twist_step','upper_roll_step'),np.max(wrist,0)):
        c[k]=round(float(j),3)
    times=np.arange(0,duration+1e-8,1/48)
    c['step_and_change_deg_48hz']={k:jerk(Slerp(np.arange(n+1)/30,Rotation.from_matrix(r[:,keys.index(k)]))(times).as_matrix()) for k in names}
    if clip:
        at=np.arange(0,c['source_seconds']+1e-7,1/48)
        world=np.array([sample(clip,t) for t in at])
        c['source_step_and_change_deg_48hz']={k:jerk(world[:,src[k],:3,:3]) for k in names}
    print(role,'arms/hands',c['arm_p99'],c['hand_max'],'wrist',c['wrist_swing'],c['forearm_twist'],
          'floor',c['floor_mm'],'seam',c['seam_mm'],'step/delta',peak(c['step_and_change_deg_48hz']),
          peak(c['source_step_and_change_deg_48hz']) if clip else '-',c.get('steps_per_min',c.get('impact_s',c.get('hand_vertex_gap_mm',''))))
    result['clips'][role]=c
(report/'gate_s2.json').write_text(json.dumps(result,indent=2)+'\n')
for role,c in result['clips'].items():
    assert not c['contacts']['faults'] and c['seam_mm']<.01,role
    assert c['arm_p99']<=2 and c['hand_max']<=4.5 and c['wrist_swing']<=60 and c['forearm_twist']<=90,role
    assert max(map(abs,c['floor_mm']))<=20 and c['whole_min_mm']>=-20,role
    if role=='Hit': assert c['seconds']<=.75
    if role=='Attack': assert c['impact_s']==.5
    if c['source']:
        step=peak(c['step_and_change_deg_48hz'])
        reference=peak(c['source_step_and_change_deg_48hz'])
        assert all(m<=max(ref+2,1.5*ref) for m,ref in zip(step,reference)),(role,step,reference)
    if role=='Running':
        assert 160<=c['steps_per_min']<=185 and c['world_copy_max_component_error']<1e-6
    elif c['source'] and role!='Hit': assert abs(c['seconds']-c['source_seconds'])<.001
