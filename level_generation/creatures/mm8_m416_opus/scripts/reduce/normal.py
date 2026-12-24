"""normal.py: the installed pirate woman in the normal game at the place of shadowfilm.sh (no freeze, no placed height, her own AI): she walks up, is killed, lies; shadow quality 3 -> work/reduce/film/normal/"""
import math, os, subprocess, yaml
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_m416_opus'; out = P / 'work/reduce/film/normal'; out.mkdir(parents=True, exist_ok=True); X, Y, Z = 11300, 3300, 62
where = lambda t: {'console': f'lua local s=[[{t}]] for i=0,900 do local m=evt.GetMapActorMonsterId(i) if not m then break end if m>=13 and m<=15 then local x,y,z=evt.GetMapActorPosition(i) s=s..[[ / ]]..i..[[ ]]..x..[[ ]]..y..[[ ]]..z end end print(s)'}
st = [{'wait': 5}, {'console': 'render hud off'}, {'console': 'render grass off'}]
for m, dx, d in ((13, -110, 1100), (14, 20, 1250), (15, 150, 1400)): st += [{'console': f'lua local c=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={X + dx},y={Y - d},z={Z + 200},yawDegrees=90,hostile=true}} assert(c==1)'}]
st += [{'wait': .8}, {'console': 'lua print([[probe]],evt.GetMapActorPosition(0))'}, where('start')]
for k in range(24): st += [{'capture': f'walk_{k + 1:02d}'}, {'wait': .2}]
st += [where('before death'), {'console': 'actor kill 5000'}]
for k in range(12): st += [{'capture': f'death_{k + 1:02d}'}, {'wait': .12}]
st += [{'wait': 1.5}, {'capture': 'corpse_01'}, where('corpse'), {'console': 'render grass on'}, {'wait': 1}, {'capture': 'corpse_02'}]
(out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=st), sort_keys=False, width=100000))
r = subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', 'm416-normal', '--world', 'mm8', '--map', '7out01.odm', '--position', str(X), str(Y), str(Z), '--yaw-radians', str(math.radians(270)), '--pitch-degrees', '-8', '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={out / "tour.yml"}', '--set', 'video.model_shadow_quality=3', '--set', 'video.shadows=true', '--set', 'video.vsync=true', '--warmup', '2', '--seconds', '200'], cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, capture_output=True, text=True); (out / 'run.log').write_text(r.stdout + r.stderr); print('exit', r.returncode, len(list(out.glob('*.png'))))
