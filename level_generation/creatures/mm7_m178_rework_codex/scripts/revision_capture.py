"""Record equal-camera game passes of the real Wan­dering and Pursuing evaluators on a private map mount."""
from revision_common import *
import yaml,subprocess,os,csv
label,rule,tier,role=sys.argv[1:];dest=W/'runtime'/label/rule/(tier+'-'+role);dest.mkdir(exist_ok=True,parents=True)
mid=220+'ABC'.index(tier);speed=[200,250,300][mid-220]*(2 if role=='Jog' else 1);branch=Path('worlds/mm7/models')/BODY.name
stage=W/'parent-mount' if label=='parent' else ROOT/'work/stage/roots/after'
g=Glb(stage/branch);source=g.json['asset']['extras']['openyamm_cooked']['source_sha256'];expected=PARENT if label=='parent' else EXPORT
assert source==sha(expected)
def write(name,obj):
    file=dest/(name+'.yml');file.write_text(yaml.safe_dump(obj,sort_keys=False));return str(file)
arena=write('arena',dict(name='A11',world='mm7',map='7d05.blv',trace=True,trace_animation=True,seed=73,
    party=dict(position=[4300,4400,1],yaw_degrees=180,invulnerable=True),
    monsters=[dict(monster_id=mid,position=[3000,4250,1],yaw_degrees=0,hostile=False)]))
camera=write('camera',dict(format_version=1,kind='openyamm_cinematics',cinematics={'pass':dict(letterbox=False,shots=[dict(duration=3.6,easing='linear',keys=[dict(at=t,position=[3045+speed*t,3700,112],look_at=[3045+speed*t,4250,88],fov=37) for t in (0,3.6)])])}))
movie=dest/'pass.mp4'
move=f'lua local found=false for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={mid} then evt.SetMapActorPosition(i,3000,4250,1) assert(evt.MoveActorTo(i,5400,4250,1,0,{str(role=="Jog").lower()})) found=true break end end assert(found)'
cmd=['arena load '+arena,'arena overlay off','render hud off','cinematic load '+camera,move,'video start '+str(movie)+' 30','cinematic play pass']
tour=write('tour',dict(output_dir=str(dest),exit=True,steps=[dict(expect='gameplay'),dict(console=cmd),dict(wait=3.),dict(console='video stop'),dict(wait=.5)]))
args=[REPO/'tools/run_game.sh','--isolated','a11-side','--assets',stage,'--world','mm7','--map','7d05.blv','--warmup','0','--seconds','65','--binary',ROOT/'scripts/revision_launcher.sh','--set','debug.time_scale=1','--set','video.resolution=960x540','--set','debug.actor_models=true','--set','debug.menu_input_tour_path='+tour]
if rule=='maw':args+=['--ruleset','maw']
with (dest/'wrapper.log').open('w') as stream:subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT,check=True,env={**os.environ,'A6_CAPTURE_DIR':str(dest),'DEBUGINFOD_URLS':''})
record=Path((dest/'wrapper.log').read_text().split('Run record: ')[-1].strip());assert record.is_relative_to(ROOT)
rec=json.loads(record.read_text());log=(record.parent/'game.log').read_text()
assert rec['status']=='completed' and 'Lua failed' not in log and movie.stat().st_size>10000
rr=list(csv.DictReader((dest/'engine-poses.csv').open()));assert len(rr)>20
save(dest/'receipt.json',dict(source=source,cook=sha(stage/branch),engine=sha(W/'openyamm'),run=str(record),video=sha(movie),rows=len(rr),tier=tier,rule=rule,role=role,speed=speed))
