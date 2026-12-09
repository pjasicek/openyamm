"""Film the bound actors on a fixed 60 Hz simulation clock; select engine frames from that clock."""
from common import *
import os,subprocess,yaml
side,where=sys.argv[1:];dest=ROOT/'review/game'/side/where
tour=yaml.safe_load((dest/'tour.yml').read_text());original=tour['steps'];setup=next(i for i,s in enumerate(original) if 'evt.PlayActorClip' in str(s))
tour['steps']=original[:setup];steps=tour['steps'];command=original[setup]['console']
# Use the same outdoor view as the existing pair and a three-quarter view in the darker lair.
front,quarter=('15696,7460,0','15696,7460,0') if where=='out' else ('752,2229,0','752,2739,0')
assert front in command
def set_clip(c):return command.replace(front,quarter).replace('[[Standing]]','[['+c+']]')
fps=60
for clip in ['Attack','Death']:
    film=dest/(clip.lower()+'-60.mp4')
    steps.extend([{'console':set_clip('Standing')},{'wait':.25},
        {'console':['video start '+str(film)+' 60',set_clip(clip)]},{'wait':2.52},{'console':'video stop'},{'wait':.5}])
tourfile=dest/'phases.yml';tourfile.write_text(yaml.safe_dump(tour,sort_keys=False))
outdoor=where=='out';position=[15696,7460,96] if outdoor else [752,2229,1]
args=[REPO/'tools/run_game.sh','--isolated','a12-phase-'+side+'-'+where,'--assets',ROOT/'work/stage/roots-mounted'/side,'--world','mm7',
      '--map','7out01.odm' if outdoor else '7d28.blv','--position',*map(str,position),'--yaw-radians',str(np.pi/(2 if outdoor else 1)),
      '--pitch-degrees','-1','--set','video.resolution=1280x720','--set','debug.actor_models=true','--set','debug.time_scale=1','--set',
      'debug.immortal=true','--set','debug.menu_input_tour_path='+str(tourfile),'--warmup','0','--seconds','90']
with (dest/'phases-launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,check=True,env={**os.environ,'TMPDIR':str(ROOT/'work/tmp')})
run=Path((dest/'phases-launch.log').read_text().split('Isolated run: ')[1].splitlines()[0]);log=(run/'game.log').read_text()
assert 'Lua failed' not in log and log.count('VideoCapture: wrote')==2
frames={'gather':('attack',40),'windup':('attack',54),'impact':('attack',66),'death':('death',56)}
for tag,(clip,frame) in frames.items():
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-i',str(dest/(clip+'-60.mp4')),
        '-vf',f'select=eq(n\\,{frame})','-frames:v','1','-threads','2',str(dest/(tag+'.png'))],check=True)
save(dest/'phases.json',dict(run=str(run),source=sha(BODY if side=='before' else EXPORT),bound_manifest=sha(ROOT/'work/stage/roots-mounted'/side/'worlds/mm7/models/actors.yml'),fps=60,facing_target=quarter,frames=frames,recordings=[s for s in log.splitlines() if s.startswith('VideoCapture: wrote')]))
