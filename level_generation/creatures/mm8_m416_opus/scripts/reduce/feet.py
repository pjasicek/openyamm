"""feet.py: feet of the installed pirate woman (13) beside another installed character in the normal game, both put down by the game itself -> work/reduce/film/feet/"""
import math, os, subprocess, sys, yaml
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_m416_opus'; out = P / 'work/reduce/film/feet'; out.mkdir(parents=True, exist_ok=True); X, Y, Z = 11300, 3300, 62; other = sys.argv[1]
st = [{'wait': 5}, {'console': 'render hud off'}, {'console': 'render grass off'}]
for m, dx in ((13, -70), (other, 70)): st += [{'console': f'lua local c=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={X + dx},y={Y - 300},z={Z + 100},yawDegrees=60,hostile=false}} assert(c==1)'}, {'wait': 2.5}, {'console': 'actor immobile last on'}]
st += [{'wait': 2}, {'console': 'lua for i=90,130 do local m=evt.GetMapActorMonsterId(i) if m then print([[feet]],i,m,evt.GetMapActorPosition(i)) end end'}, {'capture': 'feet_01'}, {'wait': 1}, {'console': 'actor kill 700'}]
for k in range(8): st += [{'wait': .15}, {'capture': f'death_{k + 1:02d}'}]
(out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=st), sort_keys=False, width=100000))
r = subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', 'm416-feet', '--world', 'mm8', '--map', '7out01.odm', '--position', str(X), str(Y), str(Z), '--yaw-radians', str(math.radians(270)), '--pitch-degrees', '-28', '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={out / "tour.yml"}', '--set', 'video.model_shadow_quality=3', '--set', 'video.shadows=true', '--set', 'video.vsync=true', '--warmup', '2', '--seconds', '200'], cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, capture_output=True, text=True); (out / 'run.log').write_text(r.stdout + r.stderr); print('exit', r.returncode, len(list(out.glob('*.png'))))
