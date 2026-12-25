"""Standing sprite (front, side, back) and model at the same scale: cmp.py <out.png> [low|high]; one native pixel is 0.0101 m."""
import sys, subprocess; from pathlib import Path; from PIL import Image; import numpy as np
P = Path(__file__).resolve().parents[1]; k = sys.argv[2] if len(sys.argv) > 2 else 'low'; H = 2.2; R = 1100; t = P / 'work/tmp/cmp_m.png'
subprocess.run([sys.executable, str(P / 'scripts/pic.py'), str(t), ','.join(f'{k}_{x}.npz' for x in ('mantle', 'garments', 'headgear', 'arms')), f'front:{H}:0,0,1.05', f'right:{H}:0,0,1.05', f'back:{H}:0,0,1.05', f'res={R}'], check=True); M = Image.open(t).convert('RGB'); W = Image.new('RGB', (6 * 800, R), (110, 110, 120)); s = R / H * .0101
for i, n in enumerate(('sa0', 'sa2', 'sa4')):
    a = Image.open(P.parent / f'mm7_m174/native/m174{n}.png').convert('RGBA'); a = a.crop(a.getbbox()); q = np.asarray(a).astype(float); q[..., :3] = 255 * (q[..., :3] / 255) ** .74; a = Image.fromarray(q.astype('uint8')).resize((round(a.width * s), round(a.height * s)), 0); W.paste(a, (i * 1600 + 400 - a.width // 2, round(R / 2 + 1.05 * R / H) - a.height), a); W.paste(M.crop((i * R + (R - 800) // 2, 0, i * R + (R + 800) // 2, R)), (i * 1600 + 800, 0))
W.resize((2400, R // 2), Image.LANCZOS).save(sys.argv[1])
