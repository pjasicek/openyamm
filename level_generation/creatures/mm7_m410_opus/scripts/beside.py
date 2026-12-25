"""The game mesh beside the HD masters and the lead's sheet of the original bitmaps: review/stopa/18_beside_master.png"""
from pathlib import Path
from PIL import Image
C = Path(__file__).resolve().parents[1]; M = C.parent / 'mm7_m410_claude/references_hd'; H = 900
def pick(k): return next((p for p in sorted(M.glob('*.png')) if k in p.stem.lower()), None)
def fit(im):
    im = im.convert('RGB'); return im.resize((round(im.width * H / im.height), H))
top = [fit(Image.open(p)) for p in (pick('front'), pick('three') or pick('34') or pick('3q'), pick('left'), pick('back')) if p]
low = Image.open(C / 'review/stopa2/04_detailed.png').convert('RGB'); n = low.width // 4; low = [low.crop((i * n, 0, (i + 1) * n, low.height)) for i in range(4)]
low = [fit(x) for x in low]; w = max(sum(x.width for x in top), sum(x.width for x in low)); out = Image.new('RGB', (w, 2 * H), (60, 60, 60))
for r, L in enumerate((top, low)):
    s = w // len(L)
    for i, x in enumerate(L): out.paste(x, (i * s + (s - x.width) // 2, r * H))
out.save(C / 'review/stopa2/18_beside_master.png'); print(out.size)
