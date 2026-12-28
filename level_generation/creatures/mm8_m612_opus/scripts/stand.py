"""Standing: the stance of the native bitmap, slow breath, weight from foot to foot, fingers and tail alive"""
from kit import *
ST = json.loads((P / 'scripts/stand.json').read_text())
def pose(t, per=None, k=1.):
    """the stance at the phase of the breathing; k scales the life in it"""
    w = lambda amp, ph=0., n=1: wave(t, per, amp * k, ph, n) if per else 0 * t; S = ST; n = len(t); one = np.ones(n)
    pel = [S['pelvis'][0] + w(.6, .1), S['pelvis'][1] + w(1.0, .35), S['pelvis'][2] + w(.8, .3)]; ch = [S['chest'][0] + w(-1.5, .05), S['chest'][1] + w(1.4, .45), S['chest'][2] + w(-.7, .3)]; nk = [S['neck'][0] + w(-1.0, .12), S['neck'][1] + w(1.6, .55), S['neck'][2] + 0 * t]; hd = [S['head'][0] + w(1.0, .20), S['head'][1] + w(2.4, .60), S['head'][2] + w(.8, .7)]; R = spread_trunk(t, pel, ch, nk, hd); root = np.tile(A(*S['root']), (n, 1)) + np.stack([w(.008, .3), w(.004, .1), w(.0055, .02)], 1)
    for q, s in SIDE: R = clav(R, q, S['clav'][q][0] + w(1.6, .05), S['clav'][q][1] + w(1.0, .15)); f = S['foot'][q]; R = foot(R, root, q, f['ball'], f['yaw'], f['pitch'] + (w(1.2, .3) if q == 'R' else 0), None, f['knee'])
    base = A(*S['root'])
    for q, s in SIDE: h = S['hand'][q]; T = base + A(*h['at']) + np.stack([w(.006 * s, .2), w(.010, .12 if q == 'L' else .42), w(.013, .08 if q == 'L' else .22)], 1); R = arm(R, root, q, T, h['pole']); R = r.hand(R, q, cone(R, q, unit(A(*h['fingers']) + np.stack([w(.03, .3), 0 * t, w(.07, .25 if q == 'L' else .5)], 1)), 42), h['palm']); C = CLAW[None] * h['curl'] + np.stack([np.stack([w(5., .1 * f + (.0 if q == 'L' else .4))] * 3, 1) for f in range(5)], 1); R = r.curl(R, q, C, h['spread'] + w(1.5, .2))
    R = r.twists(R); R = jaw(R, S['jaw'] + w(1.2, .1)); return R, root
def standing(per=2.0):
    t = np.linspace(0, per, round(per * 30) + 1); R, root = pose(t, per); D = np.repeat(SD[None], len(t), 0).copy(); s = np.linspace(0, 1, 10)
    for i in range(10): D[:, i] += np.stack([wave(t, per, .05 + .20 * s[i] ** 1.3, .10 * i), 0 * t, wave(t, per, .10 * s[i], .10 * i + .3)], 1)
    R, d = tail(R, root, True, unit(D)); R, g = goatee(R, root, True); return R, root, t, d, g
if __name__ == '__main__':
    from strip import *
    R, root, t, d, g = standing(); p = r.fk(R, root); X_ = r.skin(R[:1], p[:1])[0]; print('top', X_[:, 2].max().round(4), 'lowest skin', X_[:, 2].min().round(4), 'hands', p[0, ix['B_L_Hand']].round(3), p[0, ix['B_R_Hand']].round(3)); at = (0, 0, .85); c = [q for az, el in ((0, 0), (45, 0), (90, 0), (135, 0), (180, 0)) for q in cells(r, R, root, [0], az, el, at=at, size=256 * .007746, res=512, wh=.95)]
    N = []
    for v in range(5): im = Image.open(P / f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (45, 48, 54, 255)); bg.alpha_composite(im); w = int(256 * .95); N.append(np.asarray(bg.convert('RGB').crop((128 - w // 2, 0, 128 - w // 2 + w, 256)).resize((c[0].shape[1], 512), 0)) / 255.)
    at_ = 0; rast.sheet(c + N, 5, P / 'work/tmp/stand.png'); strip(r, R, root, range(0, 60, 6), P / 'work/tmp/stand_loop.png', ((0, 0), (90, 0)), 10, res=300)
