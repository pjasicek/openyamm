"""Same crop of sprite row and model row of 1a_body_game.png, enlarged: crops.py out.png view(0-4) x0 y0 x1 y1 (share of the panel)"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; im = Image.open(P / 'review/stopA/1a_body_game.png').convert('RGB'); W, H = im.width / 5, im.height / 2
v, a = int(sys.argv[2]), [float(x) for x in sys.argv[3:7]]; T = [im.crop((int(W * v + a[0] * W), int(H * r + a[1] * H), int(W * v + a[2] * W), int(H * r + a[3] * H))) for r in (0, 1)]
k = 900 / T[0].height; T = [t.resize((int(t.width * k), 900), 1) for t in T]; o = Image.new('RGB', (T[0].width * 2 + 10, 900)); o.paste(T[0], (0, 0)); o.paste(T[1], (T[0].width + 10, 0)); o.save(P / sys.argv[1])
