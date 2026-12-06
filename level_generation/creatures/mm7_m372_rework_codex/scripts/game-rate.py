"""Frame the two authored loops at their separate, engine-bound wander rates on one wall clock."""
from common import *
import subprocess,yaml
def rate(p):
    r=yaml.safe_load(p.read_text())[0];return 140/(r['scale']*r['animation']['stride_length'])
rates=[rate(p) for p in (P/'work/before_rework/mm7_actors.yml',P/'integration/mm7_actors.yml')]
args=['ffmpeg','-loglevel','error','-y']
for v in rates:args+=['-stream_loop','-1','-framerate',str(48*v),'-i',str(P/'work/walk_frames/%02d.png')]
subprocess.run(args+['-filter_complex','[0:v]crop=trunc(iw/4)*2:ih:0:0,fps=48[a];[1:v]crop=trunc(iw/4)*2:ih:iw/2:0,fps=48[b];[a][b]hstack,pad=ceil(iw/2)*2:ceil(ih/2)*2[v]','-map','[v]','-t','4','-threads','3','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-movflags','+faststart',str(P/'review/walk/wander_game_rate.mp4')],check=True)
(P/'review/walk/game-rate.json').write_text(json.dumps(dict(old_cycles_per_second=rates[0],revised_cycles_per_second=rates[1],speed=140),indent=2))
