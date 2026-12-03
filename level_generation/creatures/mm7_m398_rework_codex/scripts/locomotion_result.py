"""Reconstruct fixed material points using the cooked skin and each frame actually submitted by the engine."""
import csv,hashlib,json,subprocess
from pathlib import Path
import numpy as np
import yaml
from scipy.spatial.distance import pdist
from scipy.spatial.transform import Rotation
from sole_trajectory import Glb,Model,P,sole_probes
from locomotion_capture import sha

OUT=P/'review/round2'
def measure(label,tier,role):
    dest=P/'work/review2'/label/(tier+'-'+role);receipt=json.loads((dest/'receipt.json').read_text())
    cooked=P/receipt['stage']/'worlds/mm7/models/mm7_m398.glb';assert sha(cooked)==receipt['cooked'][cooked.name]
    m=Model(Glb(cooked));probes=sole_probes(m);samples=list(csv.DictReader((dest/'engine-poses.csv').open()))
    assert len({r['handle'] for r in samples})==1
    end=np.cumsum([float(r['dt']) for r in samples]);idx=np.flatnonzero((end>=.5)&(end<=2.85))
    clips=[list(m.clips)[int(samples[i]['clip'])] for i in idx]
    assert len(set(clips))==1,(label,tier,role,set(clips))
    clip=clips[0]
    if label=='final':assert clip==role
    elapsed=end[idx];duration=m.clip_times(clip)[-1];points=[];heights=[];positions=[];times=[]
    out=OUT/f'{label}-{tier}-{role}.csv'
    with out.open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['game_s','clip','clip_s','patch','root_x','root_y','root_z','x_world','y_world','z_world','lowest_z_world','scale','lod_step_s'])
        for i in idx:
            row=samples[i]
            def values(keys):return np.array([float(row[k]) for k in keys.split()])
            origin=values('x y z');quat=Rotation.from_quat(values('qx qy qz qw'));scale=values('sx sy sz')
            t=float(row['clip_s']);times.append(t);positions.append(origin)
            xyz=m.skinned_positions(m.world(m.sample(clip,t)))[0][0]
            centers=[];low=[]
            for key,ids in probes.items():
                world=quat.apply(xyz[ids]*scale)+origin
                pt=world.mean(0);lowest=world[:,2].min();centers.append(pt);low.append(lowest)
                writer.writerow([end[i],clip,t,key,*origin,*pt,lowest,abs(scale[2]),row['lod_step']])
            points.append(centers);heights.append(low)
    points=np.array(points);positions=np.array(positions);heights=np.array(heights)
    scale=abs(scale[2]);intervals=[]
    phases=np.unwrap(np.array(times)*2*np.pi/duration)*duration/(2*np.pi)
    binding=P/('work/before_rework/actors_entries.yml' if label=='shipping' else 'actors_entries.yml')
    row=yaml.safe_load(binding.read_text())['ABC'.index(tier)]
    stride_key={row['animation']['sprint']:'sprint_stride_length',row['animation']['run']:'run_stride_length',row['clips']['walking']:'stride_length'}[clip]
    stride=row['animation'][stride_key]
    axis=positions[-1,:2]-positions[0,:2];axis/=np.linalg.norm(axis)
    timing_residual=positions[:,:2]/scale-(phases/duration*stride)[:,None]*axis

    for j,key in enumerate(probes):
        mask=(heights[:,j]-positions[:,2])<=.010*scale
        groups=np.split(np.flatnonzero(mask),np.flatnonzero(np.diff(np.flatnonzero(mask))!=1)+1)
        for group in groups:
            if len(group)<2:continue
            travel=pdist(points[group,j,:2]).max()/scale*1000
            intervals.append(dict(patch=key,t0=elapsed[group[0]],t1=elapsed[group[-1]],n=len(group),
                                  drift_mm=travel,net_mm=np.linalg.norm(points[group[-1],j,:2]-points[group[0],j,:2])/scale*1000,
                                  root_phase_span_mm=pdist(timing_residual[group]).max()*1000,partial=bool(group[0]==0 or group[-1]==len(mask)-1)))
    observed_speed=np.linalg.norm(np.diff(positions[:,:2],axis=0),axis=1).sum()/(elapsed[-1]-elapsed[0])
    full=[r for r in intervals if not r['partial']]
    assert len(full)>3 and len(set(r['patch'] for r in full))==4,(clip,full)
    # A low toe can brush the ground through swing. Report the two-patch flat plant independently.
    flat=[]
    near=(heights-positions[:,2,None])<=.010*scale
    for side,heel,toe in [('L',0,1),('R',2,3)]:
        ids=np.flatnonzero(near[:,heel]&near[:,toe])
        for group in np.split(ids,np.flatnonzero(np.diff(ids)!=1)+1):
            if len(group)<2 or group[0]==0 or group[-1]==len(near)-1:continue
            flat.append(dict(side=side,from_s=elapsed[group[0]],to_s=elapsed[group[-1]],n=len(group),
                heel_mm=pdist(points[group,heel,:2]).max()*1000/scale,
                forefoot_mm=pdist(points[group,toe,:2]).max()*1000/scale))
    source_speed=[220,250,280]['ABC'.index(tier)]*(2 if role=='Sprint' else 1)
    assert abs(observed_speed/source_speed-1)<.025,(observed_speed,source_speed)
    group={k:max(r['drift_mm'] for r in full if k in r['patch']) for k in ('heel','forefoot')}
    return dict(asset=label,tier=tier,condition='ordinary pursuit' if role=='Sprint' else 'Slow pursuit',bound_clip=clip,
                speed_units_s=observed_speed,clip_seconds_per_second=np.polyfit(elapsed,phases,1)[0],scale=scale,
                frames=len(idx),completed_stances=len(full),flat_plants=flat,worst_drift_mm=group,median_drift_mm=float(np.median([r['drift_mm'] for r in full])),
                max_net_mm=max(r['net_mm'] for r in full),max_root_phase_span_mm=max(r['root_phase_span_mm'] for r in full),stances=intervals,
                cooked_sha256=receipt['cooked'][cooked.name],source_sha256=receipt['body'],rows_sha256=receipt['rows'],
                trace_sha256=sha(dest/'engine-poses.csv'),game_sha256=receipt['binary_sha256'],process=receipt['pid'],
                source_video_sha256=receipt['video_sha256'],runtime_capture=str(dest.relative_to(P)),world_trace=out.name)

