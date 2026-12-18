"""Lead's game check: the faces of the three tiers from 1 m and 1.5 m, where a player stands to talk. Usage: lead_headshot.py <run name>"""
import math,os,subprocess,sys
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1]; R=P.parents[2]
out=P/'review/ingame'/sys.argv[1]; out.mkdir(parents=True,exist_ok=True)
x0,y0,z0,deg=-3718.,3246.,1.,192.456; yaw=math.radians(deg)
at=lambda d,s:(round(x0+math.cos(yaw)*d-math.sin(yaw)*s),round(y0+math.sin(yaw)*d+math.cos(yaw)*s))
setup=[]; shots=[]
for i,s in zip((598,599,600),(-170,0,170)):
    x,y=at(520,s)
    setup+=[f'lua local c=evt.SummonMonstersById{{monster={i},count=1,radius=0,x={x},y={y},z={z0},yawDegrees={round((deg+180)%360)},hostile=false}} assert(c==1)','actor immobile last on']
for tier,s in zip('ABC',(-170,0,170)):
    for name,d in (('1m',106),('1m5',158)):
        x,y=at(520-d,s)
        shots.append(dict(name=f'{tier}_{name}',commands=setup if not shots else [],position=[x,y,z0],yaw=yaw,pitch=-math.atan(26/d),settle_seconds=3. if not shots else 1.5))
tour=out/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(out),settle_seconds=1.5,exit=True,shots=shots),sort_keys=False))
with (out/'render.log').open('w') as f:
    r=subprocess.run([str(R/'tools/heavy.sh'),'6',str(R/'tools/run_game.sh'),'--isolated','mm6_fmp_astra-'+sys.argv[1],'--world','mm6','--map','oute3.odm','--position',str(x0),str(y0),str(z0),
        '--yaw-radians',str(yaw),'--pitch-degrees','0','--set','debug.immortal=true','--set',f'debug.screenshot_tour_path={tour}','--warmup','2','--seconds','70'],cwd=R,env={**os.environ,'SDL_AUDIODRIVER':'dummy'},stdout=f,stderr=f)
print('exit',r.returncode,sorted(p.name for p in out.glob('*.png')))
