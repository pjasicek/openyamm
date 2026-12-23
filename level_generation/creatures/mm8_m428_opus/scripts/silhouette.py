"""Sheet for silhouette.sh."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; rows = []
for c, z in ((114, 2), (238, 1)):
    ims = [Image.open(P / f'work/tmp/sil_{k}_{c}.png').convert('RGB') for k in ('Standing', 'Walk2', 'Attack')]; r = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: r.paste(i, (x, 0)); x += i.width
    rows.append(r.resize((r.width * z, r.height * z), Image.NEAREST))
s = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows))); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height
s.save(P / 'review/silhouette.png'); print(s.size)
