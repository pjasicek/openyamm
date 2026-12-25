"""gsheet.py <out under review/> <cols> <w> <h> <crop x0,y0,x1,y1 or -> <pictures under review/ingame ...>"""
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1] / 'review'; out, cols, w, h, crop, *fs = sys.argv[1:]; cols, w, h = int(cols), int(w), int(h); im = []
for f in fs:
    x = Image.open(R / 'ingame' / f).convert('RGB'); x = x if crop == '-' else x.crop(tuple(int(q) for q in crop.split(','))); im.append(x.resize((w, h), 3))
s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; (R / out).parent.mkdir(parents=True, exist_ok=True); s.save(R / out); print(R / out, s.size)
