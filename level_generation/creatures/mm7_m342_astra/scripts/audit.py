"""Motion measurements on the saved actions. Distances in mm unless labelled."""
from bind import *
sys.path.insert(0,str(out/'inputs'))
from mm9_female_scan import run
from contextlib import redirect_stdout
dest=work
if s6:
    out=out/'s6'
    dest=work/'s6'

with (out/'strength.txt').open('w') as stream,redirect_stdout(stream):
    for role,choices in casts.items():
        print(role)
        for choice in choices:
            source,clip=choice.split()
            file=P.parent/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb' if source=='lib' else P.parents[2]/f'assets_source/worlds/mm9/models/mm9_{source}.glb'
            print(source,end=' ')
            run(str(file),[clip])
    for name,file in [('Installed',work/'before_install/mm7_m342.glb'),('Astra',P/'export/mm7_m342.glb' if s6 else work/'candidate.glb')]:
        print(name)
        run(str(file),roles)
data=np.load(work/'motion.npz')
def joint(k):return x[:,keys.index(k)]
arms=edge[edge.min(1)>=first]
def lengths(v):
    return np.linalg.norm(v[...,arms[:,0],:]-v[...,arms[:,1],:],axis=-1)
length=lengths(V)
gate={}
def excursion(p):
    return np.linalg.norm(np.ptp(p,axis=0))
def twist(left,right):
    axis=left-right
    return np.degrees(np.ptp(np.unwrap(np.arctan2(axis[:,1],axis[:,0]))))
suffix='_reimport.npy' if s6 else '_actual.npy'
used=np.unique(T)
base=np.load(dest/('Standing'+suffix))[0,used]
assert len(keys)<=116 and np.all(W[list(face),keys.index('Head')]==1)
for role,f in roles.items():
    x=data[role+'X']*1000
    q=np.load(dest/(role+suffix))
    assert len(x)==len(q)==2*f+1
    contacts=json.loads((dest/(role+'_contacts.json')).read_text())
    assert len(contacts)==len(q)
    h=q[:,used,2].min(1)
    ids=np.array(sorted(face))
    head=keys.index('Head')
    error=np.linalg.norm(q[:,ids]-((V[ids]-H['Head'])@trans(data[role+'R'][:,head])+x[:,head,None]),axis=2).max()
    rate=lengths(q)/length
    delta=np.abs(joint('L UpperArm')[:,2]-joint('R UpperArm')[:,2])
    knees=[]
    for a in sides:
        A,B,F=[joint(a+k) for k in ('Thigh','Calf','Foot')]
        front=(F-A)[:,[0,2]]
        off=(B-A)[:,[0,2]]
        knees.append(abs(front[:,0]*off[:,1]-front[:,1]*off[:,0])/np.maximum(1,np.linalg.norm(front,axis=1)))
    knee=np.max(knees)
    j=sections['folds'][-1]
    opening=np.linalg.norm(q[:,j[0]]-q[:,j[-1]],axis=1)
    peak={}
    for k in ('Pelvis','Spine2','Head','L Hand','R Hand','L Foot','R Foot','Dagger'):
        pos=joint(k)
        speed=np.linalg.norm(np.diff(pos,axis=0),axis=1)*.06
        peak[k]=[float(speed.max()),int(speed.argmax()),float(np.abs(np.diff(speed)).max())]
    stats=dict(half_frames=len(q),intersections=sum(t['pairs'] for t in contacts),
               frames_with_crossing=sum(t['pairs']>0 for t in contacts),floor=[float(h.min()),float(h.max())],
               shoulder=float(delta.max()),knee_mm=float(knee),knee_pct=100*float(knee)/754,
               slit=[float(opening.min()),float(opening.max())],head_mm=float(error),
               arm_p99=float(np.percentile(rate,99,axis=1).max()),arm_max=float(rate.max()),peaks=peak)
    if role=='Fidget':stats['hand_gap']=min(r['gap'] for r in contacts)
    if role!='Dead':
        src=np.load(work/(('Walking' if role=='Walk2' else role)+'0.npz'))
        # peasantf1 lacks thigh nodes. Use pelvis to calf on both sides of that comparison.
        hip='Pelvis' if role in ('Standing','Walking','Walk2') else 'L Thigh'
        def leg(points):
            def length(a,b):return np.mean(np.linalg.norm(points[a]-points[b],axis=-1))
            return length(hip,'L Calf')+length('L Calf','L Foot')
        scale=leg(H)/leg(src)
        travel=excursion(joint('Spine2'))
        source=excursion(src['Spine2'])
        yaw=twist(joint('L UpperArm'),joint('R UpperArm'))
        original=twist(src['L UpperArm'],src['R UpperArm'])
        stats['transfer']=dict(leg_scale=scale,chest_mm=[source,travel],fraction=travel/(scale*source),
                               yaw_deg=[original,yaw])
        assert travel>=.85*source*scale
        assert yaw>=.85*original
    if role in ('Walking','Walk2','Jog'):
        speed=2570 if role=='Jog' else 1280
        # Compare the same sole vertex on consecutive samples after adding world travel.
        shoe=q[:,sorted(feet)].astype(float)
        shoe[:,:,1]-=np.arange(len(shoe))[:,None]*speed/60
        for threshold in (.005,.25):
            grounded=shoe[:,:,2]<threshold
            slide=np.linalg.norm(np.diff(shoe[:,:,:2],axis=0),axis=-1)[grounded[:-1]&grounded[1:]]
            stats[f'step_mm_below_{threshold}mm']=float(slide.max())
            assert slide.max()<(1 if threshold==.005 else 5)
    if role=='Hit':
        span=joint('L Hand')[:,0]-joint('R Hand')[:,0]
        stats['peak_span_s']=float(span.argmax()/60)
        assert f/30<=.75 and stats['peak_span_s']<=.35
    assert stats['knee_pct']<=4
    gate[role]=stats
    print(role,'hits',stats['intersections'],'floor',np.round(stats['floor'],2),'knee %',round(stats['knee_pct'],2),'head',round(error,5),'arm',round(stats['arm_p99'],3),'gap',stats.get('hand_gap'))
    if role in ('Standing','Walking','Walk2','Jog','Dead'):assert abs(q[0,used]-q[-1,used]).max()<.01
    if role in ('Hit','Fidget','Death'):assert abs(q[0,used]-base).max()<.01
    if role in ('Hit','Fidget'):assert abs(q[-1,used]-base).max()<.01
assert np.array_equal(data['WalkingX'],data['Walk2X']) and np.array_equal(data['WalkingR'],data['Walk2R'])
(out/'stage2.json').write_text(json.dumps(gate,indent=2))
assert max(d['head_mm'] for d in gate.values())<.1
assert gate['Standing']['shoulder']<=10
assert max(max(map(abs,d['floor'])) for d in gate.values())<20
assert gate['Fidget']['hand_gap']<=5
assert not any(d['intersections'] for d in gate.values())
