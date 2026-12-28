"""Film sheets from the review viewer (installed models): film.py <out.png> <model> <role> <t0> <t1> <count> <views,...>. Needs the review server on 8912."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
H = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/attack_review'); out, m, role, t0, t1, n, views = sys.argv[1:8]; t0, t1, n = float(t0), float(t1), int(n)
ts = [round((t0 + (t1 - t0) * i / (n - 1)) * 30) / 30 for i in range(n)]
with tempfile.TemporaryDirectory() as d:
    items = [['setup', "viewer.click('modes','new')"]] + [[f'{v}_{i:02d}', f"viewer.selectRole('{role}'); viewer.click('views','{v}'); viewer.setTime({t:.4f})"] for v in views.split(',') for i, t in enumerate(ts)]
    Path(d, 'c.json').write_text(json.dumps({m: items}))
    r = subprocess.run(['node', str(H.parent / 'viewer/shots.mjs'), d, m, '1100x900', str(Path(d, 'c.json'))], env={**os.environ, 'SET': 'leadf'}, capture_output=True, text=True, timeout=590); print(r.stdout[-300:], r.stderr[-300:])
    if os.environ.get('RAW'): Image.open(Path(d, f'{m}_{views.split(",")[0]}_00.png')).save(os.environ['RAW'])
    box = [int(x) for x in os.environ.get('BOX', '0,0,1100,900').split(',')]; cols = 8; rows = []
    for v in views.split(','):
        ims = []
        for i, t in enumerate(ts):
            im = Image.open(Path(d, f"{m}_{v}_{i:02d}.png")).convert("RGB").crop(box); ImageDraw.Draw(im).text((8, 8), f'{v} frame {round(t * 30)}  {t:.2f} s', fill=(255, 255, 0)); ims.append(im.resize((round(im.width * 480 / im.height), 480), 1))
        rows += [ims[k:k + cols] for k in range(0, n, cols)]
    w, h = rows[0][0].size; s = Image.new('RGB', (w * cols, h * len(rows)), (90, 92, 96))
    for y, r_ in enumerate(rows):
        for x, im in enumerate(r_): s.paste(im, (x * w, y * h))
    s.save(out); print(out, s.size)
