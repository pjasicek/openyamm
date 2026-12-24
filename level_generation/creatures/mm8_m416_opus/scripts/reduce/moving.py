"""moving.py: the installed pirate woman with running clips at the size where LOD2 starts (front, side, back; LOD2 forced) -> work/reduce/film/moving/, sheets review/reduce/6_moving_<clip>.png (enlarged 3 times)"""
import math, os, subprocess, yaml
from pathlib import Path
from PIL import Image, ImageDraw
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_m416_opus'; out = P / 'work/reduce/film/moving'; out.mkdir(parents=True, exist_ok=True); X0, Y0, Z, D = 0, -4800, 81, 1050; N = 16; CL = ('Walk2', 'Attack', 'Death', 'Dead')
st = [{'wait': 6}, {'console': 'render hud off'}, {'console': 'render grass off'}]
for k, (m, yaw) in enumerate(((13, 0), (14, 90), (15, 180))): st += [{'console': f'lua local c=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={X0 - D},y={Y0 + (k - 1) * 190},z={Z},yawDegrees={yaw},hostile=false}} assert(c==1)'}, {'wait': 1.6}, {'console': 'actor immobile last on'}, {'wait': 1.6}]
for c in CL:
    st += [{'console': f'lua for i=261,263 do evt.PlayActorClip(i,[[{c}]],true) end'}]
    for k in range(N if c != 'Dead' else 2): st += [{'capture': f'{c}_{k + 1:02d}'}, {'wait': 0.05}]
(out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=st), sort_keys=False))
r = subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', 'm416-moving', '--world', 'mm8', '--map', 'out02.odm', '--position', str(X0), str(Y0), str(Z), '--yaw-radians', str(math.pi), '--pitch-degrees', '-4', '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={out / "tour.yml"}', '--set', 'debug.model_lod=2', '--set', 'video.vsync=true', '--warmup', '2', '--seconds', '200'], cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, capture_output=True, text=True); (out / 'run.log').write_text(r.stdout + r.stderr); print('exit', r.returncode, len(list(out.glob('*.png'))))
