"""Sample actual skinned surface landmarks at equal cycle phases plus every authored sampler key."""
from common import *
import yaml,hashlib
fit=json.loads((P/'work/motion_fit.json').read_text())
contracts=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())[0]
def audit(path,label):
    m=model(path);nodes={v['name']:i for i,v in enumerate(m.glb.json['nodes'])};nms=np.array([m.glb.json['nodes'][i]['name'] for i in m.joints])
    old=label=='installed';raw=label=='raw'
    def bone(s):
        return ('B_'+s.replace(' ','_') if old or s in ('Head','Neck') and not raw else 'FHP '+s)
    prs=m.primitives;rest=np.concatenate([p['positions'] for p in prs]);dom=np.concatenate([nms[p['joints'][np.arange(len(p['joints'])),p['weights'].argmax(1)]] for p in prs])
    masks=[];keys=[]
    for side in 'LR':
        foot=np.isin(dom,[bone(side+' '+v) for v in ('Foot','Toe0')]);sole=foot&(rest[:,1]<rest[foot,1].min()+.045)
        fwd=-rest[:,2] if raw else rest[:,2];x=fwd[sole]
        for tag,mask in [('sole',foot),('heel',sole&(fwd<=np.quantile(x,.25))),('toe',sole&(fwd>=np.quantile(x,.75))),('patch',sole)]:masks.append(mask);keys.append(side+tag)
    hem=np.char.startswith(dom,'Robe_')|np.char.startswith(dom,'xbk')|np.char.startswith(dom,'xfr')|np.char.startswith(dom,'xrt')
    lower=hem&(rest[:,1]<np.min(rest[hem,1])+.11)
    landmarks=[b for b in ['Pelvis','Head',*[s+' '+k for s in 'LR' for k in ('Thigh','Calf','Foot','Toe0','UpperArm','Forearm','Hand')]] if bone(b) in nodes]
    cols=[side+tag+'_y' for side in 'LR' for tag in ('sole','heel','toe')]+[side+'patch_'+v for side in 'LR' for v in 'xz']+['hem_y','hem_front_z','hem_back_z','all_floor','crown']+[s.replace(' ','')+'_'+v for s in landmarks for v in 'xyz']
    res={}
    for clip in (['Walk','run'] if raw else list(m.clips)):
        times=np.asarray(m.clip_times(clip));duration=times.max();ph=np.unique(np.r_[np.linspace(0,1,481),times/duration]);data=[]
        for phase in ph:
            w=m.world(m.sample(clip,phase*duration));v=np.vstack([q[0] for q in m.skinned_positions(w)])
            data.append([*[v[masks[i],1].min() for i in (0,1,2,4,5,6)],*[np.median(v[masks[i],ax]) for i in (3,7) for ax in (0,2)],
               v[lower,1].min(),v[lower,2].max(),v[lower,2].min(),v[:,1].min(),v[:,1].max(),*np.array([w[nodes[bone(s)],:3,3] for s in landmarks]).ravel()])
        a=np.array(data);np.savetxt(P/f'review/gates/{label}_{clip}.csv',np.c_[ph,a],fmt='%.7f',delimiter=',',header=','.join(['phase',*cols]),comments='')
        r=res[clip]=dict(samples=len(ph),duration=float(duration),feet={},kinematics={});num=lambda x:[round(float(x.min()),3),round(float(x.max()),3)]
        r['floor_mm']=num(a[:,13]*1000);r['hem_mm']=num(a[:,10]*1000);r['endpoint_max_landmark_mm']=round(float(np.max(abs(a[0]-a[-1])))*1000,3)
        move=clip.lower() in ('walking','walk','walk2','jog','run');loop=move or clip in ('Standing','Dead');sgn=-1 if raw else 1
        cyc=np.arange(480)/480
        stride=fit.get(clip,{}).get('stride') if label in ('revised','desktop','variant') else (1.9958 if clip=='Jog' else 1.3861) if old else None
        for i,s in enumerate('LR'):
            h=a[:,3*i];other=a[:,3*(1-i)];z=a[:,7+i*2]*sgn;x=a[:,6+i*2]
            side=r['feet'][s]=dict(sole_mm=num(h*1000),heel_mm=num(a[:,3*i+1]*1000),toe_mm=num(a[:,3*i+2]*1000))
            if move:
                zu=np.interp(cyc,ph,z);vel=(np.roll(zu,-1)-np.roll(zu,1))*240;dh=np.interp(cyc,ph,h-other)
                load=(dh<.018)&(vel<-.12)
                if load.sum()<4:load=vel<=np.quantile(vel,.26)
                if label in ('revised','desktop','variant'):mid=fit[clip][s]['centre'];width=fit[clip][s]['width']
                else:mid=np.angle(np.mean(np.exp(2j*np.pi*cyc[load])))/(2*np.pi);width=load.mean()*.5
                d=(ph-mid+.5)%1-.5;active=abs(d)<min(width*.75,.16)
                measured=-np.polyfit(d[active],z[active],1)[0];travel=measured if stride is None else stride
                side.update(stance_centre=float(mid%1),stance_stride_m=float(measured),samples=int(active.sum()),support_floor_mm=num(1000*h[active]),
                    world_slide_mm=round(1000*float(np.ptp(z[active]+travel*d[active])),3),lateral_slide_mm=round(1000*float(np.ptp(x[active])),3))
                if stride:
                    r['rates']={mode:dict(game_units_per_s=280 if clip=='Jog' else 140,cycles_per_second=(280 if clip=='Jog' else 140)/(100.2*stride)) for mode in ('standard','maw')}
        for mode,rate in [('authored',1/duration),('game',r.get('rates',{}).get('standard',{}).get('cycles_per_second',1/duration))]:
            for k in ['hem_y','hem_front_z','hem_back_z','crown',*landmarks]:
                indices=[cols.index(k)] if k in cols else [cols.index(k.replace(' ','')+'_'+axis) for axis in 'xyz']
                pos=a[:,indices];step=rate/48
                cen=cyc if loop else cyc[(cyc>=step)&(cyc<=1-step)]
                smp=lambda p:np.column_stack([np.interp(p%1 if loop else p,ph,v) for v in pos.T])
                f=smp(cen);before=smp(cen-step);after=smp(cen+step);dd=np.linalg.norm(after+before-2*f,axis=1)*1000
                r['kinematics'].setdefault(mode,{})[k]=dict(peak_48Hz_step_mm=round(float(np.linalg.norm(after-f,axis=1).max()*1000),3),peak_48Hz_second_diff_mm=round(float(dd.max()),3),peak_phase=round(float(cen[dd.argmax()]),4),seam_mm=round(float(dd[0]),3) if loop else None)
        print(label,clip,len(ph),r['floor_mm'],flush=True)
    return res
if len(sys.argv)>1:
    variation=audit(Path(sys.argv[1]),'variant')
    (P/'work/variant/dense.json').write_text(json.dumps(variation,indent=2))
    sys.exit(0)
out={}
for label,path in [('revised',P/'export/mm7_m372.glb'),('desktop',P/'work/runtime_root/worlds/mm7/models/mm7_m372.glb'),('installed',oldpath),('raw',P/'work/control/pfemale-raw.glb')]:out[label]=audit(path,label)
(P/'review/gates/dense.json').write_text(json.dumps(out,indent=2))

