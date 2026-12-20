"""Independent measurements from the test fixture, and assertions for the review packet."""
from audit import *
m=Model(Glb(work/'candidate.glb'))
assert len(keys)<=110 and len(T)<=12000 and set(m.clips)==set(roles)
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
fixed=vertices('Wrap','Hair','Face','Ear','Moustache','Limbus','Eye','Iris','Pupil','Lip')
assert np.all(W[fixed,head]==1) and np.all(W[[marks[j] for j in ('chin','jaw','jaw_angle','chin_tip','chin_arc','jaw_neck')],head]==1)
def joints(r,t):
    b=m.world(m.sample(r,t))
    return b[:len(keys),:3,3]@C.T*1000
def shaft(r,t):
    x=joints(r,t)
    short=unit(x[socket]-x[pole])
    if r=='Attack':return -short,x[pole]-1079.74*short
    return short,x[socket]
def event(r,t):
    axis,tip=shaft(r,t)
    v=(shaft(r,t+1/120)[1]-shaft(r,t-1/120)[1])*.06
    return dict(seconds=t,axis=axis,tip_mm=tip,velocity_m_s=v,speed_m_s=length(v))
events={'Attack':[event('Attack',t) for t in [.65,.75,.85,.95,1,1.053,1.075,1.10,1.133,1.15,1.2]],
        'Cast':[event('Cast',1.055)]}
assert events['Cast'][0]['axis'][1]<-.6
assert events['Attack'][5]['axis'][1]<-.90 and events['Attack'][7]['axis'][0]>.4
assert events['Attack'][5]['velocity_m_s'][0]>8 and events['Attack'][5]['velocity_m_s'][2]<-5
radii={}
for suffix in ('','_R'):
    eye=V[marks["eye"+suffix]]
    def interval(tag):
        a=V[vertices(tag),0]
        a=a[a*eye[0]>0]
        return np.array([a.min(),a.max()])
    opening=interval('Eye')
    pupil=interval('Pupil').mean()
    width=np.ptp(opening)
    radius=np.ptp(interval('Limbus'))
    d=radii['Right' if suffix else 'Left']=dict(width=width,iris_diameter=radius,
         iris_pct=100*radius/width,pupil_offset_pct=100*abs(pupil-opening.mean())/width)
    assert 42<=d['iris_pct']<=50 and d['pupil_offset_pct']<6
def rig_comparison():
    # The second set of centres comes from geometric loops and the aperture at the shoulder.
    # Donors are normalised by the same leg length as the G1 proxy.
    target=[208,216,length(heads[legs[0][1]]-heads[legs[0][0]]),length(heads[legs[0][2]]-heads[legs[0][1]])]
    table={'target':target}
    for donor in ['dookmilitia','guard','lichking']:
        p=capture(donor+' Standing')[0][0]
        table[donor]=length(p[[8,9,11,12]]-p[[7,8,10,11]])
    pose=np.load(work/'Standing.npz')
    x=pose['x'][0]
    v=np.load(work/'Standing_actual.npy')[0]
    anatomical=[];measured=[]
    for s in range(2):
        a,e,h=legs[s]
        anatomical.append(np.vstack([[219*(1-2*s),0,1304],pose['e'][0,s],x[arms[s][2]],x[[a,e,h]]]))
        loops=[np.array(sec['loops'][j])+s*half for j in (0,5,18)]
        loops+=[np.arange(12)+3694+s*459+12*j for j in (0,6,18)]
        measured.append(np.array([v[ids].mean(0) for ids in loops]))
    table.update(standing_solver_centres=anatomical,standing_loop_centres=measured)
    rows=[]
    for a in (0,-90):
        size=(800,804)
        cam=camera(*size,(0,-.08,.853),1.85,a)
        im=bg(picture(size,cam,v*.001))
        draw=ImageDraw.Draw(im)
        for subset,col in [(measured,'#e1ac55'),(anatomical,'#66ecd3')]:
            for side in subset:
                pts=cam[0](side*.001)[:,:2]
                for chain in [pts[:3],pts[3:]]:
                    draw.line([tuple(p) for p in chain],fill=col,width=2)
                for u,w in pts:
                    draw.ellipse([u-4,w-4,u+4,w+4],fill=col)
        rows.append(im)
    plate([('Standing     ·     amber section centres     /     mint shoulder, elbow, wrist, hip, knee and ankle pivots',rows)],folder/'xray.png')
    return table
