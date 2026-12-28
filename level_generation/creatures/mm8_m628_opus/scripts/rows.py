"""Splits a one-row sheet of film.py (one key, any views) into rows of n frames: rows.py <in.png> <cells per row> <cell WxH> <views> <first frame> <out.png>"""
import sys
from PIL import Image, ImageDraw
i, n, c, vw, f0, o = sys.argv[1:7]; n, f0, vw = int(n), int(f0), int(vw); w, h = map(int, c.split('x')); G = Image.open(i).convert('RGB'); N = (G.width - 6) // w; r = -(-N // n); S = Image.new('RGB', (n * w, r * (h * vw + 6)), (255, 255, 255)); d = ImageDraw.Draw(S)
for k in range(N): x, y = k % n * w, k // n * (h * vw + 6); S.paste(G.crop((k * w, 0, (k + 1) * w, h * vw)), (x, y)); d.text((x + 6, y + 4), str(f0 + k), (255, 255, 0))
S.save(o); print(S.size)
