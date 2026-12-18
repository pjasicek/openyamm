"""Stretch, joint motion and planted stance on the evaluated Blender actions."""
from inputs import paths as sources
from motion import *
m=np.load(work/'motion.npz')
def edges(t):
    e=np.unique(np.sort(np.vstack([t[:,j] for j in [[0,1],[0,2],[1,2]]]),1),axis=0)
    return e,mag(V[e[:,1]]-V[e[:,0]])
armE=edges(T[(T.max(1)>=arm0)&~np.isin(tags,['Nail','Hand'])])
handE=edges(T[np.isin(tags,['Nail','Hand'])])

test=['Head']+[s+' '+k for s in sides for k in ['UpperArm','Forearm','Hand','Foot']]
old=Model(Glb(sources[1]))
new=Model(Glb(work/'candidate.glb'))
def jerk(model,role):
    if role=='Dead':return np.zeros((len(test),2))
    names=[node.get('name') for node in model.glb.json['nodes']]
    J=[names.index(full(k)) for k in test]
    w=np.stack([model.world(model.sample(role,t))[J,:3,:3]
                for t in np.arange(0,max(model.clip_times(role))+.00001,1/48)])
    step=np.stack([np.rad2deg(log(b@trans(a))) for a,b in zip(w,w[1:])])
    return np.stack([mag(step).max(0),mag(np.diff(step,axis=0)).max(0)],1).round(2)
def stretch(v,group):
    e,L=group
    s=mag(v[:,e[:,1]]-v[:,e[:,0]])/L
    return np.round([np.percentile(s,99,axis=1).max(),s.max()],3).tolist()
