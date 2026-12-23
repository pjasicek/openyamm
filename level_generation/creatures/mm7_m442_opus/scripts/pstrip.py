"""Painted clip strip outside the game: pstrip.py <out.png> <look> <lod> <clip> f0,f1,... az[,az] [height size res]. One row per side; runs view.py once per frame and joins the pictures."""
import subprocess, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; out, look, lod, clip, fr, az = a[:6]; h, size, res = (a[6:9] + ['.85', '1.9', '420'][len(a) - 6:]) if len(a) > 6 else ('.85', '2.0', '420'); T = P / 'work/tmp'; F = fr.split(','); A = az.split(','); n = int(res); jobs = [f'view.py {T}/ps_{Path(out).stem}_{f}.png {clip}:{f} {look} {lod} ' + ';'.join(f'{z}/4/{h}/{size}' for z in A) + f' {res}' for f in F]
for k in range(0, len(jobs), 3): subprocess.run([str(P / 'scripts/b.sh'), *jobs[k:k + 3]], check=True, stdout=subprocess.DEVNULL)
o = Image.new('RGB', (n * len(F), n * len(A)))
for i, f in enumerate(F):
    q = Image.open(T / f'ps_{Path(out).stem}_{f}.png').convert('RGB'); [o.paste(q.crop((j * n, 0, (j + 1) * n, n)), (i * n, j * n)) for j in range(len(A))]
o.save(out); print('STRIP', out, o.size)
