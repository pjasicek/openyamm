"""look.py <out dir> [clip frame]: the detailed mesh (four views, head, hand, shin, stump, flank, trousers) and the game mesh in grey, both in the same pose; weights of the detailed mesh come from the nearest point of the game mesh."""
from strip import *
from bvh import Tree
def detailed():
    h = np.load(N / 'hi.npz'); ks = sorted({k.split('|')[0] for k in h.files}); low = Tree(BV, B['f'].astype(int)); out = {}; pn = B['part']
    grp = {'Trousers': ['Seat', 'L trouser', 'R trouser'], 'ShinFlesh': ['Knee', 'Shreds', 'Ankle'], 'Splinters': ['Stump splinters']}
    s = np.load(N / 'skin_hi.npz'); items = {k: (h[k + '|v'] * 1000, h[k + '|f'], h[k + '|m']) for k in ks}; items['Skin'] = (s['v'], s['f'], s['mat'])
    return items
KC = np.array([[.34, .10, .08], [.62, .55, .40], [.20, .05, .05], [.42, .42, .36], [.55, .48, .33], [.27, .235, .15], [.5, .47, .38], [.08, .03, .03]])
def hipose(items, M, Sw, grey):
    F = B['f'].astype(int); fp = B['part'][F[:, 0]]; res = []
    alias = {'Trousers': ['Seat', 'L trouser', 'R trouser'], 'Threads': ['Seat', 'L trouser', 'R trouser'], 'ShinFlesh': ['Knee', 'Shreds', 'Ankle'], 'Skin': ['Skull', 'Torso', 'L arm', 'R arm', 'L foot', 'R foot', 'L heel', 'R heel', 'L toes', 'R toes', 'Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4']}
    for k, (v, f, m) in items.items():
        col = np.full((len(v), 3), .40) if grey else KC[m]
        if k.startswith('Elbow') or k == 'LooseHand': res.append((v @ Sw[:3, :3].T + Sw[:3, 3], f, col)); continue
        if k == 'Trousers': A = np.einsum('ij,jkl->ikl', leg_weights(np.load(N / 'pants_flat.npz')['hi']), M); res.append((np.einsum('ikl,il->ik', A[:, :3, :3], v) + A[:, :3, 3], f, col)); continue
        g = F[np.isin(fp, alias.get(k, [k] if k in fp else ['Stump splinters']))]; t = Tree(BV, g); _, i, _, w, _ = t.near(v, 999); Wt = sum(WD2[g[i, a]] * w[:, a:a + 1] for a in range(3)); A = np.einsum('ij,jkl->ikl', Wt, M); res.append((np.einsum('ikl,il->ik', A[:, :3, :3], v) + A[:, :3, 3], f, col))
    # parts without a detailed version of their own
    k = np.isin(fp, ['Teeth', 'Eye']); p = posed(M, Sw); res.append((p[0][0], F[k], np.where(grey, .40, 1) * np.ones((len(BV), 3)) * (1 if grey else B['c']), p[0][3])); return res
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); clip, fr = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else ('Standing', 0); t, M, Sw = mats(G('', P / 'export/mm7_m438.glb'), clip); M, Sw = M[fr], Sw[fr]; it = detailed()
    J = lambda n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]; head = J('Head') + [0, -20, 80]; hand = J('L_Hand') + [0, -40, -40]; sh = (J('R_Calf') + J('R_Foot')) / 2; st = J('R_Forearm') + [0, -10, -60]; fl = (J('Spine1') + J('Spine2')) / 2 + [-60, 0, -20]; hip = J('Pelvis') + [0, 0, -60]; kn = J('L_Calf')
    hd2 = J('Sword') + [0, 0, 0]; views = [(0, 0, (0, 0, 880), 1860), (-90, 0, (0, 0, 880), 1860), (180, 0, (0, 0, 880), 1860), (-45, 0, (0, 0, 880), 1860)]; close = [(-15, 5, head, 330), (150, 0, head, 330), (0, 0, fl + [60, 0, 60], 520), (-75, 0, fl, 330), (0, 0, hip, 520), (0, 0, kn, 480), (180, 0, hip, 560), (0, 0, sh, 600), (-90, 0, sh, 600), (150, 0, sh, 600), (-35, 10, st, 280), (40, 15, hand, 520), (-60, 10, head, 300), (20, 5, head + [0, 0, -10], 240), (100, 10, hd2, 260), (-100, 10, hd2, 260)]
    for tag, ms in (('detailed_grey', hipose(it, M, Sw, True)), ('detailed_colour', hipose(it, M, Sw, False)), ('game_grey', [(a[0], a[1], np.full((len(a[0]), 3), .40), a[3]) for a in posed(M, Sw)]), ('game_colour', posed(M, Sw))):
        show(ms, views, out / f'{tag}.jpg', size=1000, w=520); show(ms, close, out / f'{tag}_close.jpg', size=600, w=600, cols=4)
