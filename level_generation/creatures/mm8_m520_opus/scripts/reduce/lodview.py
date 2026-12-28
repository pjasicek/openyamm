"""lodview.py <glb> <out.png> <level> [k]: a far level (right) beside LOD0 (left) at the largest size the game shows it, enlarged k times, without the game: standing front, side, back, attack, death; the three tiers"""
import sys, json, struct; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glbfilm import *
src, out, lv = sys.argv[1], sys.argv[2], int(sys.argv[3]); px = {1: 550, 2: 220, 3: 88}[lv]; k = int(sys.argv[4]) if len(sys.argv) > 4 else {1: 1, 2: 2, 3: 4}[lv]
def level(p, n):
    b = Path(p).read_bytes(); m = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + m]); i = next(i for i, x in enumerate(d['meshes']) if x['name'] == ('Cyclops' if n == 0 else f'Cyclops_LOD{n}')); d['meshes'][0], d['meshes'][i] = d['meshes'][i], d['meshes'][0]; j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); t = P / f'work/reduce/tmp/_l{n}_{Path(out).stem}.glb'; r = b[20 + m:]; t.write_bytes(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(r)) + struct.pack('<II', len(j), 0x4E4F534A) + j + r); return t
S = [('Standing', 20, 0, 5), ('Standing', 20, 90, 5), ('Standing', 20, 180, 5), ('Walking', 10, 30, 5), ('Attack', 8, 40, 5), ('Attack', 19, 0, 5), ('Attack', 30, 200, 5), ('Death', 20, 60, 10), ('Dead', 0, 40, 25)]; f = [level(src, 0), level(src, lv)]; rows = []; T = (0, 1, 2)
for t in T:
    g = [G(x, None, t) for x in f]; sh = S if t == 0 else S[:3:2] + S[3:4]; r = []
    for c, fr, az, el in sh:
        for x in g:
            size = 3.0; n = round(px * size / 2.55); i = np.asarray(x.shot(c, fr, az, el, (0, 0, 1.1 if c != 'Dead' else .4), size, n))[..., :3]; i = i / 255 if i.max() > 2 else i; m = int(n * .16); i = i[:, m:n - m]; r.append(np.repeat(np.repeat(i, k, 0), k, 1))
    rows += [np.concatenate(r[a:a + 6], 1) for a in range(0, len(r), 6)]
Image.fromarray((np.concatenate(rows, 0).clip(0, 1) * 255).astype('u1')).save(out)
