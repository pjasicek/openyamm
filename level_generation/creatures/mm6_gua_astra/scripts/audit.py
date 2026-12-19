"""Stretch, swept shaft, gait, attack timing and world-rotation comparison on the review keys."""
from motion import *
m=np.load(work/'motion.npz')
def edges(t):
    e=np.unique(np.sort(np.vstack([t[:,j] for j in [[0,1],[0,2],[1,2]]]),1),axis=0)
    return e,mag(V[e[:,1]]-V[e[:,0]])
armE=edges(T[(T.max(1)>=arm0)&~np.isin(tags,['Nail','Hand'])])
handE=edges(T[np.isin(tags,['Nail','Hand'])])
final='export' in sys.argv
test=['Head']+[s+' '+k for s in sides for k in ['UpperArm','Forearm','Hand','Foot']]
if final:test.append('Xbase')
def jerk(model,role):
    J=[next(i for i,node in enumerate(model.glb.json['nodes']) if node.get('name')==full(k)) for k in test]
    fps=60 if final else 48
    w=np.stack([model.world(model.sample(role,t))[J,:3,:3] for t in np.arange(0,roles[role]/30+.00001,1/fps)])
    step=np.stack([np.rad2deg(log(b@trans(a))) for a,b in zip(w,w[1:])])
    return np.stack([mag(step).max(0),mag(np.diff(step,axis=0)).max(0)],1).round(2)
old=Model(Glb(work/'s4first/mm6_gua_astra.glb' if final else work/'before_install/mm6_gua.glb'))
new=Model(Glb(P/'export/mm6_gua_astra.glb' if final else work/'candidate.glb'))
if final:baseline=np.load(work/'s4first/motion.npz')
def stretch(v,group):
    e,L=group
    s=mag(v[:,e[:,1]]-v[:,e[:,0]])/L
    return np.round([np.percentile(s,99,axis=1).max(),s.max()],3).tolist()
report={}
for role,end in roles.items():
    v=np.load(work/(role+'_actual.npy' if 'actual' in sys.argv else role+'_skin.npy'))
    X=m[role+'X']*1000
    R=m[role+'R']
    assert len(X)==2*end+1 and abs(max(new.clip_times(role))-end/30)<.00001
    A=R[:,11]@axes[11]@propR.T
    butt=X[:,11]-A@propX
    axis=A[:,:,2]
    blade=A[:,:,0]
    if final:
        # Compare actual shaft centres, since Xbase itself orbits around the grip.
        original=baseline[role+'R'][:,11]@axes[11]@propR.T
        assert np.allclose(butt,baseline[role+'X'][:,11]*1000-original@propX,atol=1e-6,rtol=0)
        assert np.allclose(axis,original[:,:,2],atol=1e-7)
        actor=np.delete(np.arange(len(keys)),[11,12])
        assert np.allclose(X[:,actor],baseline[role+'X'][:,actor]*1000,atol=1e-6,rtol=0)
        assert np.array_equal(R[:,actor],baseline[role+'R'][:,actor])
        if role in ('Standing','Fidget'):assert np.allclose(blade,[-1,0,0],atol=1e-6)
        if role in ('Attack','Attack2','Hit','Death'):
            assert np.allclose(blade[0],[-1,0,0],atol=1e-6)
            if role!='Death':assert np.allclose(blade[-1],[-1,0,0],atol=1e-6)
            else:assert np.allclose(A[-1],m['DeadR'][0,11]@axes[11]@propR.T)
    tip=butt+axis*1440+blade*221
    direct=dot(blade,norm(np.gradient(tip,axis=0)))
    f=np.arange(len(v))/2
    issue={}
    if role in windows:
        for i in np.flatnonzero((f>=5)&(f<=16)):
            if i%2==0:print(role,i/2,'crescent',round(direct[i],3),'reach',round(-tip[i,1]))
        start,stop=(.23,.4) if role=='Attack' else (.13,.50)
        use=(f/30>=start)&(f/30<=stop)
        assert direct[use].min()>0
        issue=dict(peak_forward_s=float(f[np.argmin(tip[:,1])]/30),forward_mm=float(-tip[:,1].min()),
                   leading_dot=direct[use].round(3).tolist(),interval_s=[start,stop])
    grips={}
    for s,side in enumerate(sides):
        t=T[np.isin(tags,['Hand','Nail'])&(np.sign(V[T[:,0],0])==1-2*s)]
        palm=~np.isin(t,np.vstack([p[1:] for p in paths[s*5:s*5+5]])).any(1)
        if not s and role not in windows:continue
        samples=np.arange(len(v)) if s else np.where((f/30>=windows[role][1])&(f/30<=windows[role][2]))[0]
        allg=[]
        for i in samples:
            q=(v[i]-butt[i])@A[i]
            q=q[:,[2,0,1]]+handle
            gap=clearance(q,t,r)
            allg.append([gap.min(),gap[palm].min()])
        grips[side]=dict(samples=len(samples),min_mm=np.min(allg,axis=0).round(4).tolist(),
                         max_mm=np.max(allg,axis=0).round(4).tolist())
    j0,j1=jerk(old,role),jerk(new,role)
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
    oldX=source[role][:,1:25,:,3]
    compare=mag(X[:,1:25]-oldX)
    report[role]=dict(seconds=end/30,samples=len(X),arm=stretch(v,armE),hand=stretch(v,handE),grips=grips,
         loop_delta_mm=float(mag(v[0]-v[-1]).max()),old_vs_new_p50_joint_mm=float(np.median(compare)),
         attack=issue,twist_and_wrist_deg=twist,
         old_new_step_accel_deg={k:[a.tolist(),b.tolist()] for k,a,b in zip(test,j0,j1)})
    print(role,'A/H',report[role]['arm'],report[role]['hand'],'roll',twist,'old/new',j0.max(0),j1.max(0),
          'grip',grips['R']['min_mm'],flush=True)
((P/'review/s4' if final else review)/'motion.json').write_text(json.dumps(report,indent=2))
