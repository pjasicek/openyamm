"""Render both registered Jog performances on their own native and bound clocks."""
from pathlib import Path
import json, subprocess, sys
import yaml
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
D=P/'work/jog_frames';out=P/'review/walk'
timing=json.loads((D/'timing.json').read_text())
capture=json.loads((D/'capture.json').read_text())
def settings(file,row):
    m=Model(Glb(file));d=float(max(m.clip_times('Jog')))
    info=yaml.safe_load(row.read_text())[0]
    return (1/d,280/(info['scale']*info['animation']['run_stride_length']))
old=settings(P/'work/before_rework/mm7_m372.glb',P/'work/before_rework/mm7_actors.yml')
new=settings(P/'export/mm7_m372.glb',P/'integration/mm7_actors.yml')
rows={}
for i,title in enumerate(('native','bound')):
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y']
    for hz in (old[i],new[i]):
        cmd+=['-stream_loop','-1','-framerate',str(48*hz),'-i',str(D/'%02d.png')]
    cmd+=['-filter_complex_threads','2','-filter_complex','[0:v]crop=trunc(iw/4)*2:ih:0:0,fps=60[a];[1:v]crop=trunc(iw/4)*2:ih:iw/2:0,fps=60[b];[a][b]hstack,pad=ceil(iw/2)*2:ceil(ih/2)*2[v]',
          '-map','[v]','-t','4','-threads','2','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-movflags','+faststart',str(out/f'jog_{title}.mp4')]
    subprocess.run(cmd,check=True)
    rows[title]=dict(old_cycles_s=old[i],new_cycles_s=new[i])
print(json.dumps(dict(source=capture['source'],clips=timing['labels'],speeds=rows),indent=2))
