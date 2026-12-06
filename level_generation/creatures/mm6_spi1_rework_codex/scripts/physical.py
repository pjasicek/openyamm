"""Measure the cooked surfaces in model metres, then resolve the loaded gait at each binding's game scale."""
from common import *
from surface import *
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist
import yaml
roles={'Walk2':(.4845,.55,.03),'Run2':(.6998,.45,.02),'Sprint':(1.018,.32,.02)}
legs=[s+str(n) for s in 'LR' for n in range(1,5)]
group={'L1','R2','L3','R4'}
variants=json.loads((P.parent/'mm6_spi1/inventory.json').read_text())['spi1']['variants']
rows=yaml.safe_load((OLD.parent/'actors.yml').read_text())
tiers=[]
for i,((pal,native),binding) in enumerate(zip(variants.items(),rows)):
    id=634+i
    def row(table):return next(l.split('\t') for l in (REPO/f'assets_dev/engine/data_tables/{table}.txt').read_text().splitlines() if l.startswith(str(id)+'\t'))
    s=native['actions']['standing']['frames'][0]['scale']
    d=row('monster_descriptors');stat=row('monster_data')
    assert binding['descriptor']==d[1]==stat[2]
    scale=binding['scale']*s/variants['822']['actions']['standing']['frames'][0]['scale']
    tiers.append(dict(id=id,name=stat[1],descriptor=d[1],skin=binding['skin'],palette=int(pal),native_scale=s,model_scale=scale,
        radius=int(d[3]),height=int(d[2]),move_speed=int(stat[13]),native_fidget_s=native['actions']['fidget']['animation_length_raw']/16))
