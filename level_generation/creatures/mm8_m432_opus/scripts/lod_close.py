#!/usr/bin/env python3
"""lod_close.py <run> [levels]: head and feet of the candidate at forced far levels, from four sides, much nearer than the game shows them -> review/ingame/<run>_lodclose.png (one row per level). VIEW=chest: chest and collar from the front, back, sides, below and above -> <run>_chest.png."""
import math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if (Path(__file__).resolve().parents[1] / 'work/PAUSE').exists(): raise SystemExit('paused: work/PAUSE exists, nothing started')
import yaml
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; run_ = sys.argv[1]; LV = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0123')]; X, Y, Z = -520, -4400, 81
SH = [('head', 110, a, 172) for a in (20, 110, 200, 290)] + [('feet', 120, a, 20) for a in (110, 200, 290)]
CH = os.environ.get('VIEW') == 'chest'; NAME = 'chest' if CH else 'lodclose'
if CH: SH = [('chest', 115, a, 160, u) for u, aa in ((8, (20, 65, 200, 335)), (-75, (20, 200)), (80, (20, 200))) for a in aa]
def go(l):
    d = P / f'review/ingame/{run_}_{NAME}/{l}'; d.mkdir(parents=True, exist_ok=True); shots = []
    for i, (n, r, a, h, *u) in enumerate(SH):
        t = math.radians(a - 20); x, y = X + r * math.cos(t), Y + r * math.sin(t); up = u[0] if u else 45 if n == 'feet' else 8
        shots.append(dict(name=f'{i}_{n}', commands=[] if i else ['render hud off', 'render grass off', f'lua local c=evt.SummonMonstersById{{monster=25,count=1,radius=0,x={X},y={Y},z={Z},yawDegrees=20,hostile=false}} assert(c==1)', 'actor immobile last on'], position=[x, y, Z + h + up - 160], yaw=math.atan2(Y - y, X - x), pitch=-math.atan(up / r), settle_seconds=.6 if i else 2.))
    t = d / 'tour.yml'; yaml.safe_dump(dict(output_dir=str(d), settle_seconds=.5, exit=True, shots=shots), t.open('w'), sort_keys=False, width=100000)
    cmd = [str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'{NAME}-{run_}-{l}', '--world', 'mm8', '--map', 'out02.odm', '--position', '0', str(Y), str(Z), '--yaw-radians', str(math.pi), '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={t}', '--set', f'debug.model_lod={l}', '--warmup', '2', '--seconds', '120', '--extra-mount', str(P / 'work/cand/cooked'), '--set', 'video.vsync=true']
    with (d / 'run.log').open('w') as f: print(l, 'exit', subprocess.run(cmd, cwd=R, stdout=f, stderr=f).returncode, flush=True)
with ThreadPoolExecutor(2) as p: list(p.map(go, LV))
o = Image.new('RGB', (380 * len(SH), 420 * len(LV)))
for j, l in enumerate(LV):
    for i, (n, *_) in enumerate(SH):
        f = next((P / f'review/ingame/{run_}_{NAME}/{l}').glob(f'*{i}_{n}.png'), None)
        if f: m = Image.open(f).convert('RGB'); w, h = m.size; k = h * .36; o.paste(m.crop((int(w / 2 - k * .905), int(h / 2 - k), int(w / 2 + k * .905), int(h / 2 + k))).resize((380, 420), Image.LANCZOS), (380 * i, 420 * j))
o.save(P / f'review/ingame/{run_}_{NAME}.png'); print('done')
