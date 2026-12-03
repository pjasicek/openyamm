"""Photograph all three bound MM8 actors at a fixed camera in each private asset root."""
from fit import P, REPO
from pathlib import Path
import os,json,subprocess,sys,math,yaml,hashlib
side,place=sys.argv[1:]
base=P/'review/game'/side/place;base.mkdir(parents=True,exist_ok=True)
root=P/'work/stage/roots'/side
if place=='out':
    world,mapfile='mm8','out01.odm'
    cam=[-12800,-14848,192]; yaw=math.pi/2
    poses=[[cam[0]+off,cam[1]+505,cam[2]] for off in (-195,0,195)]
else:
    world,mapfile='mm6','6d19.blv'
    cam=[1673,-2939,-47];yaw=math.pi
    poses=[[1195,cam[1]+off,cam[2]] for off in (-145,0,145)]
rows=yaml.safe_load((root/'worlds/mm8/models/actors.yml').read_text())['actors']
rows=[r for r in rows if r.get('model')=='worlds/mm8/models/mm8_m440.glb']
steps=[{'console':['render hud off','loc','render lod 0']}]
if place=='out':steps[0]['console']+=['render deco_models off','render deco_sprites off','render grass off']
if place=='in':steps.append({'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'})
for n,(x,y,z) in enumerate(poses,31):
    floor=f'assert(evt.FloorHeight({x},{y},{z}+1600))' if place=='out' else str(z)
    steps.append({'console':[f'actor spawn {n} 1 {x} {y} {z} friendly','actor immobile last on',
       f'lua for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.SetMapActorPosition(i,{x},{y},{floor}) break end end']})
roles=[('standing',.36),('walking',.46),('attack_melee',.955),('attack_ranged',.955),('hit',.38),('dead',.36)]
for role,delay in roles:
    clips=','.join('[['+r['clips'][role]+']]' for r in rows)
    # Both original attack slots select the same melee animation.
    steps.append({'console':f'lua local clips={{{clips}}} local seen={{}} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=31 and n<=33 and not seen[n] then assert(not evt.IsMapActorDead(i)) seen[n]=true evt.FaceActorTo(i,{cam[0]-160 if place=="out" else cam[0]},{cam[1]+90 if place=="in" else cam[1]},0) evt.PlayActorClip(i,clips[n-30],true) end end assert(seen[31] and seen[32] and seen[33])'})
    if delay>.35:steps.append({'wait':delay-.35})
    steps.append({'capture':role})
if place=='out':
    for dist in (505,2500):
        for n,(x,y,z) in enumerate(poses,31):
            x=cam[0]+round((x-cam[0])*dist/505)
            y=cam[1]+dist
            steps.append({'console':f'lua for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.SetMapActorPosition(i,{x},{y},assert(evt.FloorHeight({x},{y},{z}+1600))) evt.FaceActorTo(i,{cam[0]-160},{cam[1]},0) evt.PlayActorClip(i,[[Standing]],true) break end end'})
        for level in range(4):
            steps.extend([{'console':[f'render lod {level}','lua for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=31 and n<=33 then evt.PlayActorClip(i,[[Standing]],true) end end']},{'capture':f'distance-{dist}-lod{level}'}])
tour=base/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'a8-{side}-{place}','--world',world,'--map',mapfile,'--assets',root,
      '--position',*map(str,cam),'--yaw-radians',str(yaw),'--pitch-degrees','-5','--warmup','1','--seconds','40',
      '--set','video.resolution=1600x900','--set','debug.actor_models=true','--set','debug.immortal=true',
      '--set','debug.actor_models_manifest=worlds/mm8/models/actors.yml','--set','gameplay.enemy_health_bars=off',
      '--set','debug.menu_input_tour_path='+str(tour)]
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,env={**os.environ,'TMPDIR':str(P/'work/tmp')},stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(run/'game.log').read_text();(base/'engine.log').write_text(log)
record=json.loads((run/'run.json').read_text())
assert Path(record['assets'])==root and record['status']=='completed'
assert 'Lua failed' not in log and 'Actor model load failed' not in log and 'spawn failed' not in log
if place=='out':assert 'grass=off deco_models=off deco_sprites=off actors=on creature_models=on' in log
assert log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps)
receipt=json.loads((P/f'work/stage/{side}.json').read_text())
receipt.update(record=str(run/'run.json'),roles=roles,camera=record['loaded_camera'],map=mapfile,binary=record['binary_sha256'],
    captures={q.stem:hashlib.sha256(q.read_bytes()).hexdigest() for q in base.glob('*.png')})
(base/'receipt.json').write_text(json.dumps(receipt,indent=2))
