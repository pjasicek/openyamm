"""tx_sheet.py <out.jpg> <set...>: finished paintings beside their inputs (input above, painting below)."""
from tx_sets import *
import math
n = [(s, v) for s in sys.argv[2:] for v in SETS[s]['views'] if (RP / f'{s}_{v}.png').exists()]; z = 480; c = min(len(n), 5); r = math.ceil(len(n) / c); im = Image.new('RGB', (c * z, r * 2 * z)); d = ImageDraw.Draw(im)
for i, (s, v) in enumerate(n):
    for k, q in enumerate((PT, RP)): im.paste(Image.open(q / f'{s}_{v}.png').convert('RGB').resize((z, z), Image.LANCZOS), (i % c * z, (i // c * 2 + k) * z))
    d.text((i % c * z + 6, i // c * 2 * z + 6), f'{s}_{v}', fill=(255, 230, 120))
im.save(sys.argv[1], quality=90); print(len(n))
