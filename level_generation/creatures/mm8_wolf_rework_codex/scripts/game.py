"""Capture live mounted actors in both worlds and set their clips through the runtime actor binding."""
from common import *
import os,subprocess,yaml
side,world=sys.argv[1:3]
shadow=int(sys.argv[3]) if len(sys.argv)>3 else 0
if world=='mm8':
    mapfile='out01.odm'; camera=[12296,8216,736]; ids=[85,86,87]; offsets=[-168,0,168]
else:
    mapfile='xeen_x1.odm'; camera=[-11434,-7263,640]; ids=[11410];offsets=[0]
yaw=np.pi/2
base=P/'review/game'/side/world
if shadow:base=base/f'shadow-{shadow}'
base.mkdir(exist_ok=True,parents=True)
steps=[{'wait':.25},{'console':'render hud off'},{'console':'loc'}]
if world=='xeen':
    # The Vertigo introduction otherwise opens a modal about two seconds into a new isolated run.
    steps.insert(0,{'console':'lua SetQBit(QBit(110103))'})
for number,offset in zip(ids,offsets):
    x,y,z=camera[0]+offset,camera[1]+480,camera[2]
    steps.extend([{'console':f'actor spawn {number} 1 {x} {y} {z} friendly'},{'console':'actor immobile last on'},
                  {'console':f'lua for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={number} then evt.SetMapActorPosition(i,{x},{y},{z}) break end end'}])
for clip,delay in [('Standing',.35),('Walk2',.35),('Attack',.66),('Hit',.35)]:
    steps.append({'console':f'lua local seen={{}} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>={ids[0]} and n<={ids[-1]} and not seen[n] then seen[n]=true evt.FaceActorTo(i,{camera[0]-400},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) end end assert(seen[{ids[0]}] and seen[{ids[-1]}])'})
    if delay>.35:steps.append({'wait':delay-.35})
    steps.append({'capture':clip.lower()})
steps.append({'console':f'lua for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>={ids[0]} and n<={ids[-1]} then evt.PlayActorClip(i,[[Standing]],true) end end'})
for level in range(4):
    steps.extend([{'console':f'render lod {level}'},{'wait':.25},{'capture':f'lod{level}'}])
if shadow:
    # Preserve the spawn/face setup and hold the standing pose for both lighting exposures.
    frame=next(i for i,step in enumerate(steps) if step.get('capture')=='standing')
    steps=steps[:frame]
    steps.insert(0,{'console':['render bmodels off','render deco_models off',
                                'render deco_sprites off','render foliage off',
                                'lua for i=0,499 do if evt.GetMapActorMonsterId(i) then evt.SetMonsterBit(i,ActorAttribute.Invisible,true) end end']})
    for distance in [480,990,1900]:
        steps.append({'console':f'tp {camera[0]} {camera[1]+480-distance} {camera[2]} {yaw:.6f} -4'})
        for level in ([0,1,2,3] if distance==480 else [-1,2,3]):
            steps.extend([{'console':f'render lod {level}'},{'wait':.25},{'capture':f'd{distance}_lod{level}'}])
tour=base/'tour.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'a17-{side}-{world}','--world',world,'--map',mapfile,'--assets',P/'work/roots'/side,
      '--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-8','--warmup','1','--seconds',('60' if shadow else '30'),
      '--set','video.resolution=1600x900','--set','debug.actor_models=true','--set','debug.immortal=true','--set','debug.menu_input_tour_path='+str(tour)]
if shadow:args.extend(['--set','video.shadows=true','--set',f'video.model_shadow_quality={shadow}'])
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(run/'game.log').read_text()
assert 'Lua failed' not in log and 'Menu tour console: Usage:' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps), str(run)
(base/'engine.log').write_text(log)
if world=='xeen' or shadow:
    import re
    frames=[int(v) for v in re.findall(r'actor_ai_frames=(\d+)',log[log.index('Menu tour: 1 '):])]
    assert frames and min(frames)>0, 'World simulation paused during the actor tour'
