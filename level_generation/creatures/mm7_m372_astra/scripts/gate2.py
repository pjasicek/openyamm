"""Sample the actual GLB through glb_pose. Record every contact witness, including hidden returns."""
from test_pose import *
from motion import knee_clearance
from company import Glb,Model
from review import out,visible_triangles
from scipy.spatial import cKDTree
import json
dest=out/'s2'
m=Model(Glb(clay_path))
readback=np.unique(np.load(work/'corner_indices.npy'),return_index=True)[1]
assert len(readback)==len(V)
assert len(m.joints)==nk<=110
assert [m.glb.json['nodes'][i]['name'] for i in m.joints]==[name(k) for k in keys]
assert np.max(abs(m.world({})[m.joints]@m.inverse_binds-np.eye(4)))<1e-5
assert max(np.count_nonzero(W,axis=1))<=4
def ids_for(labels):
    t=T[np.isin(tags,labels)]
    return np.unique(np.sort(np.stack([t.ravel(),np.roll(t,-1,1).ravel()],1),1),axis=0).T

def stretch(q,labels):
    i,j=ids_for(labels)
    scale=np.linalg.norm(q[:,i]-q[:,j],axis=2)/np.linalg.norm(V[i]-V[j],axis=1)
    return np.round([np.percentile(scale,99),scale.max()],3).tolist()

def motion(role):
    t=np.arange(roles[role]*2+1)/60
    if role=='Hit':t=np.r_[t,.875]
    assert abs(m.clip_times(role)[-1]-t[-1])<1e-5
    a=np.stack([m.world(m.sample(role,s)) for s in t])
    q=np.stack([next(iter(m.skinned_positions(pose)))[0][readback] for pose in a])@C.T*1000
    x=a[:,m.joints][:,:,:3,3]@C.T*1000
    r=C@(a[:,m.joints]@m.inverse_binds)[:,:,:3,:3]@C.T
    assert np.isfinite(q).all()
    return t,q,x,r

def coverage(x,v,full=False):
    bells={}
    for side,s in sides:
        ring=v[side_ids(sec['bell'][3],s)]
        normal=-s*unit(np.cross(ring-ring.mean(0),np.roll(ring-ring.mean(0),-1,0)).sum(0))
        tip=ring[15]-x[keys.index(side+' Hand')]
        bells[side]=dict(down_deg=np.degrees(np.arccos(-normal[2])),normal=normal.tolist(),
                         point_from_wrist_mm=tip.tolist(),views={})
    for a in [0,180,90,-90]:
        scale=2 if full else 1
        counts=np.bincount(visible_triangles(v,a,1500*scale,1800*scale,scale).ravel(),minlength=len(T)+1)[1:]
        for side,s in sides:
            mask=np.isin(T,side_ids(sum(sec['bell'][1:],[]),s)).any(1)&np.isin(tags,['Lining','Sleeve'])
            area=int(counts[mask].sum())
            lining=int(counts[mask&(tags=='Lining')].sum())
            bells[side]['views'][a]=dict(bell_px=area,lining_px=lining,percent=100*lining/area if area else None)
    return bells

def hanging_gate(bells):
    for side in bells.values():
        for angle,view in side['views'].items():
            limit=(45 if abs(angle)==90 else 30) if stage6 else 25
            assert 100*view['lining_px']<=limit*view['bell_px'],view

def standing(x,r,v):
    bells=coverage(x,v,True)
    hanging_gate(bells)
    for side,sn in sides:
        b=bells[side]
        if stage6:
            _,back,z=b['point_from_wrist_mm']
            assert 0<=back<=80 and -450<=z<=-350
        elif stage5:
            _,back,z=b['point_from_wrist_mm']
            assert 60<=back<=150 and -450<=z<=-350
        else:assert b['down_deg']<45 and b['normal'][0]*sn<0
        assert b['point_from_wrist_mm'][1]>0 and b['point_from_wrist_mm'][2]<0
    neck,head=[keys.index(k) for k in ('Neck','Head')]
    for yaw in (0,-60,60):
        for pitch in (0,-20,20):
            pos=x.copy()
            orient=r.copy()
            half=blend(I,rot(Z,yaw)@rot(X,-pitch),.5)
            pos[head]=x[neck]+half@(x[head]-x[neck])
            orient[neck]=half@r[neck]
            orient[head]=half@half@r[head]
            for i,j in hits(skin(pos,orient)):
                pair={tags[i],tags[j]}
                assert not (pair&{'Veil','Roll'} and pair&{'Skin','Face'}),(yaw,pitch,pair)
    return bells

