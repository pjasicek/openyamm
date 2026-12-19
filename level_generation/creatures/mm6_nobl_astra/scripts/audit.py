"""Candidate readback at keys and interval midpoints. Distances are mm."""
from between import *
from actions import durations,gaits
from gap import gap
from look import look
import csv,json
from scipy.spatial import cKDTree
def coverage():
    # 5 mm by 10 degree cells per the F1 grip gate. Measure the actual grip axis.
    roots=np.array([where['R '+n+'1'] for n in ('Index','Middle','Ring','Pinky')])
    d=unit(roots.mean(0)-where['R Hand'])
    u=socket[:,1]
    h=unit(d-u*(u@d))
    normal=unit(np.cross(h,u))
    if (anchor-roots.mean(0))@normal<0:normal=-normal
    low,high=np.sort((roots-anchor)@u)[[0,-1]]
    long=np.unique([i for digit in s['paths'][6:10] for row in digit for i in row])
    tris=T[np.isin(T,long).any(1)]
    a,b,c=V[tris].transpose(1,0,2)
    samples=np.vstack([a+(b-a)*i/7+(c-a)*j/7 for i in range(8) for j in range(8-i)])-anchor
    ax=samples@u
    rad=length(samples-ax[:,None]*u)
    theta=np.degrees(np.arctan2(samples@normal,samples@h))
    m=(rad>10)&(rad<38)
    cells=np.histogram2d(ax[m],theta[m],bins=(max(4,round((high-low)/5)),10),range=((low,high),(40,140)))[0]
    return np.mean(cells>0)*100
