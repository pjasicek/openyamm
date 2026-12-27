# hit and fidget, run from clips.py: donor's trunk and head, planted feet, the sword goes with the shoulder
def with_sword(name, R, root, t, a, b, dp=0., dz=0., k=.85, wide=8.):
    w = np.maximum(1 - ss(0, a, t), ss(t[-1] - b, t[-1] - .01, t)); kp, kz = beside(R, root, dp, dz, k); R = sword(R, root, kp, kz, KS['x'], 3., keep=w, wide=wide); w = np.maximum(1 - ss(0, .05, t), ss(t[-1] - .05, t[-1], t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    if name == 'Hit': R = plant(R, root)                       # the fast start: the feet stay on the floor while the rest leaves the stand
    report(name, R, root, t)
if not W_('Cast'): exec((P / 'scripts/clip_cast.py').read_text().split("if W_('Cast')")[0])
if W_('Hit'):                                                  # thrown back onto the right leg, the chest twisted by the blow, then caught
    R, root, t = oneshot('Hit', 'hit', [(0, 0), (.10, .20), (.1667, .30), (.5, .85)], .40, .45, .6, .04, .20, shift=.5, sm=.5, lean=[(0, 0), (.0667, -20), (.13, -29), (.20, -24), (.36, -4), (.5, 0)], turn=[(0, 0), (.0667, 36), (.13, 46), (.20, 40), (.38, 5), (.5, 0)], tilt=[(0, 0), (.0667, 10), (.13, 16), (.36, 2), (.5, 0)], step=[(0, [0, 0, 0]), (.0667, [.018, .060, -.022]), (.13, [.026, .100, -.052]), (.20, [.024, .092, -.056]), (.38, [.002, .012, -.008]), (.5, [0, 0, 0])], via={'L': [(0, LS - r0s, 1), (.0667, [.330, -.150, .160], 1), (.13, [.350, -.260, .250], 1), (.20, [.325, -.250, .260], 1), (.34, [.310, -.10, .10], 1), (.5, LS - r0s, 1)]}, dors={'L': [(0, DS['L'], 1), (.13, [.75, -.35, .55], 1), (.5, DS['L'], 1)]}, cur={'L': [(0, CU['L']), (.10, OPEN + 6), (.26, OPEN + 16), (.5, CU['L'])]})
    u = keys(t, [(0, 0), (.0667, .7), (.13, 1), (.20, .8), (.4, 0), (.5, 0)]); with_sword('Hit', R, root, t, .04, .16, np.outer(u, [-.07, .03, .05]), np.outer(u, [-.25, .15, .38])); trace('Hit', 'R', .0667)
if W_('Fidget'):
    TE = 2.8333; R, root, t = oneshot('Fidget', 'fidget', [(0, 0), (.9, .85), (1.9, 2.0), (TE, 2.95)], .55, .45, .5, .35, .45, shift=.4, sm=1.6, via={'L': [(0, LS - r0s, 1), (.8, LS - r0s + [.018, -.01, .012], 1), (1.8, LS - r0s + [.015, -.02, .008], 1), (TE, LS - r0s, 1)]}, dors={'L': [(0, DS['L'], 1), (TE, DS['L'], 1)]}, turn=[(0, 0), (.30, 0), (.85, 24), (1.25, 24), (1.75, -20), (2.10, -20), (2.55, 0), (TE, 0)])
    u = keys(t, [(0, 0), (.45, 0), (1.05, 1), (1.75, 1), (2.35, 0), (TE, 0)], 2.); with_sword('Fidget', R, root, t, .3, .4, np.outer(u, [.035, -.02, .005]), np.outer(u, [.05, -.02, -.13]), wide=30.)