def recoil(t,x,r):
    pitch=[]
    for bone in ('Spine2','Head'):
        R=r[:,keys.index(bone)]
        angle=np.degrees(np.arctan2(R[:,1,2],R[:,2,2]))
        pitch.append(angle-angle[0])
    arms=[]
    for side,s in sides:
        upper=x[:,keys.index(side+' Forearm')]-x[:,keys.index(side+' UpperArm')]
        arms.append(np.degrees(np.arccos(-unit(upper)[:,2])))
    peak=np.argmax(pitch[1])
    rise=[a[peak] for a in arms]
    assert min(rise)>=80 and max(rise)>=110 and pitch[0][peak]>=20 and pitch[1][peak]>=25, (rise,pitch[0][peak])
    return dict(seconds=t[peak],arms_deg=rise,chest_deg=pitch[0][peak],head_deg=pitch[1][peak])

def measure(k):
    t,q,x,r=motion(k)
    # Retain every half-frame speed, including the fractional last interval of Hit.
    tracks=['Pelvis','Spine2','Head','L Hand','R Hand','L Foot','R Foot']
    path=x[:,[keys.index(n) for n in tracks]]
    rates=np.linalg.norm(np.diff(path,axis=0),axis=-1)/np.diff(t)[:,None]/1000
    np.savetxt(dest/(k+'_speeds.csv'),np.c_[t[:-1],rates],fmt='%.5f',delimiter=',',header='seconds,'+','.join(tracks),comments='')
    frames=defaultdict(list)
    for f,v in enumerate(q):
        counts=Counter(group(i,j) for i,j in hits(v))
        for key,n in counts.items():
            if key:frames[key].append((f,n))
    (work/(k+'_contacts.json')).write_text(json.dumps(frames))
    floor=q[:,:,2].min(1)
    results=dict(samples=len(q),seconds=t[-1],floor_mm=[float(floor.min()),float(floor.max())],
                 contacts={key:len(seq) for key,seq in sorted(frames.items())},
                 shoulder_mm=np.max(abs(x[:,keys.index('L UpperArm'),2]-x[:,keys.index('R UpperArm'),2])),
                 arms=stretch(q,['Arm']),hands=stretch(q,['Hand','Nail']),pelvis_range_mm=np.ptp(x[:,0],axis=0).round(2).tolist())
    if k in ('Walk2','Walking','Jog'):
        # Include both wrists' maximum forward and backward travel and maximum separation.
        wrist=x[:,[keys.index(s+' Hand') for s in 'LR'],1]
        swings=np.unique(np.r_[wrist.argmin(0),wrist.argmax(0),abs(wrist[:,0]-wrist[:,1]).argmax()])
        results['swing_views']={int(f):coverage(x[f],q[f],True) for f in swings}
        if not stage6:
            for bells in results['swing_views'].values():hanging_gate(bells)
        gap=knee_clearance(q)
        results['knee_mm']=[gap.min(),gap.max()]
    if k=='Standing':results['bells']=standing(x[0],r[0],q[0])
    if k=='Hit':results['recoil']=recoil(t,x,r)
    head=keys.index('Head')
    residual=mv(r[:,head,None],V[rigid]-H['Head'])+x[:,head,None]-q[:,rigid]
    results['rigid_error_mm']=np.linalg.norm(residual,axis=-1).max()
    for side,sn in sides:
        def pos(k):return x[:,keys.index(side+' '+k)]
        upper,elbow,wrist,mid=[pos(n) for n in ('UpperArm','Forearm','Hand','Middle1')]
        hand=unit(mid-wrist);axis=unit(wrist-elbow)
        swing=np.degrees(np.arccos(np.clip(dot(hand,axis),-1,1)))
        def joint(n):return r[:,keys.index(side+' '+n)]
        def degrees(rotation):return np.degrees(Rotation.from_matrix(rotation).magnitude()).max()
        def step(n):return degrees(joint(n)[1:]@trans(joint(n)[:-1]))
        twist=degrees(joint('Twist')@trans(joint('Forearm')))
        foot=keys.index(side+' Foot')
        u=r[:,foot]@(-Y)
        tilt=np.degrees(np.arcsin(u[:,2].clip(-1,1)))
        sole=region('Sole')
        low=q[:,sole[V[sole,0]*sn>0],2].min(1)
        plant=low<.15
        point=q[:,side_ids(sec['bell'][3],sn)[15]]
        angle=np.degrees(np.arccos(np.clip(-unit(point-(elbow*.45+wrist*.55))[:,2],-1,1)))
        rate=np.linalg.norm(np.gradient(elbow*.45+wrist*.55,t,axis=0),axis=-1)/1000
        slow=(rate<1.5)&(elbow[:,2]>620)
        vel=np.linalg.norm(np.diff(wrist,axis=0),axis=1)/np.diff(t)/1000
        speed=0
        if k in ('Walk2','Walking','Jog'):
            mask=plant[1:]&plant[:-1]
            target=(1.6066 if k=='Jog' else 1.351)/t[-1]
            speed=np.abs(np.diff(pos('Foot')[:,1])[mask]/1000/np.diff(t)[mask]-target).max()
        elif k in ('Standing','Hit','Fidget'):
            speed=np.ptp(pos('Foot'),0).max()/1000
        results[side]=dict(swing_deg=swing.max(),twist_deg=twist,arm_step_deg=step('UpperArm'),
            forearm_step_deg=step('Twist'),peak_m_s=vel.max(),sole_min_mm=low.min(),sole_max_mm=low.max(),
            sole_pitch_deg=np.round([tilt.min(),tilt.max()],2).tolist(),contact_tilt_deg=abs(tilt[plant]).max() if plant.any() else None,
            planted_error=speed,sleeve_deg=angle[slow].max() if slow.any() else None,
            sleeve_min_mm=point[:,2].min(),ankle_range_mm=np.ptp(pos('Foot'),0).round(2).tolist())
        if k=='Fidget':
            ids=region('Hand','Nail')
            sel=ids[sn*V[ids,0]>0]
            cord=region('Cord','Stone')
            gap=np.array([cKDTree(v[cord]).query(v[sel])[0].min() for v in q])
            results[side]['belt_mm']=np.percentile(gap[54:150],[0,50,100]).round(2).tolist()
            results[side]['first_near_s']=t[np.where(gap<22)[0][0]] if np.any(gap<22) else None
    tested=[g for g in frames if set(g.split('/'))&{'Arm','Hand','Nail'} or
        set(g.split('/'))&{'Shoe','Sole','Stocking'} and set(g.split('/'))&{'Skirt','Hem'}]
    print(k,'floor',np.round(results['floor_mm'],2),'contacts',tested,'bell',[round(results[s]['sleeve_deg'] or 0,1) for s in 'LR'],
        'plant',[round(results[s]['planted_error'],3) for s in 'LR'],flush=True)
    assert not tested,(k,tested)
    assert 'Stocking/Underskirt' not in frames and 'Skirt/Sleeve' not in frames
    joins[k]=q[[0,-1]]
    return results

