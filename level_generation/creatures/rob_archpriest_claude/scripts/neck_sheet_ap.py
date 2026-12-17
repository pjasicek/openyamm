"""Before/after neck sheet (2026-12-12): rows = poses, columns = view x (before, after), and a last row of the masters
at the same framing (neck_master_frames.py). Args: <review/neck dir> <prefix bust|close> <out png> <tile px> <pose>..."""
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(sys.argv[1]); pre = sys.argv[2]; out = sys.argv[3]; tw = int(sys.argv[4]); poses = sys.argv[5:]
views = ['front', 'quarter', 'profile']
rows = poses + (['masters'] if (D / 'masters' / f'{pre}_front.png').exists() else [])
lab_h = 18; head_h = 22
cols = len(views) * 2
S = Image.new('RGB', (cols * tw, head_h + len(rows) * (tw + lab_h)), (24, 24, 24))
d = ImageDraw.Draw(S)
for i, v in enumerate(views):
    d.text((i * 2 * tw + 6, 4), f'{v}: before (v12, installed) | after ({os.environ.get("NECK_AFTER", "new")})', fill=(240, 240, 240))
for r, pose in enumerate(rows):
    y = head_h + r * (tw + lab_h)
    for i, v in enumerate(views):
        for k, side in enumerate(('before', 'after')):
            x = (i * 2 + k) * tw
            if pose == 'masters':
                if k == 1: continue
                f = D / 'masters' / f'{pre}_{v}.png'; lab = f'master {v} (same framing; crown and floor matched to the new model)'
            else:
                f = D / side / f'{pre}_{pose}_{v}.png'; lab = f'{side} {pose} {v}'
            if not f.exists(): continue
            S.paste(Image.open(f).convert('RGB').resize((tw, tw), Image.LANCZOS), (x, y + lab_h))
            d.text((x + 4, y + 3), lab, fill=(230, 230, 120) if side == 'after' and pose != 'masters' else (230, 230, 230))
S.save(out)
print('NECKSHEET', out, S.size)
