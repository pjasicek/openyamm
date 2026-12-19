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
town=Model(Glb(sources[0]))
new=Model(Glb(work/'candidate.glb'))
def jerk(model,role):
    if role=='Dead':return np.zeros((len(test),2))
    names=[node.get('name') for node in model.glb.json['nodes']]
    if model is town:
        J=[6,17,18,19,30,9,10,11,26]
        role='die1'
    else:J=[names.index(full(k)) for k in test]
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

    j0,j1=jerk(town if role=='Death' else old,role),jerk(new,role)
    twist={}
    for s in sides:
        a,b,c=[keys.index(s+' '+k) for k in ['UpperArm','Forearm','Hand']]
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
    caps=[v[:,a:a+48,2].max(1) for a in (arm0,arm0+size)]
    d['peak_difference_mm']=float(abs(caps[0]-caps[1]).max())
    d['shoulder_mm']=float(abs(X[:,7,2]-X[:,15,2]).max())
    if role=='Standing':
        first=v[0]
        d['height_m']=float(np.ptp(first[:,2]))/1000
        d['scale']=253*.699997/d['height_m']
        d['ankles_mm']=mag(X[:,12]-X[:,20])[[0,-1]].tolist()
        vec=X[:,[13,21]]-X[:,[12,20]]
        d['toe_out_deg']=np.rad2deg(np.arctan2(abs(vec[:,:,0]),-vec[:,:,1])).max(0).tolist()
        d['sleeve_width_mm']=float(np.ptp(v[:,list(parts('Sleeve')),0],axis=1).max())
        assert np.all((mag(X[:,12]-X[:,20])>=200)&(mag(X[:,12]-X[:,20])<=270))
        assert max(d['toe_out_deg'])<=15 and d['sleeve_width_mm']<=505
    if role=='Walking':
        yaw=np.rad2deg(np.arctan2(R[:,[0,3],1,0],R[:,[0,3],0,0]))
        d['pelvis_and_shoulders_yaw_range_deg']=np.ptp(yaw,axis=0).tolist()
        d['yaw_correlation']=float(np.corrcoef(yaw.T)[0,1])
        assert d['yaw_correlation']<0
    if role in ('Walking','Jog','Hit','Dead'):
        d['finger_flexion_deg']={}
        for i,s in enumerate(sides):
            curls=[]
            for digit in digits[1:]:
                # Sum hinge rotations in the mirrored palm frame, excluding abduction.
                a=keys.index(s+' '+digit+'1')
                rel=trans(R[:,[parent[a],a,a+1]])@R[:,a:a+3]
                local=hands[i].T@rel@hands[i]
                curls.append(float(np.rad2deg(np.arctan2(-local[:,:,1,2],local[:,:,1,1]).sum(1)).max()))
            d['finger_flexion_deg'][s]=curls
            assert np.all(np.diff(curls)>0)
    if role=='Death':
        d['settle']={}
        for i,s in enumerate(sides):
            sign=1-2*i
            shoulder,elbow,wrist=X[-1,7+i*8:10+i*8]
            u=elbow-shoulder
            arm=float(np.rad2deg(np.arctan2(sign*u[0],-u[1])))
            bend=float(np.rad2deg(np.arccos(unit(u)@unit(wrist-elbow))))
            toe=X[-1,13+i*8]-X[-1,12+i*8]
            foot=float(np.rad2deg(np.arctan2(sign*toe[0],toe[2])))
            turn=float(np.rad2deg(np.arctan2(R[-1,5,0,1],R[-1,5,0,0])))
            # Track the final contact vertex through the last third and after hand touchdown.
            def drift(indices,start):
                a=v[start:,[k for k in indices if V[k,0]*sign>0]]
                t=a[:,a[-1,:,2].argmin(),:2]
                return float(mag(t-t[-1]).max())
            heel=drift(sole[i],59)
            palm=drift(parts('Hand','Nail'),80)
            d['settle'][s]=dict(arm_from_body_deg=arm,elbow_bend_deg=bend,toe_out_deg=foot,
                head_turn_deg=turn,heel_pivot_drift_mm=heel,hand_drift_mm=palm)
            assert abs(arm-[40,70][i])<3 and heel<1 and palm<1
        assert d['settle']['L']['elbow_bend_deg']>d['settle']['R']['elbow_bend_deg']>0
        assert d['settle']['L']['toe_out_deg']>d['settle']['R']['toe_out_deg']>0
    if role=='Dead':
        last=np.load(work/'Death_actual.npy',mmap_mode='r')[-1]
        d['death_end_delta_mm']=float(abs(v-last).max())
        assert d['death_end_delta_mm']==0
    if role in ('Standing','Walking','Jog','Dead'):assert d['endpoint_delta_mm']<.01
    if role in ('Hit','Fidget','Death'):
        assert mag(v[0]-first).max()<.01
        if role!='Death':assert mag(v[-1]-first).max()<.01
    print(role,'A/H',d['arm'],d['hand'],'roll',twist,'old/new',j0.max(0),j1.max(0),
          'cap heights',round(d['peak_difference_mm'],2),flush=True)
(review/'motion.json').write_text(json.dumps(report,indent=2))
for k,d in report.items():
    assert d['arm'][0]<=2 and d['hand'][1]<=4.5
    assert all(t<=90 and w<=60 for t,w in d['twist_and_wrist_deg'].values())
    if k in ('Standing','Walking','Fidget'):assert max(d['shoulder_mm'],d['peak_difference_mm'])<=10
