"""Measure the same weighted sole vertices throughout each stance in world coordinates."""
import csv,hashlib,json,sys
from pathlib import Path
import numpy as np,yaml
from review_mesh import Glb,Model,P,C
sys.path.insert(0,str(C/'claude_shared/floor'))
import floor_audit
from scipy.spatial.distance import pdist

def sole_probes(m):
    p=m.primitives[0];rest=m.skinned_positions(m.world({}))[0][0];groups={}
    for s in 'LR':
        foot=[i for i,j in enumerate(m.joints) if m.glb.json['nodes'][j]['name'] in [name for k in ('Foot','Toe0') for name in ('Bip01 '+s+' '+k,'B_'+s+'_'+k)]]
        assert foot
        boot=(p['weights']*np.isin(p['joints'],foot)).sum(1)>.3
        sole=np.flatnonzero(boot&(rest[:,1]<rest[boot,1].min()+.008))
        _,u=np.unique(rest[sole].round(5),axis=0,return_index=True);sole=sole[u];z=rest[sole,2]
        for k,mask in [('heel',z<=np.quantile(z,.3)),('forefoot',z>=np.quantile(z,.7))]:
            groups[s+'_'+k]=sole[mask];assert mask.sum()>=2
    return groups

def evaluate(path,binding,out):
    m=Model(Glb(path));groups=sole_probes(m);scales=floor_audit.standing_sprite_scales('mm7')
    results=[];keys=list(groups);source=[]
    for role,field in [('Jog','run_stride_length'),('Sprint','sprint_stride_length')]:
        clip=binding[0]['animation']['run' if role=='Jog' else 'sprint'];duration=m.clip_times(clip)[-1]
        phases=np.arange(360)/180;centers=[];low=[]
        for phase in np.arange(180)/180:
            xyz=m.skinned_positions(m.world(m.sample(clip,float(phase*duration))))[0][0]
            centers.append([xyz[ids].mean(0) for ids in groups.values()]);low.append([xyz[ids,1].min() for ids in groups.values()])
        centers=np.tile(centers,(2,1,1));low=np.tile(low,(2,1));floor=float(low.min())
        for tier,row in enumerate(binding):
            name=row['descriptor'];scale=row['scale']*scales[name]/scales[row.get('scale_reference',name)]
            speed=(220,250,280)[tier]*(2 if role=='Sprint' else 1);stride=row['animation'][field];rate=speed*duration/(scale*stride)
            # WorldFxSystem advances cycle phase by distance/(binding scale * stride).
            time=phases*duration/rate;world=centers.copy();world[:,:,2]+=phases[:,None]*stride
            for i,key in enumerate(keys):
                for ph,t,xyz,h in zip(phases,time,world[:,i],low[:,i]):
                    source.append([name,role,key,ph,t,*xyz,*(xyz*scale),h,h<=floor+.010])
                grounded=low[:,i]<=floor+.010
                starts=np.flatnonzero(grounded&~np.roll(grounded,1))
                for start in starts[starts<180]:
                    end=start
                    while end+1<len(grounded) and grounded[end+1]:end+=1
                    points=world[start:end+1,i][:,[0,2]]
                    if len(points)<2:continue
                    delta=points[-1]-points[0]
                    results.append(dict(tier=name,clip=role,patch=key,start_phase=round(phases[start],4),end_phase=round(phases[end],4),
                        contact_s=time[end]-time[start],speed_units_s=speed,scale=scale,clip_rate=rate,stride_m=stride,
                        lateral_span_mm=float(np.ptp(points[:,0])*1000),forward_span_mm=float(np.ptp(points[:,1])*1000),
                        max_drift_mm=float(pdist(points).max()*1000),signed_forward_mm=delta[1]*1000,
                        ground_floor_m=floor,vertices=len(groups[key])))
    with (out.with_suffix('.csv')).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['descriptor','clip','patch','phase','real_s','x_m','y_m','z_forward_m','lateral_world','height_world','forward_world','patch_low_m','within_10mm']);writer.writerows(source)
    out.write_text(json.dumps(dict(body_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),phase_samples_per_cycle=180,stances=results),indent=2))
    for role in ('Jog','Sprint'):
        print(path.name,role,[(x['patch'],x['start_phase'],x['end_phase'],round(x['max_drift_mm'])) for x in results if x['tier'].endswith(' A') and x['clip']==role],flush=True)

if __name__=='__main__':
    kind=sys.argv[1]
    folder={'shipping':P/'work/before_rework','round1':P/'work/before_review2','final':P/'export'}[kind]
    rows=(P if kind=='final' else folder)/'actors_entries.yml'
    evaluate(folder/'mm7_m398.glb',yaml.safe_load(rows.read_text()),P/f'review/round2/{kind}-soles.json')
