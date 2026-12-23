#!/usr/bin/env python3
"""moves.py : one film of the INSTALLED pirates on the beach of out02 (MM8): idle (Fidget comes up by itself), small hits (Hit), then hostile from far away (run or sprint, attack).
Pictures: work/reduce/bench/moves/ ; the game picks the clips, so look which ones came up."""
import math, os, re, shutil, subprocess; from pathlib import Path; import yaml
P = Path(__file__).resolve().parents[2]; R = P.parents[2]; O = P / 'work/reduce/bench/moves'; O.mkdir(parents=True, exist_ok=True)
x0, y0, z0, deg = 0., -4800., 81., 180.; yaw = math.radians(deg)
ahead = lambda d, s=0.: (round(x0 + math.cos(yaw) * d - math.sin(yaw) * s), round(y0 + math.sin(yaw) * d + math.cos(yaw) * s))
s = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .3}]
for i, side in ((10, -130), (11, 0), (12, 130)):
    X = ahead(420, side); s += [{'console': f'actor spawn {i} 1 {X[0]} {X[1]} {z0:g} friendly'}, {'wait': .3}, {'console': 'actor immobile last on'}, {'wait': .3}]
for k in range(40): s += [{'capture': f'idle_{k:02d}'}, {'wait': .3}]
for h in range(3):
    s += [{'console': f'actor damage last-{h} 25'}]
    for k in range(6): s += [{'capture': f'hit_{h}{k}'}, {'wait': .05}]
    s += [{'wait': .8}]
s += [{'console': 'actor kill 3000'}, {'wait': 2.5}, {'capture': 'corpses'}]
for i, side in ((10, -200), (11, 0), (12, 200)):
    X = ahead(1500, side); s += [{'console': f'actor spawn {i} 1 {X[0]} {X[1]} {z0:g}'}, {'wait': .2}]
for k in range(50): s += [{'capture': f'run_{k:02d}'}, {'wait': .1}]
(O / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(O), exit=True, steps=s), sort_keys=False))
cmd = ['timeout', '300', str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', 'mm8_m412_opus-rd-moves', '--world', 'mm8', '--map', 'out02.odm', '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-6',
       '--set', 'debug.immortal=true', '--set', f"debug.menu_input_tour_path={O / 'tour.yml'}", '--warmup', '2', '--seconds', '120', '--set', 'video.vsync=true']
with (O / 'render.log').open('w') as f: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=f, stderr=f)
m = re.search(r'^Isolated run: (.+)$', (O / 'render.log').read_text(), re.M)
if m and (Path(m[1]) / 'game.log').exists():
    shutil.copy2(Path(m[1]) / 'game.log', O / 'game.log'); [print(x[:220]) for x in (O / 'game.log').read_text(errors='replace').splitlines() if re.search(r'load failed|model.*(refus|fail|error)|Lua failed|m412', x, re.I) and 'saved screenshot' not in x][:12]
print('exit', r.returncode, len(list(O.glob('*.png'))), 'pictures')
