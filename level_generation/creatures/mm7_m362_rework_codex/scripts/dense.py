"""Dense skinned-surface gait audit, including the seam, actual sole, and fixed forefoot/heel landmarks."""
import hashlib,json,yaml
from common import *
rows=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
assert len(rows)==9 and all(r['scale']==91.3 and r['animation']==rows[0]['animation'] for r in rows)
from scipy.spatial import cKDTree
source_skin=Model(Glb(BASE)).primitives[0]
original=source_skin['positions']
face_points=original[(shells(source_skin)==10)&(original[:,1]>1.55)&(original[:,2]>.005)]
assert len(face_points)>25
face_tree=cKDTree(face_points)
result={}
for label,path in [('candidate',OUT),('cook',P/'work/cooked/worlds/mm7/models/mm7_m362.glb'),('old',BASE),('donor',DONOR)]:
    m=Model(Glb(path));names=[n['name'] for n in m.glb.json['nodes']];old=label=='old'
    def joint(s):return names.index('B_'+s.replace(' ','_') if old else 'Bip01 '+s)
    pel=joint('Pelvis' if old else 'Spine');head=joint('Head')
    # The desktop cooker may split the body into several primitives.
    prims=[p for p in m.primitives if p['node']==m.primitives[0]['node']]
    rest=np.concatenate([p['positions'] for p in prims])
    dom=np.concatenate([np.array(m.joints)[p['joints'][np.arange(len(p['weights'])),p['weights'].argmax(1)]] for p in prims])
    eyes=(face_tree.query(rest)[0]<.00015) if label!='donor' else (dom==head)&(rest[:,1]>rest[:,1].max()-.14)&(rest[:,2]>np.median(rest[dom==head,2]))
    assert eyes.sum()>5
    crown=(dom==head)&(rest[:,1]>rest[:,1].max()-.025)
    feet=[];ball=[];heel=[]
    for s in 'LR':
        mask=np.isin(dom,[joint(s+' Foot'),joint(s+' Toe0')])
        feet.append(mask)
        bottom=mask&(rest[:,1]<rest[mask,1].min()+.055)
        ball.append(bottom&(rest[:,2]>=np.percentile(rest[bottom,2],80)))
        heel.append(bottom&(rest[:,2]<=np.percentile(rest[bottom,2],20)))
    knee_joints=[[joint(s+' '+part) for part in ('Thigh','Calf','Foot')] for s in 'LR']
    result[label]={}
    for clip in ['Standing','Walking','Jog']:
        c={'Standing':'stand1','Walking':'walk3','Jog':'run'}[clip] if label=='donor' else clip
        keys=np.array(m.clip_times(c));T=keys[-1];phases=np.unique(np.r_[np.linspace(0,1,481),keys/T]);data=[]
        for phase in phases:
            w=m.world(m.sample(c,T*phase)); ps=m.skinned_positions(w)
            pts=np.concatenate([ps[i][0] for i,p in enumerate(m.primitives) if p['node']==m.primitives[0]['node']])
            flex=[]
            for knee in knee_joints:
                v=np.diff(w[knee,:3,3],axis=0)
                flex.append(np.degrees(np.arccos(np.clip(v[0]@v[1]/np.prod(np.linalg.norm(v,axis=1)),-1,1))))
            data.append([pts[:,1].min(),pts[:,1].max(),pts[eyes].mean(0)[1],pts[crown].mean(0)[1],w[pel,1,3],w[pel,0,3],
                *[pts[mask,1].min() for mask in feet],*[pts[mask,1].min() for mask in ball],*[pts[mask,1].min() for mask in heel],
                *[v for mask in ball for v in pts[mask].mean(0)[[0,2]]],
                *[v for s in 'LR' for v in w[joint(s+' Hand'),:3,3]],*flex])
        a=np.array(data);bounds=lambda x:(1000*np.array([x.min(),x.max()])).round(3).tolist()
        r=dict(duration_s=T,samples=len(phases),stored_keys=len(keys),floor_mm=bounds(a[:,0]),top_mm=bounds(a[:,1]),
            skin_head_travel_mm=round(1000*np.ptp(a[:,2]),2),crown_travel_mm=round(1000*np.ptp(a[:,3]),2),
            pelvis_bob_mm=round(1000*np.ptp(a[:,4]),2),pelvis_lateral_mm=round(1000*np.ptp(a[:,5]),2),
            seam_max_mm=round(1000*np.abs(a[0]-a[-1]).max(),4),feet={})
        for i,s in enumerate('LR'):
            info=dict(knee_flex_deg=np.percentile(a[:,22+i],[0,100]).round(2).tolist(),sole_mm=bounds(a[:,6+i]),toe_mm=bounds(a[:,8+i]),heel_mm=bounds(a[:,10+i]))
            if clip!='Standing':
                stride=([1.89,2.0639] if old else [rows[0]['animation'][k] for k in ['stride_length','run_stride_length']])[clip=='Jog']
                if label=='donor':
                    sys.path.insert(0,str(SHARED/'postprocess'));import stride_audit
                    stride=stride_audit.measure_feet(m,c)  # Its soles use the donor origin, well below y=0.
                # Center each control on its own support interval. The MM7 candidate follows the donor phases.
                center=(.06 if clip=='Walking' else .39)+.5*i
                if label in ('old','donor'):
                    # The old lowest pose can occur during swing. Find actual low, backward-moving support.
                    uniform=np.arange(480)/480
                    h=np.interp(uniform,phases,a[:,6+i]);z=np.interp(uniform,phases,a[:,13+2*i])
                    velocity=(np.roll(z,-1)-np.roll(z,1))*240
                    loaded=(velocity<-.60*stride)&(h<h.min()+max(.025,np.ptp(h)*.20))
                    assert loaded.any()
                    center=np.angle(np.mean(np.exp(2j*np.pi*uniform[loaded])))/(2*np.pi)
                d=(phases-center+.5)%1-.5;active=abs(d)<(.18 if clip=='Walking' else .112)
                z=a[active,13+2*i]+stride*d[active]
                info.update(stride=float(stride),stance_phase_center=round(float(center%1),5),stance_samples=int(active.sum()),ball_foreaft_span_mm=round(np.ptp(z)*1000,3),
                    ball_lateral_span_mm=round(np.ptp(a[active,12+2*i])*1000,3),stance_sole_mm=bounds(a[active,6+i]))
                real_speed=(140 if clip=='Walking' else 280)/91.3
                r['period_at_game_speed_s']=round(stride/real_speed,6) if label!='donor' else float(T)
            r['feet'][s]=info
        result[label][clip]=r
        print(label,clip,r,flush=True)
        if label in ['candidate','cook']:
            assert r['seam_max_mm']<.01 and r['floor_mm'][0]>-2, (label,clip,r)
            assert clip=='Jog' or r['floor_mm'][1]<3
            if clip!='Standing': assert r['skin_head_travel_mm']<85
        axes=['floor','top','upper_face','crown','pelvis_y','pelvis_x','left_sole','right_sole','left_toe','right_toe','left_heel','right_heel','left_ball_x','left_ball_z','right_ball_x','right_ball_z','left_hand_x','left_hand_y','left_hand_z','right_hand_x','right_hand_y','right_hand_z','left_knee_degrees','right_knee_degrees']
        dest=P/'review/gates'/f'{label}-{clip}.csv'
        np.savetxt(dest,np.c_[phases,a],fmt='%.7f',delimiter=',',header=','.join(['phase',*axes]),comments='')
sys.path.insert(0,str(SHARED/'postprocess'))
import bob_audit
for label,path in [('candidate',OUT),('cook',P/'work/cooked/worlds/mm7/models/mm7_m362.glb')]:
    m=Model(Glb(path));names=[n['name'] for n in m.glb.json['nodes']]
    h=names.index('Bip01 Head');pel=names.index('Bip01 Spine');H=m.world(m.sample('Standing',0))[h,1,3]
    for clip,limits in [('Walking',bob_audit.WALK),('Jog',bob_audit.RUN)]:
        check=bob_audit.measure(m,clip,h,pel,H)
        assert limits[0]<=check['bob']<=limits[1],(clip,check)
        result[label][clip]['head_joint_bob']=check
(P/'review/gates/dense.json').write_text(json.dumps(result,indent=2))
(P/'review/gates/dense-source.sha256').write_text(hashlib.sha256(OUT.read_bytes()).hexdigest()+'  export/mm7_m362.glb\n')
