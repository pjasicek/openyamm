"""Measure skinned landmarks and both boots over closed cycles at the actual three tiers' movement speeds."""
from common import *
import hashlib,json,yaml
sys.path.insert(0,str(SHARED/'postprocess'))
import stride_audit,gait_audit

out=ROOT/'review/head_bob'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'installed':'7fd95239ed5d5300a9f4c9c92533929331df705135e643e93131df022b85ef96',
 'donor':'a6fba9e49d881ba3391bf56b608d578a636562fd94e67d3909d8d04bb9b9ce83','candidate':sha(EXPORT)}
paths={'installed':BODY,'donor':DONOR,'candidate':EXPORT}
assert expected['candidate']==sha(ROOT/'work/stage/source/worlds/mm6/models/mm6_fgt.glb')
models={k:Model(Glb(v)) for k,v in paths.items()}; inputs={k:{'path':str(v),'sha256':sha(v)} for k,v in paths.items()}
assert all(inputs[k]['sha256']==expected[k] for k in paths)
metrics={k:{} for k in paths};gaits=('Walking','Running','Sprint')
speed={}
for ruleset in ('standard','maw'):
    rates=gait_audit.monster_speeds(ruleset);hurry=gait_audit.hurry_multipliers()
    for tier in 'ABC':
        name='FighterLeath '+tier
        for role,mul in [('wander',1),('chase',hurry[name])]:speed[f'{ruleset}/{tier}/{role}']=min(1000,rates[name]*mul)/122.8
bootdata={};comparison={}
def geometry(m,donor):
    n=names(m.glb);p=m.primitives[0];rest=p['positions']; H=np.ptp(rest[:,1]); ymin=rest[:,1].min()
    indices=np.unique(rest.round(6),axis=0,return_index=True)[1]
    inds=indices[np.argsort(indices)];u=rest[inds]
    height=(u[:,1]-ymin)/H;midX=(rest[:,0].min()+rest[:,0].max())*.5
    def pick(mask):
        result=inds[mask];assert len(result)>2;return result
    # Geometric slices exclude the arms and preserve the same material landmarks across the new seams.
    regions=[pick(height>.988),pick((height>.705)&(height<.805)&(abs(u[:,0]-midX)<.10*H)),
             pick((height>.546)&(height<.586)&(abs(u[:,0]-midX)<.07*H))]
    boots=[]
    for side in (1,-1):
        ids=pick((height<.14)&(side*(u[:,0]-midX)>0))
        ids=ids[np.lexsort(rest[ids].round(6).T)]
        boots.append((ids,rest[ids,2]>np.quantile(rest[ids,2],.70)))
    st=m.world(m.sample('stand' if donor else 'Standing',0)); ps=m.skinned_positions(st)[0][0]
    head=n.get('B_Head',n.get('Bip01 Head'));up=np.linalg.solve(st[head,:3,:3],[0,1,0])
    return regions,boots,head,up,np.ptp(ps[:,1])
def support_slip(points,phase,stride,ground=0,threshold=.003):
    # Identical vertex, consecutive loaded instants, including a contact that spans the clip seam.
    pts=np.concatenate([points[:-1],points]);ph=np.r_[phase[:-1],phase+1]
    horizontal=pts[:,:,[0,2]].copy();horizontal[:,:,1]+=stride*ph[:,None]
    contact=pts[:,:,1]<ground+threshold
    start=horizontal[0].copy();worst=0.
    for i in range(1,len(ph)):
        start[~contact[i-1]|~contact[i]]=horizontal[i,~contact[i-1]|~contact[i]]
        if contact[i].any():worst=max(worst,np.linalg.norm((horizontal[i]-start)[contact[i]],axis=1).max())
    return float(worst*1000)
