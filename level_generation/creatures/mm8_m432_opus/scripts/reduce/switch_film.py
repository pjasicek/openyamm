#!/usr/bin/env python3
"""Compare neighbouring colour LODs of installed models at the size where the game switches between them.

    switch_film.py <out folder> <model stem> [<stem> ...] [--mount=<folder with cooked worlds/...>]   (copy of opus_wave/switch_film.py that can film a candidate)

One frozen creature at a time, same camera, one run per forced level (debug.model_lod). Writes sheet.png with one row per
model: LOD0|LOD1 at 500 px, LOD1|LOD2 at 200 px, LOD2|LOD3 at 80 px, each at the shown size and enlarged to 360 px.
"""
import json, math, os, re, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import yaml
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[5]
out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True); again = '--sheet' in sys.argv; mount = next((x[8:] for x in sys.argv if x.startswith('--mount=')), None); stems = [x for x in sys.argv[2:] if not x.startswith('--')]
rows = {}
for w in ('mm6', 'mm7', 'mm8'):
    text = yaml.safe_load((R / f'assets_dev/worlds/{w}/models/actors.yml').read_text())
    for r in (text if isinstance(text, list) else [x for v in text.values() if isinstance(v, list) for x in v]):
        if isinstance(r, dict) and r.get('descriptor'):
            rows.setdefault(Path(str(r.get('model', ''))).stem, []).append(r)
ids = {}
for l in (R / 'assets_dev/engine/data_tables/monster_data.txt').read_text(encoding='latin1').splitlines():
    c = l.split('\t')
    if len(c) > 9 and c[0].isdigit(): ids.setdefault(c[2].strip(), int(c[0]))
pick = {s: next(ids[r['descriptor']] for r in rows[s] if r['descriptor'] in ids) for s in stems}
print(pick)
X, Y, Z = -520, -4400, 81
FIRST = 261            # index of the first summoned actor on out02.odm
D = {500: 420, 200: 960, 80: 2300}
def run(level):
    shots = []; pixels = {0: [500], 1: [500, 200], 2: [200, 80], 3: [80]}[level]
    for j, s in enumerate(stems):
        for k, px in enumerate(pixels):
            c = (['render hud off', 'render grass off'] if not shots else []) + ([] if k else [
                f'lua evt.SetMapActorPosition({FIRST + j - 1},9000,-9000,300)' if j else 'render hud off',
                f'lua local c=evt.SummonMonstersById{{monster={pick[s]},count=1,radius=0,x={X},y={Y},z={Z},yawDegrees=20,hostile=false}} assert(c==1)',
                'actor immobile last on'])
            shots.append(dict(name=f'{s}_{px}', commands=c, position=[X + D[px], Y, Z + 60], yaw=math.pi, pitch=-math.atan(95 / D[px]),
                              settle_seconds=0.6 if k else 2.0))
    d = out / f'lod{level}'; d.mkdir(exist_ok=True); t = d / 'tour.yml'
    yaml.safe_dump(dict(output_dir=str(d), settle_seconds=.5, exit=True, shots=shots), t.open('w'), sort_keys=False, width=100000)
    cmd = [str(R / 'level_generation/creatures/opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'switch-{out.name}-{level}', *(['--binary', os.environ['GAME']] if 'GAME' in os.environ else []),
           '--world', 'mm8', '--map', 'out02.odm', '--position', '0', str(Y), str(Z), '--yaw-radians', str(math.pi), '--pitch-degrees', '0',
           '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={t}', '--set', f'debug.model_lod={level}', '--warmup', '2',
           '--seconds', '200', '--set', 'video.vsync=true', *(['--extra-mount', mount] if mount else [])]
    with (d / 'run.log').open('w') as f:
        code = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=f, stderr=f).returncode
    print('level', level, 'exit', code, len(list(d.glob('*.png'))), 'pictures', flush=True)
if not again:
    with ThreadPoolExecutor(1) as pool: list(pool.map(run, range(4)))
H = {500: 520, 200: 230, 80: 96}; wide = 1500; o = Image.new('RGB', (wide, 380 * len(stems)), (20, 20, 24)); q = ImageDraw.Draw(o)
for j, s in enumerate(stems):
    x = 0
    for px, a, b in ((500, 0, 1), (200, 1, 2), (80, 2, 3)):
        for lv in (a, b):
            f = next((out / f'lod{lv}').glob(f'*{s}_{px}.png'), None)
            if f is None: x += 240; continue
            m = Image.open(f).convert('RGB'); w, h = m.size; hh = int(H[px] * h / 900); ww = int(hh * 0.66)
            c = m.crop((w // 2 - ww // 2, h // 2 - hh // 2, w // 2 + ww // 2, h // 2 + hh // 2)).resize((238, 360), Image.LANCZOS)
            o.paste(c, (x, 380 * j + 18)); q.text((x + 3, 380 * j + 3), f'{s} LOD{lv} @{px}px', fill=(255, 255, 0)); x += 240
        x += 15
o.save(out / 'sheet.png'); print(out / 'sheet.png')
