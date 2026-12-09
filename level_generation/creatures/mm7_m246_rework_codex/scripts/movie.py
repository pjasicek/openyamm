"""Film a calm wander or a real pursuit to melee at fixed simulation step. Preserve the AI trace beside the MP4."""
from common import *
import os,subprocess,yaml
side,action=sys.argv[1:];dest=ROOT/'review/game'/side/action;dest.mkdir(exist_ok=True,parents=True)
def write(name,data):
    f=dest/name;f.write_text(yaml.safe_dump(data,sort_keys=False));return str(f)
walk=action=='wander'
start=[3600,4250,1] if walk else [2850,4250,1]
party=[5500,7000,1] if walk else [4670,4250,1]
arena=write('arena.yml',dict(name='A12 '+action,world='mm7',map='7d05.blv',trace=True,trace_animation=True,seed=1,
    party=dict(position=party,invulnerable=True),monsters=[dict(monster_id=273,position=start,hostile=not walk,party_ally=walk)]))
x=3600 if walk else 2850
cam=[x+250,3600,155];target=[x,4250,100];endx=0 if walk else party[0]-start[0]-135
keys=[dict(at=t,position=[cam[0]+advance,*cam[1:]],look_at=[target[0]+advance,*target[1:]],fov=47) for t,advance in [(0,0),((endx/(780 if action=="maw" else 360)) if not walk else 2.3,endx),(9,endx)]]
if action=='combat':
    # The mixed attacker pauses twice to shoot. Keep the camera beside it through those real recoveries.
    travel=[(0,0),(1.14,340),(2.14,340),(3.67,865),(4.68,865),(6.1,endx),(9,endx)]
    keys=[dict(at=t,position=[cam[0]+advance,*cam[1:]],look_at_actor=0,fov=47) for t,advance in travel]
camera=write('camera.yml',dict(format_version=1,kind='openyamm_cinematics',cinematics={'pass':dict(letterbox=False,shots=[dict(duration=9.,easing='linear',keys=keys)])}))
movie=dest/'play.mp4'
tour=write('tour.yml',dict(output_dir=str(dest),exit=True,steps=[dict(expect='gameplay'),dict(console=['arena load '+arena,'arena overlay off','render hud off','cinematic load '+camera,'video start '+str(movie)+' 30','cinematic play pass']),dict(wait=8.),dict(console='video stop'),dict(wait=.5)]))
args=[REPO/'tools/run_game.sh','--isolated','a12-'+side+'-'+action,'--assets',ROOT/'work/stage/roots-mounted'/side,'--world','mm7','--map','7d05.blv','--warmup','0','--seconds','90','--set','video.resolution=960x540','--set','debug.time_scale=1','--set','debug.actor_models=true','--set','debug.menu_input_tour_path='+tour]
if action=='maw':args.extend(['--ruleset','maw'])
with (dest/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,check=True,env={**os.environ,'TMPDIR':str(ROOT/'work/tmp')})
run=Path((dest/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
for f in ['game.log','ai_trace.log','run.json']:
    if (run/f).exists():(dest/f).write_bytes((run/f).read_bytes())
assert movie.stat().st_size>10000
