"""shade.py <film folder> <out.png>: shadow test of a `ground` film. Rows: old, new, difference x 4; and the mean difference old/same and old/new (same = new colour levels with the old shadow shapes)."""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
F = Path(sys.argv[1]); B = json.loads((F / 'film.json').read_text()); L = ['old', 'same', 'new']; rows = []; p = lambda n: np.asarray(Image.open(F / (n + '.png')).convert('RGB')).astype(int)
for b in B:
    if b['label'] != 'old': continue
    k = b['shot'][3:]; I = {l: p(l + k) for l in L}; print(k, *[f'{a}/{c} {np.abs(I[a] - I[c])[300:, 250:1350].mean():.3f}' for a, c in (('old', 'same'), ('same', 'new'), ('old', 'new'))])
    if b['pose'] == 'stand': s = np.s_[250:900, 350:1250] if b['lod'] < 2 else np.s_[380:720, 500:1100]; q = [I['same'][s], I['new'][s], np.clip(np.abs(I['same'][s] - I['new'][s]) * 4, 0, 255)]; rows.append(np.concatenate([np.pad(x, ((0, 6), (0, 6), (0, 0))) for x in q], 1))
w = max(r.shape[1] for r in rows); Image.fromarray(np.concatenate([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]).astype(np.uint8)).save(sys.argv[2])
