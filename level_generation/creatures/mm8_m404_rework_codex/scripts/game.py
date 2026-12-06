"""Capture the three MM8 warriors through their actual bindings on New Sorpigal and Agar's Laboratory."""
from common import *
import os,subprocess,yaml
repo=ROOT.parents[2]
version,place=sys.argv[1:3]
arg=sys.argv[3] if len(sys.argv)>3 else ''
solo=int(arg[6:]) if arg.startswith('corpse') else None
quality=int(arg) if arg and solo is None else None
native=version=='native'
if native:subprocess.run([sys.executable,ROOT/'scripts/native.py'],check=True)
label=place if quality is None else f'{place}_shadow{quality}'
if solo is not None:
    assert place=='in' and version=='candidate' and solo in (4,5,6)
    label=f'{place}_corpse{solo}'
base=ROOT/'review/game'/version/label; base.mkdir(parents=True,exist_ok=True)
if place=='out':
    mapfile='oute3.odm'; camera=[-9728,-10955,161]; yaw=np.pi/2
    actors=[[-9590,-10496,160],[-9728,-10496,160],[-9866,-10496,160]]
else:
    mapfile='6d19.blv'; camera=[1672.832,-2938.578,-46.896]; yaw=3.132
    actors=[[1223,-3070,-47],[1223,-2935,-47],[1223,-2800,-47]]
if quality is not None:
    assert place=='out' and quality in (1,3)
    actors=[actors[1]]
if solo is not None:actors=[actors[1]]
ids=[solo] if solo is not None else list(range(4,4+len(actors)))
required=' and '.join('seen['+str(rank)+']' for rank in ids)
steps=[{'wait':.25},{'console':'render hud off'},{'console':'loc'}]
if place=='in':
    # Remove existing hostiles so the staged fighters stay in the requested clips.
    steps.extend([{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'},{'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'}])
for i,pos in enumerate(actors):
    steps.extend([{'console':'actor spawn %s 1 %s %s %s friendly'%(ids[i],*pos)},{'console':'actor immobile last on'}])
for offset,pos in enumerate(actors):
    steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={ids[offset]} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end'})
for clip,delay in [('Standing',.32),('Walking',.32),('Jog',.35),('Sprint',.35),('Attack',.718),('Attack2',.718),('Fidget',.9),('Hit',.29),('Death',.65),('Dead',.3)]:
    if solo is not None and clip!='Dead':continue
    steps.append({'console':f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=4 and n<=6 and not seen[n] then assert(not evt.IsMapActorDead(i)) seen[n]=true evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) end end assert({required})'})
    # MenuInputTour waits 350 ms after every console step, before reading the next step.
    if delay>.35: steps.append({'wait':max(0,delay-.35)})
    steps.append({'capture':clip.lower()})
if version=='candidate' and quality is None and place=='out':
    # Single corpses expose the whole fallen sword alongside each actor at the same camera and floor.
    center=actors[1]
    park=[round(camera[0]-1300*np.cos(yaw)),round(camera[1]-1300*np.sin(yaw)),center[2]]
    for rank in range(4,7):
        steps.append({'console':f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=4 and n<=6 and not seen[n] then seen[n]=true if n=={rank} then evt.SetMapActorPosition(i,{center[0]},{center[1]},{center[2]}) evt.FaceActorTo(i,{camera[0]},{camera[1]},0) else evt.SetMapActorPosition(i,{park[0]},{park[1]},{park[2]}) end evt.PlayActorClip(i,[[Dead]],true) end end'})
        steps.append({'capture':f'corpse_{rank}'})
    for i,pos in enumerate(actors):
        steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={4+i} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) evt.FaceActorTo(i,{camera[0]},{camera[1]},0) break end end'})
if place=='out':
    (base/'lod').mkdir(exist_ok=True)
    steps.append({'console':'lua for i=0,399 do local n=evt.GetMapActorMonsterId(i) if n and n>=4 and n<=6 then evt.PlayActorClip(i,[[Standing]],true) end end'})
    for lod in range(4):
        steps.extend([{'console':f'render lod {lod}'},{'capture':f'lod/lod{lod}'}])
    for dist in (990,1550):
        x=camera[0]-(dist-450)*np.cos(yaw); y=camera[1]-(dist-450)*np.sin(yaw)
        steps.extend([{'console':'render lod -1'},{'console':f'tp {x:.0f} {y:.0f} {camera[2]} {yaw} -6'},{'wait':.25},{'capture':f'lod/distance_{dist}'}])
if native:
    # The sprite renderer selects its own animation. Record a stationary native party-facing comparison.
    cutoff=next(i for i,step in enumerate(steps) if 'capture' in step)
    steps=steps[:cutoff+1]
if quality is not None:
    cutoff=next(i for i,step in enumerate(steps) if 'capture' in step)
    steps=steps[:cutoff+1]
tour=base/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[str(repo/'tools/run_game.sh'),'--isolated',f'a9-m404-{version}-{label}','--world','mm6','--map',mapfile,'--assets',str(ROOT/'work/stage/roots-mounted'/version),'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees',('-13.751' if place=='out' else '-14.868'),'--set','debug.actor_models='+('false' if native else 'true'),'--set','debug.immortal=true','--set','video.shadows=true','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','100']
if quality is not None: args+=['--set',f'video.model_shadow_quality={quality}']
env={**os.environ,'TMPDIR':str(ROOT/'work/tmp'),'OPENYAMM_START_MINIMIZED':'1'}
import hashlib
cook=ROOT/'work/stage/roots-mounted'/version/'worlds/mm8/models/mm8_m404.glb'
digest=hashlib.sha256(cook.read_bytes()).hexdigest()
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)

runpath=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(runpath/'game.log').read_text()
if native:
    assert not any('result=failed' in line and 'texture="m404' in line for line in log.splitlines()), 'Missing MM8 sprite'
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps), str(runpath)
(base/'run.txt').write_text(str(runpath)+'\n')

assert hashlib.sha256(cook.read_bytes()).hexdigest()==digest
(base/'cook.sha256').write_text(digest+'  mm8_m404.glb\n')

if solo is not None:
    import shutil
    shutil.copyfile(base/'dead.png',base.parent/'in'/f'corpse_{solo}.png')
elif version=='candidate' and place=='in':
    for rank in (4,5,6):
        subprocess.run([sys.executable,__file__,version,place,f'corpse{rank}'],check=True)