report={}
for role,end in roles.items():
    v=np.load(work/(role+'_actual.npy'))
    X=m[role+'X']*1000
    R=m[role+'R']
    assert len(X)==2*end+1 and abs(max(new.clip_times(role))-end/30)<.00001

    j0,j1=jerk(old,role),jerk(new,role)
    twist={}
    for s in sides:
        a,b,c=[keys.index(s+' '+k) for k in ['UpperArmMid','Twist','Hand']]
        base=unit(H[s+' Hand']-H[s+' Forearm'])
        turn=[]
        for frame in R:
            rel=frame[a].T@frame[b]
            turn.append(log(swing(rel@base,base)@rel)@base)
        twist[s]=[round(float(np.rad2deg(np.max(abs(np.array(turn))))),2),
                  round(float(np.rad2deg(mag(log(trans(R[:,b])@R[:,c])).max())),2)]

    d=report[role]=dict(seconds=end/30,samples=len(X),arm=stretch(v,armE),hand=stretch(v,handE),
        endpoint_delta_mm=float(mag(v[0]-v[-1]).max()),twist_and_wrist_deg=twist,
        old_new_step_accel_deg={k:[a.tolist(),b.tolist()] for k,a,b in zip(test,j0,j1)})
    if role in ('Standing','Walking','Jog'):
        # Check that the fingertips close towards the palm relative to the bind curl.
        bends=[]
        for s,side in enumerate(sides):
            wrist=side+' Hand'
            h=keys.index(wrist)
            tips=np.array([p[-1] for p in paths[s*5+1:s*5+5]])
            offset=v[:,tips].mean(2)-X[:,h,None]
            local=offset@R[:,h]+H[wrist]
            bends.append((V[tips].mean(1)-local)@hands[s][:,1])
        d['extra_curl_mm']=[float(np.min(bends)),float(np.max(bends))]
        assert min(d['extra_curl_mm'])>0
    caps=[v[:,a:a+48,2].max(1) for a in (arm0,arm0+size)]
    d['peak_difference_mm']=float(abs(caps[0]-caps[1]).max())
    left,right=[keys.index(s+' UpperArm') for s in sides]
    d['shoulder_mm']=float(abs(X[:,left,2]-X[:,right,2]).max())
    gap=np.load(work/(role+'_gap.npy'))
    assert gap.shape==(len(v),162) and gap.min()>0
    d['gap_mm']=[float(gap.min()),float(gap.max())]
    delta=v[:,panel[1,-1,[0,8]]]-v[:,rows[8,[20,28]]]
    d['relative_corner_travel_mm']=np.ptp(delta,axis=0).tolist()
    if role in ('Walking','Jog'):
        assert min(np.ptp(delta[:,:,1],axis=0))>=15
        hips=R[:,0]
        shoulder=R[:,3]
        d['yaw_correlation']=np.corrcoef(hips[:,1,0],shoulder[:,1,0])[0,1]
    if role in ('Standing','Walking'):
        assert gap.max()<=40
        clear=json.loads((review/'contacts.json').read_text())[role]['hands_mm']
        assert 20<=clear[0]<=clear[1]<=50
        # Opposite section centres avoid measuring a fold as an elbow angle.
        def slope(segment):
            return np.rad2deg(np.arctan2(segment[:,:2],-segment[:,2:]))
        angles=[]
        for a in (arm0,arm0+size):
            start=v[:,a+48:a+64].mean(1)
            elbow=v[:,a+116:a+128].mean(1)
            wrist=v[:,a+176:a+188].mean(1)
            angles.append(np.column_stack((slope(elbow-start)-slope(wrist-elbow),slope(wrist-start)[:,0])))
        diff,bend,tilt=np.abs(np.vstack(angles)).T
        d['elbow_difference_deg']=float(diff.max())
        d['forward_deg']=[float(bend.min()),float(bend.max())]
        d['outward_deg']=[float(tilt.min()),float(tilt.max())]
        assert diff.max()<=5 and 10<=bend.min()<=bend.max()<=20
        fit=np.array([stance.widths(q/1000,T,tags) for q in v])
        d['width_range_m']=[fit.min(0).tolist(),fit.max(0).tolist()]
        assert abs(fit-stance.targets).max()<=.02
    if role=='Standing':
        first=v[0]
        d['height_m']=float(np.ptp(first[:,2]))/1000
        d['scale']=249*.699997/d['height_m']
        d['ankles_mm']=mag(X[:,keys.index('L Foot')]-X[:,keys.index('R Foot')])[[0,-1]].tolist()
        assert 150<=d['ankles_mm'][0]<=250
        assert max(d['peak_difference_mm'],d['shoulder_mm'])<=10
        assert 6<=tilt.min()<=tilt.max()<=9
    if role=='Death':
        ratios=[]
        for a in (arm0,arm0+size):
            for start,n in ((64,16),(80,12),(92,12)):
                def diam(p):
                    ring=p[a+start:a+start+n]
                    return mag(ring[n//2:]-ring[:n//2])
                ratios.extend(diam(v[30])/diam(first))
        d['mid_sleeve_diameter_ratio_15']=[float(min(ratios)),float(max(ratios))]
        assert min(ratios)>=.8 and max(ratios)<=1.2
    if role in ('Standing','Walking','Jog','Dead'):assert d['endpoint_delta_mm']<.01
    if role in ('Fidget','Hit','Death'):
        assert mag(v[0]-first).max()<.01
        if role!='Death':assert mag(v[-1]-first).max()<.01
    if role=='Dead':
        z=v[0,rows,2]
        d['skirt_row_max_mm']=z.max(1).round(2).tolist()
        d['hem_mm']=[float(z[-1].min()),float(z[-1].max())]
        assert z[3:].max()<=220 and z[-1].max()<10
        assert np.max(abs(v-np.load(work/'Death_actual.npy')[-1]))<.002
    print(role,d['arm'],d['hand'],twist,d['gap_mm'],d.get('yaw_correlation'),flush=True)
(review/'audit.json').write_text(json.dumps(report,indent=2))
for role,d in report.items():
    assert d['arm'][0]<=2 and d['hand'][1]<=4.5,role
    assert all(t<=90 and w<=60 for t,w in d['twist_and_wrist_deg'].values()),role
