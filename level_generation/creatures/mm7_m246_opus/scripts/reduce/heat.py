"""heat.py <film folder> <lod> <out.png> <zoom> <poses,...> <label>...: per view the level above (old^) and for each label its picture and its difference to old^ (signed grey: brighter / darker than old^)."""
import sys; from pathlib import Path; a = sys.argv; sys.argv = ['compare.py', a[1], 'old']; exec(open(Path(a[0]).resolve().parent / 'compare.py').read().split('\ntable()\n')[0]); lod, z, poses, L = int(a[2]), int(a[4]), a[5].split(','), a[6:]; rows = []
for po in poses:
    b0 = by[('old^', 0, lod, po)] if ('old^', 0, lod, po) in by else next(b for b in B if b['label'] == 'old^' and b['lod'] == lod and b['pose'] == po)
    for i, (x, y, X, Y) in enumerate(boxes(b0)):
        r = pic(b0)[y:Y, x:X]; m = mask(pic(b0), y, Y, x, X); ii, jj = np.nonzero(m); s = np.s_[max(0, ii.min() - 5):ii.max() + 6, max(0, jj.min() - 5):jj.max() + 6]; row = [r[s]]
        for l in L: c = pic(next(b for b in B if b['label'] == l and b['lod'] == lod and b['pose'] == po and b['tier'] == b0['tier']))[y:Y, x:X]; row += [c[s], np.repeat(np.clip(128 + (c[s] - r[s]).mean(-1, keepdims=True) * 1.5, 0, 255), 3, 2)]
        rows.append(np.concatenate([np.pad(q, ((0, 0), (0, 4), (0, 0))) for q in row], 1))
W = max(r.shape[1] for r in rows); im = Image.fromarray(np.concatenate([np.pad(r, ((0, 4), (0, W - r.shape[1]), (0, 0))) for r in rows]).astype(np.uint8)); im = im.resize((im.width * z, im.height * z), Image.NEAREST); im.save(a[3]); print(im.size)