def audit():
    m=Model(Glb(W/'candidate.glb'))
    assert list(m.clips)==list(durations)
    bind=m.world({})
    assert np.max(abs(bind[:-1,:3,:3]-C.T@axes))<1e-5
    assert len(set(keys))==len(keys)<=110
    remap=[]
    for v,_ in m.skinned_positions(bind):
        d,j=cKDTree(V).query(v@C.T*1000)
        assert np.max(d)<.005
        remap.append(j)
    assert len(np.unique(np.concatenate(remap)))==len(V)
    f=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0)
    arm=f[(f>=s['arms']).all(1)]
    base=length(V[arm[:,0]]-V[arm[:,1]])
    fingers=np.unique([j for path in s['paths'][5:] for row in path for j in row])
    results=dict(front_cover_percent=coverage(),joints=len(keys),max_weights=int((wg>0).sum(1).max()),clips={})
    print('grip',results['front_cover_percent'])
    wristrows=[]
    for role,Tend in durations.items():
        a=np.load(W/f'{role}.npz')
        t,x,r=half(a['t'],a['x'],a['r'])
        assert abs(t[-1]-Tend)<1e-6
        if role in gaits or role=='Standing':
            assert np.max(abs(x[-1]-x[0]))<.01 and np.max(abs(r[-1]-r[0]))<1e-5
        elif role=='Dead':
            assert np.max(np.ptp(x,axis=0))<.01 and np.max(abs(x[0]-last))<.01
        else:
            assert np.max(abs(x[0]-rest))<.01 and np.max(abs(r[0]-restR))<1e-5
            if role!='Death':assert np.max(abs(x[-1]-rest))<.01 and np.max(abs(r[-1]-restR))<1e-5
        if role=='Standing':rest,restR=x[0],r[0]
        if role=='Death':last=x[-1]
        bad=0
        contacts=Counter()
        lows=[];gaps=[];stretch=[];grip=[];parity=[]
        for i,time in enumerate(t):
            world=m.world(m.sample(role,float(time)))
            v=skin(x[i],r[i])
            for index,(points,tri) in zip(remap,m.skinned_positions(world)):
                parity.append(np.max(abs(points@C.T*1000-v[index])))
                v[index]=points@C.T*1000
            x[i]=world[:-1,:3,3]@C.T*1000
            r[i]=C@world[:-1,:3,:3]@trans(axes)
            v[len(V):]=blade['v']@world[ids['Sword'],:3,:3].T@C.T+x[i,ids['Sword']]
            for pair in labels[pairs(v)]:contacts['/'.join(pair)]+=1
            gaps.append(gap(v))
            lows.append(v[:,2].min())
            grip.append(np.max(abs((v[fingers]-x[i,ids['Sword']])@r[i,ids['Sword']]-(V[fingers]-anchor))))
            stretch.append(np.percentile(length(v[arm[:,0]]-v[arm[:,1]])/base,99))
        limits={}
        twist_limits={}
        for p,sign,_ in sides:
            d=wrist(x,r,p)
            A,B,F=[ids[p+k] for k in ('UpperArm','Forearm','Hand')]
            X=trans(r[:,A])@r[:,B]
            axis=unit(heads[F]-heads[B])
            twist=trans(swing(axis,mv(X,axis)))@X
            roll=np.rad2deg(np.unwrap(log(twist)@axis))
            twist_limits[p[0]]=[float(roll.min()),float(roll.max()),float(abs(np.diff(roll)).max())]
            for time,(elbow,ext,dev,cuff) in zip(t,d):
                high=35 if role=='Attack' and sign<0 and abs(time-.6)<=.050001 else 25
                okay=12<=elbow<=140 and -18<=dev<=high and abs(ext)<=55 and (ext<=35 or abs(dev)<=15) and cuff<=4
                bad+=int(not okay)
                wristrows.append([role,p[0],time,elbow,ext,dev,cuff,okay])
            limits[p[0]]=np.array([d.min(0),d.max(0)]).round(3).tolist()
        stat=dict(samples=len(t),forearm_roll=twist_limits,wrist_ranges=limits,wrist_fails=bad,contacts=contacts,floor_mm=[min(lows),max(lows)],
                  apron_row_max_mm=np.max(gaps,0).round(2).tolist(),grip_drift_mm=max(grip),arm_p99_max=max(stretch),
                  glb_readback_max_mm=max(parity))
        if role=='Attack':
            for p,sign,_ in sides:
                foot=x[:,ids[p+'Foot']]
                planted=(t>=.36)&(t<=.70) if sign>0 else np.ones(len(t),bool)
                drift=length(foot[planted]-foot[np.argmin(abs(t-.60))]).max()
                stat[p[0]+'_plant_mm']=drift
                assert drift<1,(p,drift)
            mask=np.abs(t*60-np.round(t*60))<.001
            tt,xx,rr=t[mask],x[mask],r[mask]
            S=rr[:,ids['Sword']]@socket
            tip=xx[:,ids['Sword']]+785*S[:,:,1]
            vel=np.gradient(tip,tt,axis=0)/1000
            edge,flat=dot(vel,S[:,:,0]),dot(vel,S[:,:,2])
            slap=np.degrees(np.arctan2(abs(flat),edge))
            cut=(tt>=.45-1e-7)&(tt<=.7+1e-7)
            stat['edge_max']=max(slap[cut])
            stat['contact_mm']=tip[36].round(1).tolist()
            np.savetxt(R/'blade.csv',np.column_stack((tt,tip,length(vel),edge,flat,slap)),fmt='%.5f',delimiter=',',
                       header='seconds,x_mm,y_mm,z_mm,speed_mps,edge_mps,flat_mps,error_deg',comments='')
        results['clips'][role]=stat
        print(role,bad,contacts,np.round(stat['floor_mm'],2),stat['apron_row_max_mm'],round(max(stretch),3),
              round(max(parity),4),round(max(grip),4),stat.get('edge_max',''),flush=True)
    with (R/'wrists.csv').open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['role','side','time','elbow','extension','deviation','cuff','passed'])
        writer.writerows(wristrows)
    checks={}
    for yaw in range(-60,61,5):
        for pitch in [-35,-24,-20,0,20,24,35]:
            h,g=look(rest,restR,yaw,pitch)
            q=pairs(skin(h,g))
            checks[f'{yaw},{pitch}']=len(q)
    print('look',[(k,v) for k,v in checks.items() if v])
    results['turns']=checks
    (R/'rig_gate.json').write_text(json.dumps(results,indent=2))
    assert results['front_cover_percent']>=35
    for name,q in results['clips'].items():
        assert q['glb_readback_max_mm']<.03 and q['grip_drift_mm']<.01,name
        assert not q['contacts'] and not q['wrist_fails'],name
        assert q['floor_mm'][0]>=-20 and q.get('edge_max',0)<=15,name
        assert max(q['apron_row_max_mm'])<=50 and q['arm_p99_max']<=2,name
    assert not sum(checks.values())
if __name__=='__main__':audit()
