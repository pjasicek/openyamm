"""Sample a small camera move at each forced LOD, with the HUD hidden."""
from pathlib import Path
import math,os,subprocess,sys,yaml
p=Path(__file__).resolve().parents[1]
repo=p.parents[2]
work=p/'work/s5'
version=sys.argv[1]
assert version in ('installed','candidate')
dir=work/f'pan_{version}'
dir.mkdir(exist_ok=True)
assets=repo/'assets_dev' if version=='installed' else work/'play/work/s4/game/assets_dev'
assert (assets/'worlds/mm7/models/mm7_m362.glb').is_file()
yaw=math.pi/2
setup=['render hud off','lua local c=evt.SummonMonstersById{monster=367,count=1,radius=0,x=12552,y=1420,z=193,yawDegrees=270,hostile=false} assert(c==1)','actor immobile last on']
shots=[]
for level,d in enumerate([340,340,860,2120]):
    for i in range(4):
        commands=[] if i else [f'render lod {level}']
        shots.append(dict(name=f'lod{level}_{i}',commands=(setup if not shots else [])+commands,
                          position=[12552,1420-d,193],yaw=yaw+.00061*i,pitch=-88/d,
                          settle_seconds=3.0 if not shots else 1.0 if not i else .3))
tour=dir/'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(dir),exit=True,shots=shots),sort_keys=False))
cmd=[str(repo/'tools/heavy.sh'),'6','timeout','150',str(repo/'tools/run_game.sh'),'--isolated','astra-m362-pan-'+version,
     '--world','mm7','--map','7out01.odm','--position','12552','900','193','--yaw-radians',str(yaw),'--pitch-degrees','0',
     '--set','debug.immortal=true','--set',f'debug.screenshot_tour_path={tour}','--warmup','2',
     '--seconds','85','--assets',str(assets),'--set','video.vsync=true']
with (dir/'run.log').open('w') as stream:
    subprocess.run(cmd,check=True,cwd=repo,env={**os.environ,'SDL_AUDIODRIVER':'dummy'},stdout=stream,stderr=stream)
assert len(list(dir.glob('*.png')))==len(shots)