installed_height=geometry(models['installed'],False)[-1]
for gait in gaits:
    clips={k:(('walk' if gait=='Walking' else 'run') if k=='donor' else gait) for k in paths}
    durations={k:max(m.clip_times(clips[k])) for k,m in models.items()}
    phases=np.unique(np.clip(np.r_[np.linspace(0,1,513),*[np.asarray(m.clip_times(clips[k]))/durations[k] for k,m in models.items()]],0,1))
    for label,m in models.items():
        dur=durations[label]; clip=clips[label]; donor=label=='donor'
        (regions,boots,head,up,H)=geometry(m,donor)
        stand=m.world(m.sample('stand' if donor else 'Standing',0))
        standing_floor=m.skinned_positions(stand)[0][0][:,1].min()
        rows=[];feet=[]
        for phase in phases:
            w=m.world(m.sample(clip,phase*dur));p=m.skinned_positions(w)[0][0];axis=w[head,:3,:3]@up
            rows.append([np.mean(p[ix,1]) for ix in regions]+[np.degrees(np.arctan2(axis[2],axis[1]))])
            feet.append([p[ix] for ix,toe in boots])
        series=np.array(rows);track=[np.stack([f[i] for f in feet]) for i in range(2)]
        if not donor:
            bootdata[label]=track
        if donor:
            # MM9's raw skeleton origin sits at the pelvis. Use the donor binding's own authored strides.
            actors=yaml.safe_load((ROOT.parents[2]/'assets_dev/worlds/mm9/models/actors.yml').read_text())['actors']
            donor_row=next(a for a in actors if 'highwayman' in a['model'].lower() and 'stride_length' in a.get('animation',{}))
            anim=donor_row['animation'];stride=anim['stride_length' if clip=='walk' else 'run_stride_length']
        else:
            binding=yaml.safe_load((BEFORE/'actors_entries.yml' if label=='installed' else ROOT/'integration/mm6_actors.yml').read_text())[0]['animation']
            stride=binding['stride_length' if gait=='Walking' else 'sprint_stride_length'] if gait!='Running' else stride_audit.measure(m,clip)[0]
        rates={'authored':1.}
        for key,v in speed.items():rates[key]=v*dur/stride*(H/installed_height if donor else 1.)
        motion={}
        for key,rate in rates.items():
            step=rate/(48*dur);u=np.linspace(0,1,768,endpoint=False);cols=[]
            for col in series.T:
                now=np.interp(u,phases,col);later=np.interp((u+step)%1,phases,col);earlier=np.interp((u-step)%1,phases,col)
                cols.append([float(np.max(abs(later-now))),float(48**2*np.max(abs(later+earlier-2*now)))])
            motion[key]=dict(rate=rate,step48_mm=(1000*np.array(cols)[:3,0]).tolist(),accel48_heights_s2=(np.array(cols)[:3,1]/H).tolist(),pitch_step_deg=cols[3][0])
        key={'Walking':'standard/A/wander','Running':'authored','Sprint':'maw/A/chase'}[gait]
        feet_report=[]
        for arr,(ids,toe) in zip(track,boots):
            lowest=arr[:,:,1].min(1);toeheight=arr[:,toe,1].min(1)
            feet_report.append(dict(floor_min_mm=1000*lowest.min(),peak_sole_mm=1000*lowest.max(),toe_range_mm=1000*np.ptp(toeheight),
               floor_vs_standing_mm=1000*(lowest.min()-standing_floor),
               plant_drift_mm=support_slip(arr,phases,stride,lowest.min() if donor else 0),
               loaded_drift_mm=support_slip(arr,phases,stride,lowest.min() if donor else 0,.0005)))
        metrics[label][gait]=dict(clip=clip,duration=dur,rate=motion[key]['rate'],height=H,stride=stride,
            crown_m=np.ptp(series[:,0]),chest_m=np.ptp(series[:,1]),pelvis_m=np.ptp(series[:,2]),pitch_deg=np.ptp(series[:,3]),
            range_percent=(100*np.ptp(series[:,:3],axis=0)/H).tolist(),loop_seam=abs(series[-1]-series[0]).tolist(),
            samples=len(phases),standing_floor_m=standing_floor,phase=np.round(phases,8).tolist(),landmarks=series.round(6).tolist(),rates=motion,boots=feet_report)
    deltas=[]
    for a,b in zip(bootdata['installed'],bootdata['candidate']):
        delta=b-a; planted=(a[:,:,1]<.005)&(b[:,:,1]<.005)
        deltas.append(dict(max_horizontal_all_mm=1000*np.linalg.norm(delta[:,:,[0,2]],axis=2).max(),
            max_horizontal_planted_mm=1000*np.linalg.norm(delta[:,:,[0,2]][planted],axis=1).max(),
            deepest_mm=1000*b[:,:,1].min()))
    comparison[gait]=deltas
    print(gait,len(phases),deltas,flush=True)
(out/'metrics.json').write_text(json.dumps(metrics,indent=1))
(out/'verification.json').write_text(json.dumps({'sources':inputs,'columns':['crown','chest','pelvis','pitch'],'before_after_boots':comparison},indent=2))
