"""Capture matching MM7 actors through their actual bindings on Emerald Island and in the Dragon's Lair."""
from common import *
import os,subprocess,yaml
repo=ROOT.parents[2]
version,place=sys.argv[1:3]
base=ROOT/'review/game'/version/place; base.mkdir(parents=True,exist_ok=True)
if place=='out':
    mapfile='7out01.odm'; camera=[15696,7460,96]; yaw=np.pi/2
    actors=[[15563,7860,96],[15696,7860,96],[15829,7860,96]]
else:
    mapfile='7d28.blv'; camera=[752,2229,1]; yaw=np.pi
    actors=[[362,2097,1],[362,2229,1],[362,2361,1]]
steps=[{'wait':.25},{'console':'render hud off'},{'console':'loc'}]
if place=='in':
    # Clear the existing dragon before summoning the subjects: it can kill a green guard during the tour.
    steps.extend([{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'},{'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'}])
for i,pos in enumerate(actors):
    steps.extend([{'console':'actor spawn %s 1 %s %s %s friendly'%((403+i),*pos)},{'console':'actor immobile last on'}])
for offset,pos in enumerate(actors):
    steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={403+offset} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end'})
for clip,delay in [('Standing',.32),('Walking',.32),('Attack',.74 if version=='candidate' else 1.07),('Hit',.29),('Dead',.3)]:
    steps.append({'console':f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=403 and n<=405 and not seen[n] then assert(not evt.IsMapActorDead(i)) seen[n]=true evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) end end assert(seen[403] and seen[404] and seen[405])'})
    # MenuInputTour waits 350 ms after every console step, before reading the next step.
    if delay>.35: steps.append({'wait':max(0,delay-.35)})
    steps.append({'capture':clip.lower()})
    if place=='in' and clip in ('Attack','Hit'):
        (base/'phases').mkdir(exist_ok=True)
        for q in range(1,5): steps.append({'capture':f'phases/{clip.lower()}-{q}'})
tour=base/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[str(repo/'tools/run_game.sh'),'--isolated',f'a3-m406-{version}-{place}','--world','mm7','--map',mapfile,'--assets',str(ROOT/'work/stage/roots'/version),'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-1','--set','debug.actor_models=true','--set','debug.immortal=true','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','30']
env={**os.environ,'TMPDIR':str(ROOT/'work/tmp'),'OPENYAMM_START_MINIMIZED':'1'}
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)

runpath=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(runpath/'game.log').read_text()
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps), str(runpath)
(base/'run.txt').write_text(str(runpath)+'\n')

if place=='in' and (base.parent.parent/'indoor_frames.json').exists():
    import json,shutil
    chosen=json.loads((base.parent.parent/'indoor_frames.json').read_text())[version]
    for clip,frame in chosen.items():
        shutil.copyfile(base/f'{clip}.png',base/f'phases/{clip}-0.png')
        shutil.copyfile(base/f'phases/{clip}-{frame}.png',base/f'{clip}.png')