def film(rows):
    # The same 2.30 seconds in each source recording, at the engine's recorded 30 Hz.
    for tier in 'ABC':
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y'];filters=[]
        for i,(label,role) in enumerate([(label,role) for label in ('shipping','final') for role in ('Jog','Sprint')]):
            row=next(r for r in rows if r['asset']==label and r['tier']==tier and ('Slow' in r['condition'])==(role=='Jog'))
            cmd+=['-ss','0.5','-i',str(P/'work/review2'/label/(tier+'-'+role)/'pass.mp4')]
            caption=f"{'Shipping' if label=='shipping' else 'Candidate'} {tier}  /  {row['bound_clip']}  /  {round(row['speed_units_s'])} units/s"
            filters.append(f"[{i}:v]trim=duration=2.3,setpts=PTS-STARTPTS,scale=640:360,pad=640:390:0:30,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{caption}':fontcolor=white:fontsize=19:x=10:y=3[v{i}]")
        filters.append('[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|640_0|0_390|640_390[v]')
        subprocess.run(cmd+['-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map','[v]','-c:v','libx264','-threads','3','-crf','17','-pix_fmt','yuv420p',str(P/f'work/review2/{tier}.mp4')],check=True)
    listing=P/'work/review2/segments.txt';listing.write_text(''.join(f"file '{t}.mp4'\n" for t in 'ABC'))
    video=P/'review/locomotion-real-speed.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','1','-i',str(listing),'-c','copy','-movflags','+faststart',str(video)],check=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(video),'-vf','fps=1/2.3,scale=800:-2,tile=1x3','-frames:v','1',str(OUT/'filmstrip.jpg')],check=True)
    from PIL import Image,ImageDraw,ImageFont
    sheet=Image.new('RGB',(1760,6*150),'#181c21');pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
    for i,(tier,role) in enumerate([(t,r) for t in 'ABC' for r in ('Jog','Sprint')]):
        dest=P/'work/review2/final'/(tier+'-'+role);strip=dest/'contact-sequence.png'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','1','-i',str(dest/'pass.mp4'),'-vf',
                        'fps=12,crop=440:238:(iw-440)/2:265,scale=220:119,tile=8x1','-frames:v','1',str(strip)],check=True)
        with Image.open(strip) as im:sheet.paste(im,(0,i*150+25))
        pen.text((8,i*150+2),f'Skeleton Warrior {tier}  /  {role}  /  1.00–1.58 s, 83 ms between samples',font=font,fill='white')
    sheet.save(OUT/'contact-sequence.jpg',quality=93)
    return video

if __name__=='__main__':
    rows=[measure(label,tier,role) for label in ('shipping','final') for tier in 'ABC' for role in ('Jog','Sprint')]
    (OUT/'engine-stances.json').write_text(json.dumps(rows,indent=2))
    video=film(rows)
    print(video.name,sha(video),flush=True)
