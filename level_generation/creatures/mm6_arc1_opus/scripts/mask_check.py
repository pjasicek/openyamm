"""Coverage of the dye mask per channel and per part (Astra tip 15): mask_check.py"""
import numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; PT = [str(x) for x in np.load(P / 'work/rig_split.npz')['parts']]
for f, z in (('arc1', 'arc1_part'), ('arc1_head', 'arc1_head_part')):
    im = Image.open(P / f'work/maps/{f}_region_mask.png'); a = np.asarray(im); print(f, im.mode, im.size, 'share over half per channel', [round(float((a[..., i] > 127).mean()), 4) for i in range(a.shape[-1])]); q = np.load(P / f'work/maps/{z}.npz'); s = 2048 // len(a); p, c = q['part'][::s, ::s], q['cov'][::s, ::s]; print('  red by part', {PT[k]: round(float((a[..., 0][(p == k) & c] > 127).mean()), 3) for k in np.unique(p[c]) if k >= 0})
