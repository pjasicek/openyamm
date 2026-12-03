"""Frame the nine staged actors at near, middle and far ranges in the MM7 arena."""
import subprocess,json,yaml
from common import *
place=P/'review/game/distance'
place.mkdir(parents=True,exist_ok=True)
arena=yaml.safe_load((P.parent/'mm7_m352_rework_codex/review/arena_mm7/arena.yml').read_text())
arena['name']='human2-distance'
for k,mon in enumerate(arena['monsters']):mon['monster_id']=367+k
(place/'arena.yml').write_text(yaml.safe_dump(arena,sort_keys=False))
shots=[]
for dist in (290,720,1800):
    for k,mon in enumerate(arena['monsters']):
        x,y,z=mon['position'];cam=[x,y-dist,z];yaw=np.pi/2
        if dist==1800:
            dx=1250 if k in [0,1,5,6] else -1250
            cam=[x+dx,y-1295,z];yaw=float(np.arctan2(1295,-dx))
        shots.append(dict(name=f'{367+k}_{dist}',position=cam,yaw=yaw,pitch=-.2*290/dist,
                          commands=['render hud off']))
tour=place/'tour.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(place),settle_seconds=.34,exit=True,shots=shots),sort_keys=False))
with (place/'launch.log').open('w') as log:
    subprocess.run([ROOT/'tools/run_game.sh','--isolated','mm7-m362-distance','--world','mm7','--map',arena['map'],'--assets',P/'work/runtime_root','--warmup','1','--seconds','80','--set','debug.actor_models=true','--set','gameplay.enemy_health_bars=off','--set','debug.ai_arena_path='+str(place/'arena.yml'),'--set','debug.screenshot_tour_path='+str(tour)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
assert len(list(place.glob('*.png')))==len(shots)