save(P/'review/tiers.json',tiers)
def measure(version):
    path=P/f'work/stage/roots/{version}/worlds/mm6/models/mm6_spi1.glb'
    m=Model(Glb(path));s=surfaces(m)[0]
    names=[n['name'] for n in m.glb.json['nodes']];ix=names.index
    dom=np.array([names[m.joints[i]] for i in s.j[np.arange(len(s.w)),np.argmax(s.w,axis=1)]])
    seg={leg:np.flatnonzero(np.char.endswith(dom,'_'+leg)) for leg in legs}
    tips={}
    for l in legs:
        ids=np.flatnonzero(dom=='Tarsus_'+l); tips[l]=int(ids[s.xyz[ids,1].argmin()])
    def pose(c,t):
        w=m.world(m.sample(c,t));return w,s.skin(w[m.joints]@m.inverse_binds)
    report={'sha256':sha(path),'gaits':{},'actions':{}}
    history=[]
    for c,(stride,duty,lead) in roles.items():
        end=m.clip_times(c)[-1];ph=np.linspace(0,1,577)
        pts=[];knees=[];gaps=[]
        for i,p in enumerate(ph):
            w,v=pose(c,p*end);pts.append([v[tips[l]] for l in legs])
            kdist=[]
            for leg in legs:
                h,k,a=w[[ix(q+'_'+leg) for q in ['Femur','Tibia','Tarsus']],:3,3]
                axis=(a-h)/np.linalg.norm(a-h);perp=k-h-axis*np.dot(k-h,axis)
                kdist.append(perp[1])
            knees.append(kdist)
            if i%4==0:
                row=[]
                for side in 'LR':
                    for n in range(1,4):
                        # Clearance between the two distal surfaces, excluding their shared body/hip neighborhoods.
                        ids=[np.flatnonzero((dom=='Tarsus_'+side+str(k))|(dom=='Tibia_'+side+str(k))) for k in (n,n+1)]
                        row.append(cKDTree(v[ids[0]]).query(v[ids[1]])[0].min())
                gaps.append(row)
        pts=np.array(pts);knees=np.array(knees)
        rec={'stride_m':stride,'seconds':end,'legs':{},'min_adjacent_distal_vertex_gap_m':np.min(gaps,axis=0).tolist(),
            'max_seam_m':float(np.linalg.norm(pts[-1]-pts[0],axis=1).max())}
        for j,l in enumerate(legs):
            shift=(0 if l in group else .5)+lead*(int(l[1])-1)
            q=(ph+shift)%1
            phases=np.r_[ph[:-1],ph+1]
            coords=np.concatenate([pts[:-1,j],pts[:,j]])
            # One complete stance, including support wrapping through the end of the clip.
            start=1-shift;sel=(phases>=start-1e-8)&(phases<=start+duty+1e-8)
            loaded=coords[sel]+np.c_[phases[sel]*0,phases[sel]*0,phases[sel]*stride]
            core=(phases>=start+.05)&(phases<=start+duty-.05)
            corepts=coords[core]+np.c_[phases[core]*0,phases[core]*0,phases[core]*stride]
            rec['legs'][l]=dict(vertex=tips[l],group=1 if l in group else 2,stance_phase_start=start%1,duty=duty,
                stance_sample_count=int(sel.sum()),signed_contact_range_m=[loaded[:,1].min(),loaded[:,1].max()],
                stance_horizontal_drift_m=float(pdist(loaded[:,[0,2]]).max()),inner_stance_horizontal_drift_m=float(pdist(corepts[:,[0,2]]).max()),
                swing_clearance_m=float(pts[q>duty,j,1].max()),min_knee_above_hip_ankle_axis_m=float(knees[:,j].min()))
        rec['support_counts_10mm']=[int(n) for n in (pts[:,:,1]<.010).sum(1)]
        rec['tier_max_stance_drift_world']={r['name']:max(x['stance_horizontal_drift_m'] for x in rec['legs'].values())*r['model_scale'] for r in tiers}
        history.append(dict(clip=c,phases=ph.tolist(),leg_order=legs,body_space_tips=pts.round(6).tolist()))
        report['gaits'][c]=rec
    save(P/f'review/{version}/gait-traces.json',history)
    for c in m.clips:
        end=m.clip_times(c)[-1];times=np.unique(np.r_[np.linspace(0,end,round(end*144)+1),[.25,.272,.375,.425,.442,.46,.55] if c=='Attack' else []])
        low=[];high=[];points=[]
        for t in times:
            w,v=pose(c,t);low.append(v[s.used,1].min());high.append(v[s.used,1].max())
            if c=='Attack':
                socket=[];err=[]
                for side in 'LR':
                    bind=rows[0]['animation']['sockets']['fang_'+side.lower()]
                    p=(w[ix(bind['node'])]@np.r_[bind['offset'],1])[:3];socket.append(p)
                    err.append(float(cKDTree(v[dom==bind['node']]).query(p)[0]))
                f=np.array(socket);mouth=f.mean(0)-w[[ix('Fang_L'),ix('Fang_R')],:3,3].mean(0)
                points.append(dict(t=float(t),fang_l=f[0].tolist(),fang_r=f[1].tolist(),
                    socket_to_fang_vertex_m=err,gap_m=float(np.linalg.norm(f[0]-f[1])),mouth_direction=(mouth/np.linalg.norm(mouth)).tolist(),
                    front_tip_y=[v[tips[s+'1'],1] for s in 'LR']))
        report['actions'][c]=dict(duration_s=end,floor_range_m=[min(low),max(low)],max_height_m=max(high),samples=len(times))
        if points:save(P/f'review/{version}/bite.json',points)
    w0,v0=pose('Death',0);we,ve=pose('Death',1);wd,vd=pose('Dead',0)
    r=we[ix('Thorax'),:3,:3]@np.linalg.inv(w0[ix('Thorax'),:3,:3])
    report['corpse']=dict(roll_deg=float(np.degrees(np.arctan2(-r[0,1],r[1,1]))),death_to_dead_max_m=float(np.linalg.norm(ve-vd,axis=1).max()),
        settled_floor_m=float(vd[:,1].min()),live_tip_span_x_m=float(np.ptp(v0[list(tips.values()),0])),corpse_tip_span_x_m=float(np.ptp(vd[list(tips.values()),0])),
        held_drift_m=float(np.linalg.norm(vd-pose('Dead',1)[1],axis=1).max()))
    return report
if __name__=='__main__':
    for side in (sys.argv[1:] or ['before','after']):save(P/f'review/{side}/physical.json',measure(side))
