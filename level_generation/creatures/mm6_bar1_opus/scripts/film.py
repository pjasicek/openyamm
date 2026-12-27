"""film.py: film strips and small animations (30 frames a second) of a clip before and after a change, dressed, from work/clips.npz and work/scripts_stopB/clips.npz: film.py <clip> <outdir>. Views: front, her left side, the victim's eye."""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; c, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); r = 230; T = P / 'work/tmp'; fr = {}
VW = (('front', ['views=front']), ('left', ['views=left']), ('victim', ['views=0:8', 'persp=2.7'])); job = []
for lab, z in (('before', 'scripts_stopB/clips'), ('after', 'clips')):
    n = len(np.load(P / f'work/{z}.npz')[c + '|R'])
    for v, a in VW: job.append((lab, v, n, subprocess.Popen([sys.executable, '-W', 'ignore', str(P / 'scripts/strip.py'), z, f'work/tmp/film_{c}_{lab}_{v}.png', c, f'n={n}', *a, f'res={r}', 'size=2.5', f'frames=0-{n - 1}'], stdout=subprocess.DEVNULL)))
for lab, v, n, q in job:
    assert q.wait() == 0; f = T / f'film_{c}_{lab}_{v}.png'; I = Image.open(f).convert('RGB'); w = I.width // n; fr[lab, v] = [I.crop((k * w, 0, (k + 1) * w, r)) for k in range(n)]; f.unlink()
for lab in ('before', 'after'):
    n = len(fr[lab, 'front']); w = fr[lab, 'front'][0].width; h = 13; m = -(-n // h); S = Image.new('RGB', (h * w, m * 3 * r + (m - 1) * 8), (90, 90, 90))
    for j, (v, _) in enumerate(VW):
        for k, im in enumerate(fr[lab, v]): S.paste(im, (k % h * w, k // h * (3 * r + 8) + j * r))
    S.save(out / f'{c.lower()}_{lab}.png'); print(out / f'{c.lower()}_{lab}.png', S.size)
n = max(len(fr['before', 'front']), len(fr['after', 'front'])) + 10; w = fr['after', 'front'][0].width; A = []
for k in range(n):
    S = Image.new('RGB', (3 * w, 2 * r))
    for i, lab in enumerate(('before', 'after')):
        for j, (v, _) in enumerate(VW): q = fr[lab, v]; S.paste(q[min(k, len(q) - 1)], (j * w, i * r))
        ImageDraw.Draw(S).text((4, i * r + r - 14), lab, fill=(255, 235, 150))
    A.append(S)
A[0].save(out / f'{c.lower()}_before_after.webp', save_all=True, append_images=A[1:], duration=33, loop=0, quality=70); print(out / f'{c.lower()}_before_after.webp', n, 'frames')
