"""sheet.py <run> <out folder>: one sheet each of the fight, the fall, the far levels and the look from the game shots of a run."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; r, o = sys.argv[1], Path(sys.argv[2]); I = P / 'review/ingame'; o.mkdir(exist_ok=True, parents=True)
def grid(fs, box, w, cols, name):
    a = [Image.open(f).convert('RGB').crop(box) for f in fs if f.exists()]
    if not a: print('no pictures for', name); return
    h = round(w * a[0].height / a[0].width); s = Image.new('RGB', (cols * w, h * ((len(a) + cols - 1) // cols)))
    for i, x in enumerate(a): s.paste(x.resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
    s.save(o / f'{r}_{name}.png'); print(o / f'{r}_{name}.png', s.size)
grid(sorted((I / f'{r}_fight').glob('fight_*.png'))[::2], (200, 100, 1400, 900), 640, 4, 'fight'); grid(sorted((I / f'{r}_fight').glob('death_*.png'))[:12], (400, 200, 1200, 900), 480, 4, 'death'); grid(sorted((I / f'{r}_fight').glob('approach_*.png')), (200, 200, 1400, 900), 640, 4, 'approach')
grid([I / f'{r}_look' / f'look_{k:02d}.png' for k in (1, 3)] + [I / f'{r}_back/01-close.png'], (0, 100, 1600, 900), 1200, 2, 'look')
grid([I / f'{r}_lod{l}/01-close.png' for l in range(4)], (150, 420, 1400, 900), 1250, 2, 'lods')
# heads and chests twice enlarged, tiers C and A
a = [Image.open(I / f'{r}_lod{l}/01-close.png').convert('RGB') for l in range(4) if (I / f'{r}_lod{l}/01-close.png').exists()]; s = Image.new('RGB', (4 * 480, 2 * 440))
for i, x in enumerate(a): s.paste(x.crop((220, 450, 460, 670)).resize((480, 440), 0), (i * 480, 0)); s.paste(x.crop((1170, 450, 1410, 670)).resize((480, 440), 0), (i * 480, 440))
s.save(o / f'{r}_lod_faces.png'); print(o / f'{r}_lod_faces.png')
