"""Per-tier flame cage colour: the base's own cage textures (fie1_flame, fie1_fringe, fie1_fx from mm6_fie1) re-ramped
by heat, alpha and layout untouched (so the uv scroll and the fx atlas cells stay as they are).
heat t = (0.25 R + 0.65 G + 0.10 B) / 255 of the MM6 fire (dark red ~0.17, orange ~0.4, yellow ~0.85, white 1);
each tier maps t through its colour ramp:
  b  hotter fire: yellow-white flames with orange only at the coolest edges;
  c  Energy Elemental (Maestro xm1042): deep blue-violet edges, violet body, white cores; the fx atlas (attack flare,
     death bursts) on a blue-violet -> cyan-white ramp (Maestro's attack flare is cyan-white).
Tier a keeps the base textures. Writes textures/cage_<tier>_<flame|fringe|fx>.png and a preview sheet.
Usage: cage_tiers.py <base glb> <out dir> <preview png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

# heat percentiles of fie1_flame (alpha > 32): p5 0.40, p25 0.55, p50 0.69, p75 0.81, p95 0.88 (fringe p50 0.50,
# fx p50 0.67): the stops keep the median saturated and leave white to the top ~5 % (fe5's first ramps went cream
# and milky once the blended layers stacked)
RAMPS = {
    'b': [(0.0, (225, 80, 10)), (0.4, (255, 150, 20)), (0.6, (255, 195, 35)), (0.75, (255, 225, 70)),
          (0.88, (255, 245, 150)), (1.0, (255, 255, 230))],
    'c': [(0.0, (40, 10, 120)), (0.4, (70, 30, 190)), (0.6, (120, 60, 245)), (0.75, (165, 110, 255)),
          (0.88, (215, 185, 255)), (1.0, (250, 245, 255))],
    'c_fx': [(0.0, (50, 30, 190)), (0.5, (90, 100, 250)), (0.75, (150, 190, 255)), (0.9, (210, 235, 255)),
             (1.0, (255, 255, 255))],
}


def ramp(img, stops):
    a = np.asarray(img.convert('RGBA')).astype(np.float64)
    t = np.clip((0.25 * a[..., 0] + 0.65 * a[..., 1] + 0.10 * a[..., 2]) / 255, 0, 1)
    xs = [s for s, _ in stops]
    out = a.copy()
    for c in range(3):
        out[..., c] = np.interp(t, xs, [col[c] for _, col in stops])
    out[a[..., 3] == 0, :3] = 0
    return Image.fromarray(np.round(out).astype(np.uint8), 'RGBA')


g = Glb(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
imgs = {im['name']: g.image(i) for i, im in enumerate(g.doc['images']) if im.get('name', '').startswith('fie1_')}
tiles = []
for tier in ('b', 'c'):
    for part in ('flame', 'fringe', 'fx'):
        stops = RAMPS.get(f'{tier}_{part}', RAMPS[tier])
        im = ramp(imgs[f'fie1_{part}'], stops)
        im.save(out / f'cage_{tier}_{part}.png')
        print('CAGE', tier, part, im.size)
# preview: each texture over dark grey, rows a / b / c
rows = []
for tier in ('a', 'b', 'c'):
    row = []
    for part in ('flame', 'fringe', 'fx'):
        im = imgs[f'fie1_{part}'] if tier == 'a' else Image.open(out / f'cage_{tier}_{part}.png')
        im = im.convert('RGBA').resize((im.width * 256 // im.height, 256), Image.LANCZOS)
        bg = Image.new('RGBA', im.size, (40, 40, 46, 255)); bg.alpha_composite(im); row.append(bg)
    rows.append(row)
W = sum(t.width for t in rows[0]) + 8 * 3
sheet = Image.new('RGB', (W, 3 * 264), (20, 20, 20))
for r, row in enumerate(rows):
    x = 0
    for t in row:
        sheet.paste(t.convert('RGB'), (x, r * 264)); x += t.width + 8
sheet.save(sys.argv[3]); print('PREVIEW', sys.argv[3])
