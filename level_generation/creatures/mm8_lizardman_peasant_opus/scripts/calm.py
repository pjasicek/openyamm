"""calm.py, exec'd by clips.py: quiet pelvis, trunk and head for the gaits (user, 2026-12-23: his head bobs too much). Works on the loop without its doubled last frame.
Pelvis: the first harmonics of its own travel, scaled. Trunk, neck, head: turned about their mean pose with a gain for nod, side lean and turn. Arms keep their directions in the world.
Feet: same track over the ground; each sole follows one smooth height curve, on the floor while it carries him; the legs are solved again to the new hips."""
CALM = dict(Walk=dict(up=(.0, 1., .25), upp=.041, side=.40, lean=(.65, .30, .1, .05, .4), nod=.6, turn=(1, .9, .65, .2, .5), keep=5, on=dict(L=(9, 24), R=(24, 40)), low=9., drop=.015, reach=-.275),
            Run=dict(up=(.0, 1., .2), upp=.045, side=1., lean=(1, .8, .7, .5, .5), nod=.8, turn=(1, 1, 1, 1, 1), keep=5, follow=.07, bow=.8, land=dict(L=(6, 9), R=(16, 20))),
            Sprint=dict(up=(.0, 1., .2), upp=.052, side=1., lean=(.6, .4, .28, .3, .6), nod=.8, turn=(1, 1, 1, 1, 1), keep=5, follow=.10, bow=.5, land=dict(L=(4, 7), R=(13, 16)), down=(.026, .032, .030), cap=dict(L={1: .030, 2: .032}, R={})))
def lowp(x, h, g=None):
    """Mean and the first h harmonics of a loop, each with its gain."""
    f = np.fft.rfft(x, axis=0); k = np.ones(len(f)); k[h + 1:] = 0
    if g is not None: k[1:len(g) + 1] = g; k[len(g) + 1:] = 0
    return np.fft.irfft(f * k.reshape(-1, *[1] * (x.ndim - 1)), len(x), axis=0)
