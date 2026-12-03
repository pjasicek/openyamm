"""Record a natural pursuit and a matched set of posed actors in the underwater Shoals."""
import math
import os
import subprocess
import sys
import yaml
from pathlib import Path
from common import P, REPO, OLD, OUT, Glb, save, sha

side,mode=sys.argv[1:]
out=P/'review/game'/side/mode
out.mkdir(parents=True,exist_ok=True)
root=P/'work/stage/roots'/side
z=667
cam=[0,0,641]
live=mode=='pursuit'
water_y=1250 if live else 530
xs=[-260,0,260] if live else [-210,0,210]
steps=[]
def console(command): steps.append({'console':command})
def each(code):
    return ('lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) '
            'if n and n>=394 and n<=396 and not seen[n] then seen[n]=true local xs={'
            +','.join(map(str,xs))+'} local x=xs[n-393] '+code+
            ' end end assert(seen[394] and seen[395] and seen[396])')
console(['render hud off','loc','lua assert(evt.PartyMemberHasEquippedItem(0,1406))'])
spawn=[]
for i,x in enumerate(xs):
    spawn.append(f"actor spawn {394+i} 1 {x} {water_y} {z}"+('' if live else ' friendly'))
    if not live: spawn.append('actor immobile last on')
console(spawn)
console(each(f'evt.SetMapActorPosition(i,x,{water_y},{z}) '+('' if live else
    f'evt.FaceActorTo(i,x-600,{water_y-250},{z})')))
if live:
    console(f'video start {out}/swim.mp4 30')
    console(each('local a,b,c=evt.GetMapActorPosition(i) print([[A18 START]],n,a,b,c)'))
    steps.extend([{'wait':.85},{'capture':'approach'},{'wait':1.15}])
    console(each('local a,b,c=evt.GetMapActorPosition(i) print([[A18 END]],n,a,b,c)'))
    steps.extend([{'wait':.7},{'capture':'close'}])
    console('video stop')
else:
    for clip,dt in [('Standing',.35),('Walking',.35),('Attack',.593),('Hit',.35),('Death',1.45),('Dead',.35)]:
        console(each(f'evt.SetMapActorPosition(i,x,{water_y},{z}) evt.FaceActorTo(i,x-600,{water_y-250},{z}) '
                     f'evt.PlayActorClip(i,[[{clip}]],true)'))
        if dt>.35: steps.append({'wait':dt-.35})
        steps.append({'capture':clip.lower()})
    for lod in range(4):
        console([f'render lod {lod}',each(f'evt.SetMapActorPosition(i,x,{water_y},{z}) '
            f'evt.FaceActorTo(i,x-600,{water_y-250},{z}) evt.PlayActorClip(i,[[Standing]],true)')])
        steps.append({'capture':f'lod{lod}'})
tour=out/'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'shark-{side}-{mode}','--assets',root,'--world','mm7','--save',P/'work/diver/diver.oysav','--map','7out15.odm',
    '--position',*map(str,cam),'--yaw-radians',str(math.pi/2),'--pitch-degrees','-3','--warmup','0','--seconds','75',
    '--set','video.resolution=1280x720','--set','debug.actor_models=true','--set','debug.immortal=true',
    '--set','gameplay.enemy_health_bars=off','--set','debug.menu_input_tour_path='+str(tour)]
with (out/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,env={**os.environ,'TMPDIR':str(P/'work/tmp')},stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((out/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(run/'game.log').read_text()
(out/'engine.log').write_text(log)
assert 'Lua failed' not in log and 'Lua does not load' not in log and 'spawn failed' not in log and 'Actor model load failed' not in log
assert log.count('Menu tour: saved screenshot:')==sum('capture' in step for step in steps),str(run)
import json
assert Path(json.loads((run/'run.json').read_text())['assets'])==root
candidate=root/'worlds/mm7/models/mm7_m394.glb'
assert Glb(candidate).json['asset']['extras']['openyamm_cooked']['source_sha256']==sha(OLD if side=='before' else OUT)
save(out/'receipt.json',dict(root=str(root),runtime_sha256=sha(candidate),map='7out15.odm',
    mode=mode,frames=[s['capture'] for s in steps if 'capture' in s]))
