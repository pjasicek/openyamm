"""Place the three actual shark bindings in the Shoals at near, middle and far viewing distances."""
import sys
import subprocess
import os
import yaml
from pathlib import Path
from common import P,REPO,save
quality=sys.argv[1]
folder=P/'review/game/after'/('switches-'+quality)
folder.mkdir(parents=True,exist_ok=True)
root=P/'work/stage/roots/after'
steps=[{'console':['render hud off','loc','lua assert(evt.PartyMemberHasEquippedItem(0,1406))']}]
spawn=[]
for i in range(3):
    spawn.extend([f'actor spawn {394+i} 1 {(i-1)*280} 640 680 friendly','actor immobile last on'])
steps.append({'console':spawn})
for dist,levels in [(480,[0,1]),(1150,[1,2]),(2350,[2,3])]:
    spread=270+int(.11*dist)
    steps.append({'console':'lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) '
        'if n and n>=394 and n<=396 and not seen[n] then seen[n]=true '
        f'local x=(n-395)*{spread} evt.SetMapActorPosition(i,x,{dist},700) '
        f'evt.FaceActorTo(i,x-600,{dist-180},700) evt.PlayActorClip(i,[[Standing]],true) end end '
        'assert(seen[394] and seen[395] and seen[396])'})
    for lod in levels:
        steps.extend([{'console':f'render lod {lod}'},{'capture':f'd{dist}-lod{lod}'}])
tour=folder/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(folder),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'shark-switches-{quality}','--assets',root,'--world','mm7',
    '--save',P/'work/diver/diver.oysav','--warmup','0','--seconds','55','--set','video.resolution=1920x1080',
    '--set','video.shadows=true','--set','video.model_shadow_quality='+quality,'--set','debug.actor_models=true',
    '--set','debug.immortal=true','--set','debug.menu_input_tour_path='+str(tour)]
with (folder/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,env={**os.environ,'TMPDIR':str(P/'work/tmp')},stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((folder/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
log=(run/'game.log').read_text()
assert 'Lua failed' not in log and 'Actor model load failed' not in log
assert log.count('Menu tour: saved screenshot:')==6
(folder/'engine.log').write_text(log)
