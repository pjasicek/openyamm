"""close.py <glb> <what> <out.jpg> [clip=Standing] [s=0] [h=480]: head (five sides, from above and below), hands (four sides each, with and without club), body (five sides)."""
from ren import *
a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=') for x in sys.argv[1:] if '=' in x); fig = Fig(a[0]); clip, sec, h = o.get('clip', 'Standing'), float(o.get('s', 0)), int(o.get('h', 480)); M = fig.at(clip, sec); X, N = fig.pose(M); parts = np.array([str(t) for t in fig.parts]); rows = []; ok = lambda s: np.isin(parts, s)
def view(az, el, tgt, H, dist, w, only=None, t=''):
    return label(shot(X, N, fig.F, fig.col, cam(az, el, tgt, H, dist, ), (w, h), only=only), t or f'{az} / {el}')
if a[1] == 'head':
    q = M['B_Head'][:3, 3] + M['B_Head'][:3, :3] @ [0, -.02, .02]; rows = [[view(z, e, q, .62, 1., int(h * .8)) for z, e in r] for r in (((0, 0), (-45, 0), (-90, 0), (45, 0), (180, 0)), ((0, -30), (0, 35), (-60, -25), (-150, 10), (90, 0)))]
if a[1] == 'body': rows = [[view(z, 3, (0, .66, 0), 1.4, 5., int(h * .72)) for z in (0, -45, -90, -135, 180)]]
if a[1] == 'hands':
    for S in 'RL':
        Q = M[f'B_{S}_Hand']; p = Q[:3, 3] + Q[:3, :3] @ [0, -.06, .01]; hand = ok([f'{S}palm', f'{S}brace', f'{S}rivets', f'{S}nail'] + [f'{S}digit{i}' for i in range(5)]); R0 = Q[:3, :3]
        def lv(az, el, club): c = cam(az, el, (0, 0, 0), .26, 1.); c['eye'] = p + R0 @ c['eye']; c['R'] = R0 @ c['R']; m = hand | (ok(['club']) if club else False); return label(shot(X, N, fig.F, fig.col, c, (int(h * .95), h), only=np.flatnonzero(m[fig.F].all(1))), f'{S} {az} / {el}')
        z = 1 if S == 'L' else -1; rows.append([lv(90 * z, 5, False), lv(35 * z, 5, False), lv(-35 * z, 5, False), lv(-90 * z, 5, False), lv(180, 5, False)]); 
        if S == 'R': rows.append([lv(90 * z, 5, True), lv(35 * z, 5, True), lv(0, 5, True), lv(-90 * z, 5, True), lv(180, 5, True)])
sheet(rows, a[2])
