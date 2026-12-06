"""Reconstruct fixed material-point trajectories from the engine's submitted frames and its signed actor transform."""
from revision_common import *
from scipy.spatial.distance import pdist
import csv,subprocess,gzip
rows=[]
for label in ('parent','revision'):
    root=W/'parent-mount' if label=='parent' else ROOT/'work/stage/roots/after'
    file=root/'worlds/mm7/models'/BODY.name;m=Model(Glb(file));pr=m.primitives[0];vv=pr['positions']
    dom=np.array([m.glb.json['nodes'][n]['name'] for n in m.joints])[pr['joints'][np.arange(len(vv)),pr['weights'].argmax(1)]]
    masks={}
    for s in 'LR':
        ids=np.flatnonzero(np.isin(dom,[f'B_{s}_Foot',f'B_{s}_Toe0'])&(vv[:,1]<.12))
        z=vv[ids,2];lo,hi=np.quantile(z,[.25,.65]);masks[s+'-pad']=ids[(z>=lo)&(z<=hi)];masks[s+'-toe']=ids[z>hi]
    for rule in ('standard','maw'):
        for tier in 'ABC':
            for clip,stride in [('Walk2',2.1506),('Jog',2.9536)]:
                dest=W/'runtime'/label/rule/(tier+'-'+clip);receipt=json.loads((dest/'receipt.json').read_text())
                assert receipt['cook']==sha(file) and receipt['engine']==sha(W/'openyamm') and receipt['video']==sha(dest/'pass.mp4')
                rr=list(csv.DictReader((dest/'engine-poses.csv').open()));assert len({r['handle'] for r in rr})==1
                t=np.cumsum([float(r['dt']) for r in rr]);subset=np.flatnonzero((t>=.40)&(t<=2.80))
                tracks=[];roots=[];times=[]
                with gzip.open(dest/'world-positions.csv.gz','wt',newline='',compresslevel=3) as stream:
                    writer=csv.writer(stream);writer.writerow(['game_s','clip_s','root_x','root_y','root_z','patch','vertex','world_x','world_y','world_z'])
                    for i in subset:
                        row=rr[i];assert list(m.clips)[int(row['clip'])]==clip
                        num=lambda keys:np.array([float(row[k]) for k in keys.split()])
                        pt=num('x y z');q=R.from_quat(num('qx qy qz qw'));scale=num('sx sy sz');sec=float(row['clip_s']);times.append(sec)
                        v=m.skinned_positions(m.world(m.sample(clip,sec)))[0][0];world=q.apply(v*scale)+pt;roots.append(pt);tracks.append(world)
                        for group,ids in masks.items():
                            for j in ids:writer.writerow([t[i],sec,*pt,group,j,*world[j]])
                roots=np.array(roots);tracks=np.array(tracks);abs_scale=abs(scale[2]);te=t[subset];d=m.clip_times(clip)[-1]
                phase=np.unwrap(np.array(times)*2*np.pi/d)/(2*np.pi);rate=np.polyfit(te,phase*d,1)[0]
                distance=np.linalg.norm(np.diff(roots[:,:2],axis=0),axis=1).sum();speed=distance/(te[-1]-te[0]);sets={}
                axis=unit(roots[-1,:2]-roots[0,:2]);travel_error=(roots[:,:2]-roots[:1,:2])@axis/abs_scale-(phase-phase[0])*stride
                for group,ids in masks.items():
                    vs=tracks[:,ids];loaded=(vs[:,:,2]-roots[:,None,2])<(.010*abs_scale);intervals=[]
                    for k,j in enumerate(ids):
                        ix=np.flatnonzero(loaded[:,k])
                        for run in np.split(ix,np.flatnonzero(np.diff(ix)!=1)+1):
                            if len(run)<2:continue
                            intervals.append(dict(marker=int(j),t=[te[run[0]],te[run[-1]]],n=len(run),drift_mm=pdist(vs[run,k,:2]).max()*1000/abs_scale,
                                root_phase_span_mm=np.ptp(travel_error[run])*1000,partial=run[0]==0 or run[-1]==len(te)-1))
                    complete=[x for x in intervals if not x['partial']]
                    assert complete,(label,rule,tier,clip,group)
                    sets[group]=dict(loaded_fraction=loaded.any(1).mean(),complete_marker_runs=len(complete),worst=max(complete,key=lambda x:x['drift_mm']),median_mm=np.median([x['drift_mm'] for x in complete]))
                assert abs(speed/receipt['speed']-1)<.035
                rows.append(dict(label=label,rule=rule,tier=tier,clip=clip,real_s=te[-1]-te[0],distance_units=distance,speed_units_s=speed,measured_clip_rate=rate,
                     source_sha256=receipt['source'],cooked_sha256=receipt['cook'],game_sha256=receipt['engine'],markers=sets,dir=axis,transform_floor_z=[roots[:,2].min(),roots[:,2].max()],trace=str(dest.relative_to(ROOT))))
save(V/'engine-ground.json',rows)
files=[]
for rule in ('standard','maw'):
    for tier in 'ABC':
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y'];filters=[]
        for i,(label,role) in enumerate([(label,role) for label in ('parent','revision') for role in ('Walk2','Jog')]):
            row=next(x for x in rows if [x['label'],x['rule'],x['tier'],x['clip']]==[label,rule,tier,role])
            cmd+=['-ss','0.4','-i',str(ROOT/row['trace']/'pass.mp4')]
            caption=f'{rule.upper()} {tier}  {label}  {role}  {row["speed_units_s"]:.0f} u/s'
            filters.append(f"[{i}:v]trim=duration=2.35,setpts=PTS-STARTPTS,scale=540:304,pad=540:330:0:26,drawtext=text='{caption}':fontcolor=white:fontsize=16:x=8:y=4[v{i}]")
        filters.append('[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|540_0|0_330|540_330[v]')
        path=W/f'{rule}-{tier}.mp4';subprocess.run(cmd+['-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map','[v]','-c:v','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p',str(path)],check=True);files.append(path)
listing=W/'segments.txt';listing.write_text(''.join(f"file '{p.name}'\n" for p in files))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','1','-i',str(listing),'-c','copy','-movflags','+faststart',str(V/'game-side-1x.mp4')],check=True)