def wrapg(x, s): return gaussian_filter1d(x, s, axis=0, mode='wrap')
def orth(M): u, _, w = np.linalg.svd(M); return u @ w
def soles(R, p):
    """Lowest point of each foot as finish() will bend it (toes flat while the heel lifts)."""
    r, q = R.copy(), p.copy(); over = {}; n = len(R)
    for s in 'LR':
        a_, b_ = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; d = unit((pos[b_] - pos[a_]) * [1, 1, 0]); fw = np.einsum('nij,j->ni', r[:, a_], d); pit = np.degrees(np.arcsin(np.clip(-fw[:, 2], -1, 1))); tz = q[:, a_, 2] + np.einsum('nij,j->ni', r[:, a_], pos[b_] - pos[a_])[:, 2]; k = ss(.13, .05, tz) * (r[:, ix['B_Pelvis']][:, 2, 2] > .6); over[f'B_{s}_Toe0'] = rx(np.cross(d, Z), wrapg(np.clip(pit, 0, 50) * k, 1.5))
    local(r, q, over); return {s: mesh(r, q, FOOT & (W[:, [ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']]].sum(1) > .6))[..., 2].min(1) for s in 'LR'}
def chain(R, p):
    for i in T0.order:
        if par[i] > 0: p[:, i] = p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], pos[i] - pos[par[i]])
def legs(R, p, an, pole):
    """Two bones from the hip to the ankle an[s], knee towards pole[s]; returns what the leg is too short."""
    short = {}
    for s in 'LR':
        th, ca, fo = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); a, b = np.linalg.norm(pos[ca] - pos[th]), np.linalg.norm(pos[fo] - pos[ca]); hp = p[:, th]; v = an[s] - hp; l = np.linalg.norm(v, axis=1); lm = np.minimum(l, (a + b) * .998); short[s] = l - lm; v = v / l[:, None]; po = unit(pole[s] - v * (pole[s] * v).sum(1)[:, None]); x = (a * a - b * b + lm * lm) / (2 * lm); kn = hp + v * x[:, None] + po * np.sqrt(np.maximum(a * a - x * x, 0))[:, None]; en = hp + v * lm[:, None]
        for i, d0, d1 in ((th, pos[ca] - pos[th], kn - hp), (ca, pos[fo] - pos[ca], en - kn)):
            n0 = unit(np.cross(pos[ca] - pos[th], pos[fo] - pos[ca])); z1 = unit(np.cross(kn - hp, en - kn)); A = np.stack([unit(d0), n0, np.cross(unit(d0), n0)], -1); y = unit(d1); z1 = unit(z1 - y * (z1 * y).sum(1)[:, None]); B = np.stack([y, z1, np.cross(y, z1)], -1); R[:, i] = B @ A.T
        p[:, ca], p[:, fo] = kn, en
    return short
def calm(R, p, c):
    k = CALM[c]; n = len(R) - 1; R, p = R[:n].copy(), p[:n].copy(); R0 = R.copy(); S0 = soles(R, p); an = {}; pole = {}
    for s in 'LR':
        th, ca, fo = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); an[s] = p[:, fo].copy(); v = unit(p[:, fo] - p[:, th]); q = p[:, ca] - p[:, th]; pole[s] = unit(wrapg(unit(q - v * (q * v).sum(1)[:, None]), 1.0))
    z = p[:, 1, 2]; w = lowp(z, 3, k['up']); amp = np.ptp(w); w = w.mean() + (w - w.mean()) * k['upp'] / amp; p[:, 1, 2] = w if 'low' not in k else w.mean() - k['drop'] - k['upp'] / 2 * np.cos(4 * np.pi * (np.arange(n) - k['low']) / n); x = p[:, 1, 0]; p[:, 1, 0] = x.mean() + (lowp(x, 3) - x.mean()) * k['side']; p[:, 1, 1] = lowp(p[:, 1, 1], 3)
    for j, b in enumerate(('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Neck', 'B_Head')):
        i = ix[b]; m = orth(R[:, i].mean(0)); e = lowp(Ro.from_matrix(R[:, i] @ m.T).as_rotvec(), k['keep']) * [k['nod'], k['lean'][j], k['turn'][j]]
        if b == 'B_Spine1': chest = e
        if b == 'B_Head' and 'follow' in k: e = e + chest * [0, k['follow'], k['follow']] - X * np.radians(k['bow']) * ((w - w.mean()) / np.ptp(w) * 2)[:, None]      # not on rails: a little of the chest's turn and lean, a slight nod with the step
        R[:, i] = Ro.from_rotvec(e).as_matrix() @ m
    D = R[:, ix['B_Spine1']] @ T3(R0[:, ix['B_Spine1']])
    for s in 'LR': i = ix[f'B_{s}_Clavicle']; R[:, i] = D @ R[:, i]
    for s in 'LR': i = ix[f'B_{s}_Foot']; R[:, i] = orth(wrapg(R[:, i], .8))
    if 'on' in k:                                          # the walking foot carried him on the heel, toes 11 degrees up: it rolls down flat after the landing
        for s in 'LR':
            i, to = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; d = unit((pos[to] - pos[i]) * [1, 1, 0]); a0, a1 = k['on'][s]; fw = np.einsum('nij,j->ni', R[:, i], d); pit = np.degrees(np.arcsin(-fw[:, 2])); u = (np.arange(n) - a0) % n; w_ = ss(0, 3, u) * (u <= a1 - a0 + 2); a = wrapg(np.where(pit < 0, -pit * w_, 0), .6); ax = unit(np.cross(fw, Z)); R[:, i] = Ro.from_rotvec(-ax * np.radians(a)[:, None]).as_matrix() @ R[:, i]
    if 'reach' in k:                                       # the swinging foot does not reach further than it can land
        for s in 'LR': y = an[s][:, 1]; an[s][:, 1] = np.where(y < k['reach'], k['reach'] + .25 * (y - k['reach']), y)
    H, more, RF = {}, {s: np.zeros(n) for s in 'LR'}, R.copy()
    for s in 'LR':                                         # height of the sole: nought while it carries, one smooth arch between
        h = np.maximum(S0[s], 0); on = minimum_filter1d(maximum_filter1d((S0[s] < .010).astype(int), 3, mode='wrap'), 3, mode='wrap') > 0 if 'on' not in k and 'land' not in k else (np.arange(n) - (k.get('on') or k['land'])[s][0]) % n <= (k.get('on') or k['land'])[s][1] - (k.get('on') or k['land'])[s][0]; a = wrapg(h, 1.2); a[on] = 0; f = np.minimum(1, np.array([min(min(abs(j - i), n - abs(j - i)) for j in np.flatnonzero(on)) for i in range(n)]) / 3); H[s] = a * f * f * (3 - 2 * f)
        if 'land' in k:                                    # frames in which the foot runs back with the ground; before and after them it is clearly off the floor (the old sprint brushed it two frames early)
            q0, q1 = k['land'][s]
            for d_, z_ in enumerate(k.get('down', (.03, .075, .13)), 1): i = (q0 - d_) % n; H[s][i] = max(H[s][i], z_)
            for d_, z_ in enumerate((.012, .035, .08), 1): i = (q1 + d_) % n; H[s][i] = max(H[s][i], z_)
            for i, z_ in k.get('cap', {}).get(s, {}).items(): H[s][i] = min(H[s][i], z_)      # a higher foot there would push the knee through the skirt
        print('  ', c, s, 'carries in frames', np.flatnonzero(on).tolist(), 'lift cm', (H[s] * 100).round(1).tolist())
    for it in range(14):
        chain(R, p); lack = legs(R, p, an, pole); S = soles(R, p)
        for s in 'LR': an[s][:, 2] += H[s] - S[s]
        for s in 'LR' if 'on' in k else '':                # the rear heel lifts as early as the leg needs it
            i, to = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; d = unit((pos[to] - pos[i]) * [1, 1, 0]); more[s] = np.clip(more[s] + 350 * lack[s] * (an[s][:, 1] > .1), 0, 35); e = np.maximum(more[s], wrapg(more[s], 1.)); fw = np.einsum('nij,j->ni', RF[:, i], d); ax = unit(np.cross(fw, Z)); R[:, i] = Ro.from_rotvec(-ax * np.radians(e)[:, None]).as_matrix() @ RF[:, i]
    chain(R, p); lack = legs(R, p, an, pole); S = soles(R, p); chain(R, p); hd = p[:, ix['B_Head']]; hh = hd[:, 2].mean() / 100; print('  ', c, 'pelvis travel was', round(amp / hh, 1), 'head up %.1f side %.1f' % (np.ptp(hd[:, 2]) / hh, np.ptp(hd[:, 0]) / hh), 'leg too short mm', {s: (v.max() * 1000).round(1) for s, v in lack.items()}, 'at', {s: int(v.argmax()) for s, v in lack.items()}, 'sole error mm', {s: np.abs((H[s] - S[s]) * 1000).max().round(1) for s in 'LR'})
    if 'on' in k: [print('   ', s, 'short mm by frame', (lack[s] * 1000).round().astype(int).tolist(), 'ankle height cm', ((p[:, ix[f'B_{s}_Foot'], 2]) * 100).round(1).tolist()) for s in 'LR']
    return np.concatenate([R, R[:1]]), np.concatenate([p, p[:1]])
