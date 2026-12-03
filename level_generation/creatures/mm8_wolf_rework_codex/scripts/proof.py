"""Measure four soles at every colour LOD and compare with the November/December audit's frozen reference class."""
from common import *
from scipy.spatial.transform import Rotation
from functools import lru_cache
import yaml, time
sys.path[:0]=[str(C/'gates'),str(C/'postprocess'),str(P.parent/'audit_mm678_20261111')]
import run_gates, floor_audit, gait_audit, aggregate
from glb_pose import Model
side=sys.argv[1]; path=OLD if side=='before' else OUT; dest=P/'review'/side
g=Glb(path);m=Model(g);doc=g.json
rows=[];floors=[];gaits=[]
for attr in ['standing_sprite_scales','flying_descriptors']:
    setattr(floor_audit,attr,lru_cache(None)(getattr(floor_audit,attr)))
for world in ('mm8','xeen'):
    entries=yaml.safe_load((OLD.parent/f'{world}-actors.yml').read_text())
    entries=[r|dict(model=str(path)) for r in entries];rows.extend(entries)
    floors.extend(floor_audit.audit(world,None,2.5,.01,entries))
    # The shared audit only loads the merged MM6–8 speed table. Supply Xeen's world-local row as well.
    if world=='xeen':
        data=floor_audit.read_table(REPO/'assets_dev/worlds/xeen/data_tables/monster_data.txt')
        merged=gait_audit.monster_speeds; mult=gait_audit.hurry_multipliers
        gait_audit.monster_speeds=lambda ruleset:merged(ruleset)|{r[2]:int(r[13]) for r in data}
        gait_audit.hurry_multipliers=lambda: mult()|{r[2]:gait_audit.FLEE if r[11].lower()=='wimp' else gait_audit.PURSUE for r in data}
    gaits.extend(gait_audit.audit(world,None,entries))
assert len(floors)==len(gaits)==4
save(dest/'floor.json',floors);save(dest/'gait.json',gaits)
stock=[7809,3904,1947,964]
# Far LOD playbook §6 preserves at least 12% of the body; use the approved 12.5% wolf ladder in both comparisons.
cfg=dict(props=[],cloth=[],thresholds={'lod3_ratio':.125},previous_counts={'body':{'colour':stock,'shadow':stock}})
shared=run_gates.Glb(path); rep=run_gates.Report(cfg);clock=time.monotonic()
run_gates.static_gates(shared,rep,'body');rep.write(dest,time.monotonic()-clock)
assert all(row['status']=='PASS' for row in rep.rows.values())
audit=json.loads((dest/'mm8_wolf.json').read_text()); cl=audit['clips']
roles=rows[0]['clips']|{k:rows[0]['animation'][k] for k in ('cast','run','sprint')}
summary=aggregate.clip_summary(audit,roles);body=aggregate.body_type(audit)
scores=json.loads((P.parent/'audit_mm678_20261111/now_20261202/scores.json').read_text())
base=next(r for r in scores['models'] if r['model']=='mm8_wolf')
assert body==base['body']=='other'
den=scores['mm9_attack_reference'][body];attack=cl['Attack']
ratio=np.mean([attack[k]/den[k] for k in ['amp_p90','body_share','peak_speed']])
save(dest/'audit-summary.json',dict(body=body,reference=den,ratio=float(ratio),attack=summary['combat']['attack_melee'],
    worst=summary['deform_worst'],excess={k:{r:round(item['bad_pct']-cl['Standing']['deform'].get(r,{'bad_pct':0})['bad_pct'],2)
    for r,item in v['deform'].items()} for k,v in cl.items()}))
names={n['name']:i for i,n in enumerate(doc['nodes'])};pa=['FrontPaw_L','FrontPaw_R','HindPaw_L','HindPaw_R']
skin=doc['skins'][0];guard=run_gates.Glb(path);idx=names['Wolf'];mesh0=doc['nodes'][idx]['mesh']
rest=guard.rest;summary={}; bound={'Walk2':.4545,'Run2':.7035,'Sprint':1.275}
for name in m.clips:
    duration=max(m.clip_times(name));times=np.linspace(0,duration,round(120*duration)+1)
    pose=guard.pose(doc['animations'][m.clips[name]],times)
    track={};positions=pose[:,:, :3,3] # Shared gate axes: +Z up, -Y forward.
    for lod,mi in enumerate([mesh0]+doc['meshes'][mesh0]['extras']['openyamm_lods']):
        mesh=run_gates.Mesh(guard,mi,idx,f'colour{lod}')
        pos=mesh.vertices
        ids=[np.flatnonzero((pos[:,0]*(1 if s=='L' else -1)>0)&((pos[:,2]>.115) if kind=='Front' else (pos[:,2]<-.11))&(pos[:,1]<.042)) for kind in ['Front','Hind'] for s in 'LR']
        assert all(len(v)>3 for v in ids)
        # Evaluate only paw vertices on the dense grid; each level supplies its own weights.
        corners=np.concatenate(ids);sample=mesh.vertices[corners];trace=np.zeros((len(times),len(sample),3))
        pm=pose[:,mesh.skin_nodes]@mesh.bind
        for k in range(4):
            mat=pm[:,mesh.joints[corners,k]]
            trace+=(np.einsum('tvij,vj->tvi',mat[:,:,:3,:3],sample)+mat[:,:,:3,3])*mesh.weights[corners,k,None]
        patches=np.split(trace,np.cumsum([len(x) for x in ids])[:-1],axis=1)
        low=np.array([v[:,:,2].min(1) for v in patches]).T
        rec=dict(lowest_mm=(1000*low.min(0)).round(2),highest_mm=(1000*low.max(0)).round(2),
              peak_all_clear_mm=round(1000*low.min(1).max(),2),contact_percent=np.round(100*(low<.010).mean(0),2))
        if name in bound:
            est=[]
            for j,n in enumerate(pa):
                foot=positions[:,names[n]];speed=-np.gradient(-foot[:,1],times)
                near=foot[:,2]<foot[:,2].min()+.25*np.ptp(foot[:,2]);stance=near&(speed>0)
                est.append(float(speed[stance].mean()*duration) if np.any(stance) else 0)
            rec['joint_stride_m']=np.round(est,4)
        if name=='Attack':
            airborne=low.min(1)>.020;top=int(np.argmax(low.min(1)));land=[]
            for group in [low[:,:2],low[:,2:]]:
                hits=np.where(group.min(1)[top:]<.02)[0];land.append(round(float(times[top+hits[0]]),4) if len(hits) else None)
            rec.update(peak_time=times[top],landing_20mm_front_hind=land,impact_paw_heights_mm=np.round(1000*low[np.argmin(abs(times-.875))],1))
        track[str(lod)]=rec
    # Relative jaw swing against neutral includes the native close at impact.
    if name=='Attack':
        j,h=names['Jaw'],names['Head']; rel=Rotation.from_matrix(pose[:,h,:3,:3]).inv()*Rotation.from_matrix(pose[:,j,:3,:3])
        angles=np.rad2deg((rel[0].inv()*rel).magnitude()); track['jaw']=dict(relative_peak_deg=float(angles.max()),peak_s=float(times[angles.argmax()]),
              at_080_deg=float(angles[np.argmin(abs(times-.8))]),at_impact_deg=float(angles[np.argmin(abs(times-.875))]))
    summary[name]=track
save(dest/'paws.json',summary)
print(side,'floor',[(r['descriptor'],r['problems']) for r in floors], 'gait',[(r['descriptor'],r['flagged']) for r in gaits],flush=True)