def verify():
    ref=np.load(work/'Standing_actual.npy')[0]
    result={}
    contact=json.loads((folder/'contact_actual.json').read_text())
    gate=json.loads((folder/'arm.json').read_text())
    mesh=json.loads((folder/'surfaces.json').read_text())
    curves=json.loads((folder/'metrics.json').read_text())
    assert len(mesh['joint_depths_mm'])==30 and min(mesh['joint_depths_mm'].values())>0
    assert all(len(js)==15 for js in gate['chains'].values())
    assert 'PASSED' in (folder/'gait.txt').read_text()
    for r,n in roles.items():
        v=np.load(work/(r+'_actual.npy'),mmap_mode='r')
        w=np.load(work/(r+'_wood.npy'),mmap_mode='r')
        assert len(v)==n+1==contact[r]['frames'] and not contact[r]['hits']
        assert abs(m.clip_times(r)[-1]-n/60)<1e-6
        for arm in gate['clips'][r].values():
            assert arm['hand_in_body_cm']==arm['forearm_in_body_cm']==0
            assert arm['wrist_max_deg']<=60
        d=result[r]=dict()
        # Remove the bind swing of the curved forearm before measuring roll from cuff to wrist.
        q=np.load(work/(r+'.npz'))['r']
        d['forearm_roll_peak_step_deg']=[]
        for s,c in enumerate(rings):
            correction=align(np.array([(1-2*s)*.6,0,-.8]),np.array([1-2*s,1,1])*basis[:,2])
            roll=q[:,c[13]].swapaxes(1,2)@q[:,c[18]]@correction
            peak=np.degrees(Rot.from_matrix(roll).magnitude()).max()
            step=angular(roll)[0]
            d['forearm_roll_peak_step_deg'].append([peak,step])
        if r not in stride and r!='Dead':
            d['standing_entry_mm']=length(ref-v[0]).max()
            assert d['standing_entry_mm']<.01
        if r!='Death':
            d['join_mm']=length(v[-1]-v[0]).max()
            d['staff_join_mm']=length(w[-1]-w[0]).max()
            assert max(d['join_mm'],d['staff_join_mm'])<.01
        if r=='Dead':
            assert np.max(abs(v-np.load(work/'Death_actual.npy')[-1]))<.01
            assert np.max(abs(w-np.load(work/'Death_wood.npy')[-1]))<.01
        if r in ['Attack','Cast','Hit']:
            d['foot_ranges_mm']=[]
            for ids in feet:
                z=v[:,ids,2].min(1)
                d['foot_ranges_mm'].append([z.min(),z.max()])
            assert np.max(np.abs(v[:,feet[1]]-v[0,feet[1]]))<.01
        d['rigid_head_error_mm']=0.
        for i in [0,n//3,n//2,n]:
            sample=m.world(m.sample(r,i/60))
            (skinmesh,_),=m.skinned_positions(sample)
            assert np.max(abs(skinmesh@C.T*1000-v[i]))<.025
            eye=sample[head]
            local=(v[i,fixed]-1000*C@eye[:3,3])@(C@eye[:3,:3]@C.T)
            d['rigid_head_error_mm']=max(d['rigid_head_error_mm'],length(local-(V[fixed]-heads[head])).max())
        assert d['rigid_head_error_mm']<.01
        assert curves[r]['held']==mesh['clips'][r]['held']
    return result
def look():
    probe={}
    for spec in ['40_16','45_20','60_35']:
        frames=json.loads((work/('Look'+spec+'.json')).read_text())
        d=json.loads((work/(spec+'.json')).read_text())['Look'+spec]
        assert len(frames)==d['frames']
        from collections import Counter
        bad=[frames[int(i)] for i in d['hits']]
        probe[spec]=dict(samples=len(frames),failures=len(bad),by_role=Counter(x[0] for x in bad),first=bad[:4])
    assert probe['40_16']['failures']==0
    return probe
if __name__=='__main__':
    data=dict(eyes=radii,events=events,segments_mm=rig_comparison(),gates=verify(),look=look())
    (folder/'proof.json').write_text(json.dumps(data,indent=2,default=lambda v:v.tolist()))
    print('Events',events['Attack'][5],events['Cast'][0])
    print('Look',data['look'])
