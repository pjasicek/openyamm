"""The shot with the painted model: film.py jobs -> work/tmp/film.json for close.sh; film.py join -> review/claude/stop_b/attack.mp4 (victim's eye, his right, his left; full speed, then a fifth) and attack_eye.png (every third key of the clip from the victim's eye)."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[2]; F = P / 'work/tmp/film'; F.mkdir(exist_ok=True); N = 115; V = [('eye', 0, 0, 1.75, 2.4), ('right', -90, 4, 1.9, 3.5), ('left', 60, 6, 1.9, 3.5)]; O = P / 'review/claude/final'
if sys.argv[1] == 'jobs':
    json.dump([dict(glb=str(P / 'work/ready_b3/mm8_m632.glb'), attach=[[str(P / 'work/ready_b3/mm8_m632_crossbow_astra.glb'), 'Crossbow']], clip='Attack', times=[i / 60 for i in range(N)], shots=[[str(F / f'{n}_#.png'), [0, 0, .78], az, el, s, d, 540] for n, az, el, s, d in V])], open(P / 'work/tmp/film.json', 'w'))
else:
    im = [[Image.open(F / f'{n}_{i:03d}.png').convert('RGB') for n, *_ in V] for i in range(N)]; f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1620x540', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', str(O / 'attack.mp4')], stdin=subprocess.PIPE); rows = []
    for a in im: c = Image.new('RGB', (1620, 540)); [c.paste(x, (k * 540, 0)) for k, x in enumerate(a)]; rows.append(c.tobytes())
    for r in rows + rows + [r for r in rows for _ in range(5)]: f.stdin.write(r)
    f.stdin.close(); f.wait()
    for k, (n, *_) in enumerate(V): s = im[::3]; W = 10; o = Image.new('RGB', (W * 270, 270 * -(-len(s) // W))); [o.paste(a[k].resize((270, 270)), (i % W * 270, i // W * 270)) for i, a in enumerate(s)]; o.save(O / f'attack_{n}.png')