if __name__=='__main__':
    joins={}
    stats={k:measure(k) for k in roles}
    for k,j in joins.items():
        idle=joins['Standing'][0]
        if k in cycles:delta=j[0]-j[1]
        elif k=='Dead':delta=j-joins['Death'][1]
        elif k=='Death':delta=j[0]-idle
        else:delta=j-idle
        stats[k]['join_error_mm']=np.linalg.norm(delta,axis=-1).max()
    (dest/'gates.json').write_text(json.dumps(stats,indent=2,default=float)+'\n')
    assert all(v['join_error_mm']<.1 and v['rigid_error_mm']<.1 for v in stats.values())
    assert stats['Standing']['shoulder_mm']<10
    assert stats['Jog']['pelvis_range_mm'][0]<=30
    assert all(v[s]['sleeve_deg'] is None or v[s]['sleeve_deg']<30 for v in stats.values() for s in 'LR')
    assert .3<=stats['Fidget']['R']['first_near_s']-stats['Fidget']['L']['first_near_s']<=.5
    for role in ('Walk2','Walking','Jog'):
        assert 0<stats[role]['knee_mm'][0]<=stats[role]['knee_mm'][1]<=50
        for side in 'LR':
            assert stats[role][side]['contact_tilt_deg']<10
            assert stats[role][side]['planted_error']/60<.003
    assert all(max(map(abs,v['floor_mm']))<20 for v in stats.values())
    assert all(v['hands'][1]<4.5 and v['arms'][0]<2 for v in stats.values())
    assert all(v[s]['twist_deg']<90 for v in stats.values() for s in 'LR')
    assert all(v[s]['swing_deg']<60 for v in stats.values() for s in 'LR')
