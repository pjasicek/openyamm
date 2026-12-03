"""Capture matching MM6 actors through their actual bindings on New Sorpigal and Agar's Laboratory."""
from common import *
import os,subprocess,yaml
repo=ROOT.parents[2]
version,place=sys.argv[1:3]
quality=int(sys.argv[3]) if len(sys.argv)>3 else None
label=place if quality is None else f'{place}_shadow{quality}'
base=ROOT/'review/game'/version/label; base.mkdir(parents=True,exist_ok=True)
if place=='out':
    mapfile='oute3.odm'; camera=[-3718.493,3245.946,1]; yaw=3.359
    actors=[[-4186,3284,1],[-4157,3149,1],[-4128,3014,1]]
else:
    mapfile='6d19.blv'; camera=[1672.832,-2938.578,-46.896]; yaw=3.132
    actors=[[1223,-3070,-47],[1223,-2935,-47],[1223,-2800,-47]]
if quality is not None:
    assert place=='out' and quality in (1,3)
    actors=[actors[1]]
required=' and '.join('seen['+str(538+i)+']' for i in range(len(actors)))
steps=[{'wait':.25},{'console':'render hud off'},{'console':'loc'}]
if place=='in':
    # Remove existing hostiles so the staged fighters stay in the requested clips.
    steps.extend([{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'},{'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'}])
for i,pos in enumerate(actors):
    steps.extend([{'console':'actor spawn %s 1 %s %s %s friendly'%((538+i),*pos)},{'console':'actor immobile last on'}])
for offset,pos in enumerate(actors):
    steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={538+offset} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end'})
for clip,delay in [('Standing',.32),('Walking',.32),('Attack',.853),('Hit',.29),('Death',.35),('Dead',.3)]:
    steps.append({'console':f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=538 and n<=540 and not seen[n] then assert(not evt.IsMapActorDead(i)) seen[n]=true evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) end end assert({required})'})
    # MenuInputTour waits 350 ms after every console step, before reading the next step.
    if delay>.35: steps.append({'wait':max(0,delay-.35)})
    steps.append({'capture':clip.lower()})
    if place=='in' and clip in ('Attack','Hit'):
        (base/'phases').mkdir(exist_ok=True)
        for q in range(1,5): steps.append({'capture':f'phases/{clip.lower()}-{q}'})
if place=='out':
    (base/'lod').mkdir(exist_ok=True)
    steps.append({'console':'lua for i=0,399 do local n=evt.GetMapActorMonsterId(i) if n and n>=538 and n<=540 then evt.PlayActorClip(i,[[Standing]],true) end end'})
    for lod in range(4):
        steps.extend([{'console':f'render lod {lod}'},{'capture':f'lod/lod{lod}'}])
tour=base/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[str(repo/'tools/run_game.sh'),'--isolated',f'a3-fgt-{version}-{label}','--world','mm6','--map',mapfile,'--assets',str(ROOT/'work/stage/roots'/version),'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees',('-13.751' if place=='out' else '-14.868'),'--set','debug.actor_models=true','--set','debug.immortal=true','--set','video.shadows=true','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','48']
if quality is not None: args+=['--set',f'video.model_shadow_quality={quality}']
env={**os.environ,'TMPDIR':str(ROOT/'work/tmp'),'OPENYAMM_START_MINIMIZED':'1'}
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)

runpath=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(runpath/'game.log').read_text()
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps), str(runpath)
(base/'run.txt').write_text(str(runpath)+'\n')
