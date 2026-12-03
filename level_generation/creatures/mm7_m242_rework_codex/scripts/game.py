"""Capture matching MM7 actors through their actual bindings on Emerald Island and in the Dragon's Lair."""
from common import *
import os,subprocess,yaml
repo=REPO
version,place=sys.argv[1:3]
base=P/'review/game'/version/place; base.mkdir(parents=True,exist_ok=True)
if place in ('out','switch'):
    mapfile='7out01.odm'; camera=[15696,7460,96]; yaw=np.pi/2
    actors=[[15563,7860,96],[15696,7860,96],[15829,7860,96]]
    if place=='switch':
        camera=[21000,18200,96]
        actors=[[20900,18700,96],[21000,18700,96],[21100,18700,96]]
else:
    mapfile='7d28.blv'; camera=[752,2229,1]; yaw=np.pi
    actors=[[362,2097,1],[362,2229,1],[362,2361,1]]
steps=[{'wait':.25},{'console':'render hud off'},{'console':'loc'}]
if place=='in':
    # Clear the existing dragon before summoning the subjects: it can kill a ghost during the tour.
    steps.extend([{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'},{'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'}])
for i,pos in enumerate(actors):
    steps.extend([{'console':'actor spawn %s 1 %s %s %s friendly'%((268+i),*pos)},{'console':'actor immobile last on'}])
for offset,pos in enumerate(actors):
    steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={268+offset} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end'})
for clip,delay in ([] if place=='switch' else [('Standing',.32),('Walking',.32),('Attack',1.164),('Hit',.29),('Death',1.2),('Dead',.3)]):
    # Turn each actor three quarters so the lunging claw remains visible against the torso.
    dx,dy=(245,-400) if place=='out' else (390,245)
    xs=','.join(str(q[0]+dx) for q in actors);ys=','.join(str(q[1]+dy) for q in actors)
    steps.append({'console':f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=268 and n<=270 and not seen[n] then assert(not evt.IsMapActorDead(i)) seen[n]=true local xs={{{xs}}} local ys={{{ys}}} evt.FaceActorTo(i,xs[n-267],ys[n-267],0) evt.PlayActorClip(i,[[{clip}]],true) end end assert(seen[268] and seen[269] and seen[270])'})
    # MenuInputTour waits 350 ms after every console step, before reading the next step.
    if delay>.35: steps.append({'wait':max(0,delay-.35)})
    steps.append({'capture':clip.lower()})
    if place=='in' and clip in ('Death',):
        (base/'phases').mkdir(exist_ok=True)
        for q in range(1,5): steps.append({'capture':f'phases/{clip.lower()}-{q}'})
if version=='candidate' and place=='out':
    for lod in range(4):
        steps.append({'console':f'render lod {lod}'})
        for clip in ['Standing','Dead']:
            steps.append({'console':f'lua for i=0,399 do local n=evt.GetMapActorMonsterId(i) if n and n>=268 and n<=270 then evt.PlayActorClip(i,[[{clip}]],true) end end'})
            steps.append({'capture':f'lod{lod}-{clip.lower()}'})
if place=='switch':
    from review1_ranges import ranges
    distances=ranges(OUT)
    (base/'ranges.json').write_text(json.dumps(distances,indent=2)+'\n')
    for level,distance in distances.items():
        for offset in range(3):
            dx=round((offset-1)*.26*distance)
            x=camera[0]+dx;y=camera[1]+round(np.sqrt(distance**2-dx**2))
            steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={268+offset} then evt.SetMapActorPosition(i,{x},{y},96) local ax,ay=evt.GetMapActorPosition(i) assert(math.abs(ax-{x})<2 and math.abs(ay-{y})<2) evt.FaceActorTo(i,{x},{y-400},96) break end end'})
        for lod in (level-1,level):
            steps.extend([{'console':f'render lod {lod}'},
                {'console':'lua local nseen=0 for i=0,399 do local n=evt.GetMapActorMonsterId(i) if n and n>=268 and n<=270 then evt.PlayActorClip(i,[[Standing]],true) nseen=nseen+1 end end assert(nseen>=3)'},
                {'capture':f'switch{level}-lod{lod}'}])
tour=base/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[str(repo/'tools/run_game.sh'),'--isolated',f'a16-m242-{version}-{place}','--world','mm7','--map',mapfile,'--assets',str(P/'work/stage/roots'/version),'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-1','--set','debug.actor_models=true','--set','debug.immortal=true','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','65']
if place=='switch':args.extend(['--set','video.shadows=true'])
env={**os.environ,'TMPDIR':str(P/'work/tmp'),'OPENYAMM_START_MINIMIZED':'1'}
with (base/'launch.log').open('w') as log:
    subprocess.run(args,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)

runpath=Path((base/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(runpath/'game.log').read_text()
if place=='switch':
    import re
    start=re.search(r'Startup camera: x=([-\d.]+) y=([-\d.]+)',log)
    assert start and max(abs(float(value)-expected) for value,expected in zip(start.groups(),camera[:2]))<1
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps), str(runpath)
(base/'run.txt').write_text(str(runpath)+'\n')


import hashlib,shutil
meta=json.loads((runpath/'run.json').read_text())
assert Path(meta['assets'])==P/'work/stage/roots'/version
cooked=Glb(Path(meta['assets'])/'worlds/mm7/models/mm7_m242.glb')
wanted=hashlib.sha256((OUT if version=='candidate' else OLD).read_bytes()).hexdigest()
assert cooked.json['asset']['extras']['openyamm_cooked']['source_sha256']==wanted
(base/'receipt.json').write_text(json.dumps(dict(asset_root=meta['assets'],source_sha256=wanted,
    captures=[step['capture'] for step in steps if 'capture' in step]),indent=2)+'\n')
shutil.copyfile(runpath/'game.log',base/'engine.log')
