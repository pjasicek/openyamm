"""Private Emerald Island tours, adapted from the wave's ingame.py."""
import sys
import math
import os
import re
import shutil
import subprocess
from pathlib import Path

import yaml


P=Path(__file__).resolve().parents[1]
PRIV=P/'work/private_game'
assert os.environ['LANE_E']=='1'
run=sys.argv[1]
out=P/'review/stop_b/game'/run
out.mkdir(parents=True,exist_ok=True)
yaw=math.pi/2
x0,y0,z0=12552,900,193
setting='debug.screenshot_tour_path'
extra=[] if run.startswith('old') else ['--extra-mount',str(P/'work/cand/cooked')]
if run.startswith('old_'):run=run[4:]
slow=1
pitch=-6
if run=='portraits':
    extra+=['--set','debug.model_lod=0','--set','video.shadows=true','--set','video.model_shadow_quality=3']
    setup=['render hud off']
    shots=[]
    for i,letter in enumerate('abc'):
        x=x0+(1-i)*230
        setup+=[f'lua local c=evt.SummonMonstersById{{monster={247+i},count=1,radius=0,x={x},y=1420,z=193,yawDegrees=270,hostile=false}} assert(c==1)','actor immobile last on']
        for name,a,d,z in [('body',0,228,116),('front',0,65,207),('angle',45,65,207),('profile',90,65,207)]:
            view=yaw-math.radians(a)
            shots.append(dict(name=letter+'-'+name,commands=setup if not shots else [],position=[round(x-d*math.cos(view)),round(1420-d*math.sin(view)),z],yaw=view,pitch=0,settle_seconds=2 if not shots else .4))
    tour_data=dict(output_dir=str(out),exit=True,shots=shots)
elif run in ('old','new','lod1','lod2','lod3','guard','rear'):
    force=run[-1] if run.startswith('lod') else '0'
    extra+=['--set','debug.model_lod='+force]
    if run in ('old','new','lod1'):extra+=['--set','video.shadows=true','--set','video.model_shadow_quality=3']
    setup=['render hud off']
    actors=[247,404,248,249] if run=='guard' else [247,248,249]
    for k,i in enumerate(actors):
        x=x0+int(((len(actors)-1)/2-k)*165)
        actor_yaw=[135,90,25][k] if run=='rear' else 270
        setup+=[f'lua local c=evt.SummonMonstersById{{monster={i},count=1,radius=0,x={x},y=1420,z=193,yawDegrees={actor_yaw},hostile=false}} assert(c==1)','actor immobile last on']
    shots=[]
    for name,d,pitch_ in [('close',326,-.095),('near',560,-.06)] if run in ('new','old') else [('group',{'lod1':405,'lod2':915,'lod3':2200,'guard':460,'rear':332}[run],-.05)]:
        shots.append(dict(name=name,commands=[] if shots else setup,position=[x0,1420-d,z0],yaw=yaw,pitch=pitch_,settle_seconds=2.2 if not shots else 1))
    tour_data=dict(output_dir=str(out),exit=True,shots=shots)
else:
    setting='debug.menu_input_tour_path'
    y0=1600
    st=[dict(wait=3),dict(console='render hud off'),dict(wait=.2)]
    def snap(name,dt):
        st.extend([dict(wait=dt),dict(capture=name)])
    if run=='motion':
        pitch=-13
        slow=.65
        st.append(dict(console='lua local c,a=evt.SummonMonstersById{monster=248,count=1,radius=0,x=12760,y=1980,z=193,yawDegrees=180,hostile=false} assert(c==1 and evt.MoveActorTo(a[1],12300,1980,193))'))
        for i in range(3):snap(f'walk_{i}',.67)
    elif run in ('profile','over'):
        x0,y0,yaw,pitch=(12852,1980,math.pi,-22) if run=='profile' else (12404,2110,-.8,-34)
        st.append(dict(console='lua local c=evt.SummonMonstersById{monster=249,count=1,radius=0,x=12552,y=1960,z=193,yawDegrees=270,hostile=false} assert(c==1)'))
        st.extend([dict(console='actor immobile last on'),dict(wait=.5),dict(console='actor damage last 99999')])
        snap('corpse',2.4)
    elif run=='fall':
        pitch=-18
        slow=.55
        st.append(dict(console=f'lua local c=evt.SummonMonstersById{{monster=249,count=1,radius=0,x=12552,y=1960,z=193,yawDegrees=270,hostile=false}} assert(c==1)'))
        st.append(dict(console='actor immobile last on'))
        st.extend([dict(wait=.7),dict(console='actor damage last 1')])
        snap('hit',.16)
        st.extend([dict(wait=1.5),dict(console='actor damage last 99999')])
        for i in range(4):snap(f'fall_{i}',.17)
        snap('corpse',2.2)
    else:
        pitch=0
        if run=='speed':extra+=['--set','debug.model_lod=0']
        slow=float(sys.argv[2]) if len(sys.argv)>2 else .32
        d=int(sys.argv[3]) if len(sys.argv)>3 else 670
        st.append(dict(console=f'lua local c=evt.SummonMonstersById{{monster=247,count=1,radius=0,x=12552,y={y0+d},z=193,yawDegrees=270,hostile=true}} assert(c==1)'))
        st.append(dict(wait=float(sys.argv[4]) if len(sys.argv)>4 else 1.97))
        for i in range(int(sys.argv[5]) if len(sys.argv)>5 else 13):snap(f'shot_{i:02}',float(sys.argv[6]) if len(sys.argv)>6 else .07)
    tour_data=dict(output_dir=str(out),exit=True,steps=st)
tour=out/'tour.yml'
tour.write_text(yaml.safe_dump(tour_data,sort_keys=False))
command=['python3','-B',str(PRIV/'run_game.py'),'--binary',str(PRIV/'openyamm'),'--assets',str(PRIV/'assets'),
         '--settings',str(PRIV/'settings.ini'),'astra214-'+run,'--world','mm7','--map','7out01.odm',
         '--position',str(x0),str(y0),str(z0),'--yaw-radians',str(yaw),'--pitch-degrees',str(pitch),
         '--set','debug.immortal=true','--set','gameplay.enemy_health_bars=off','--set','gameplay.combat_text=false','--set',f'{setting}={tour}','--warmup','1','--seconds','85',
         '--set',f'debug.time_scale={slow}','--set','video.vsync=true','--set','video.keep_corpses=true',
         '--set','video.resolution=1280x720',*extra]
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'TMPDIR': str(P / 'work/tmp')},
                            stdout=stream, stderr=stream)
match = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if match and (Path(match[1]) / 'game.log').exists():
    shutil.copy2(Path(match[1]) / 'game.log', out / 'game.log')
    for line in (out / 'game.log').read_text(errors='replace').splitlines():
        if re.search(r'Screenshot tour console|model.*(refus|fail|error)|\berror\b', line, re.I):
            print(line[:220])
pictures = sorted(out.glob('*.png'))
print(f'exit {result.returncode}, {len(pictures)} pictures in {out}')
assert result.returncode==0 and pictures
