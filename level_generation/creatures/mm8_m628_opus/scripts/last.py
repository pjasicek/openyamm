"""Last layer of the paint, laid by the place on the body in the rest place (metres), after the materials' grade: steel and rust of the mail, sockets and teeth, worn holes and stains of the coat skirt. Settings: tune.json 'last'.
head(...) and skirt(...) change col, orm (and mask) in place."""
import numpy as np
from scipy import ndimage
L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(X, cell, seed):                                  # smooth noise in space, about -1..1, without seams between the pieces of the layout
    r = np.random.default_rng(seed).normal(size=(48, 48, 48)); return ndimage.map_coordinates(r, (np.asarray(X, float) / cell).T % 48, order=1, mode='grid-wrap') * 1.4
def head(T, col, orm, h, X, pn, mat, own, ao, MATS, nor, relief, rb_):
    t = T['mail']; m = (mat == MATS.index('mail')); x = X[m]; c = col[m]; l = c @ L; o = own[m]; p5, p50, p97 = np.percentile(l[o & (ao[m] > .5)], [6, 50, 97]); v = np.clip((l - p5) / (p97 - p5), 0, 1.15)
    f = np.full(len(x), -9.)
    for q, s, w in t['patches']: f = np.maximum(f, w * np.exp(-(((x - q) / s) ** 2).sum(1)))
    f = f + t['ragged'] * (.6 * noise(x, .021, 5) + .4 * noise(x, .008, 6)); cut = np.quantile(f[o], 1 - t['share']); r = ss(cut - .05, cut + .10, f); deep = ss(-.6, .9, noise(x, .013, 9))
    g = np.clip(v, 0, 1) ** t['gamma']; shade = 1 + .14 * noise(x, .030, 7) + .10 * noise(x, .006, 8); lo, hi = np.array(t['gap']) / 255, np.array(t['ring']) / 255; steel = lo + (hi - lo) * (g * shade)[:, None]
    warm = ss(.2, 1.1, noise(x, .017, 11)) * t['warm']; steel = steel * (1 + warm[:, None] * np.array([.10, -.02, -.16]))
    ra, rb = np.array(t['rust'][0]) / 255, np.array(t['rust'][1]) / 255; rc = (ra + (rb - ra) * deep[:, None]); rust = lo * [1.3, .9, .6] + rc * (.22 + .95 * g)[:, None]; sh = .35 + .65 * ao[m]
    new = (steel * (1 - r[:, None]) + rust * r[:, None]) * sh[:, None]; k = t['mean'] / np.mean((new @ L)[o]); col[m] = new * k; orm[m] = np.c_[(.42 * (1 - r) + .06 * r) * (.3 + .7 * g), np.clip(.50 + .40 * r - .10 * g * (1 - r), .3, 1), (.45 * (1 - r) + .05 * r) * g]
    a = (new * k)[o]; print('mail: luma before %.3f after %.3f, 5/50/95 %% %s, rust share %.2f' % (l[o].mean(), (a @ L).mean(), np.percentile(a @ L, [5, 50, 95]).round(3).tolist(), (r[o] > .5).mean()))
    t = T['skull']; bone = np.array(t['bone']) / 255; sk = np.char.startswith(pn, 'Skull'); x = X[sk]; ax = np.abs(x[:, 0]); e = np.hypot((ax - .032) / .021, (x[:, 2] - 1.752) / .022); inside = ss(1.12, .92, e) * (x[:, 1] < -.02) * (ao[sk] < .8)
    s = .60 * (ax - .032) / .018 - .80 * (x[:, 2] - 1.752) / .018; fill = inside * ss(t['cut'], t['cut'] + t['soft'], s); tone = t['shade'] * (.62 + .55 * ss(.4, 1.2, s)) * (1 + .10 * noise(x, .006, 12)); tone = tone * np.interp(x[:, 1], t['depth'][0], t['depth'][1]); new = bone * tone[:, None] * [1.0, .98, .93]
    c = col[sk]; w = fill * (new @ L > c @ L); col[sk] = c * (1 - w[:, None]) + new * w[:, None]; orm[sk] = orm[sk] * (1 - w[:, None]) + np.array([.08, .85, 0]) * w[:, None]
    # floor and walls of the sockets: dark brown, deeper where the baked shade is, no answer to light; the edge under the brow is a sharp cut
    dark = ss(t['edge'][0], t['edge'][1], e) * (x[:, 1] < t['front']) * (ao[sk] < .93) * (1 - ss(t['cut'], t['cut'] + t['soft'], s)); c = col[sk]; col[sk] = c * (1 - dark[:, None]) + bone / bone.max() * [1, .84, .72] * ((t['deep'][0] + (t['deep'][1] - t['deep'][0]) * ss(.05, .75, ao[sk])) / 255 * (1 + t['down'] * np.maximum(-nor[sk][:, 2], 0)) * dark)[:, None]; orm[sk] = orm[sk] * (1 - dark[:, None]) + np.array([0, 1., 0]) * dark[:, None]; h[sk] *= 1 - dark; print('sockets: %.3f of the skull nearly black' % (dark > .5).mean())
    old = np.char.startswith(pn, 'Teeth'); te = old & False; x = X[te]; c = col[te]; l = c @ L; rel = l; d = np.abs(x[:, 2] - t['parting']); side = ss(.036, .016, np.abs(x[:, 0]))
    new = bone * (t['teeth'] * (1 - t['gaps'] + t['gaps'] * rel) * (.80 + .20 * side))[:, None]; line = ss(t['line'] + .0022, t['line'], d); new = new * (1 - .93 * line)[:, None]; col[te] = new; orm[te] = np.c_[.10 * (1 - line), np.full(len(x), .7), 0 * line]; h[te] *= .4          # (the eleven tiles of before; now single teeth)
    import teeth
    for k, parts in (('U', ('Skull',)), ('L', ('Jaw',))):    # roots under the bone at both rims, a dark line where the crowns come out
        m = np.char.startswith(pn, parts) & (np.abs(X[..., 2] - 1.662) < .045) & (X[..., 1] < -.066) & own; x = X[m]; r, w, hh = teeth.roots(x, k); front = ss(-.2, .5, nor[m] @ np.array([0, -1., 0]) + np.abs(nor[m][:, 0]) * .8); w = w * front; h[m] += w * r * .75 * 4.0 / rb_; c = col[m] * (1 + w * (.09 * r - .05))[:, None]; dk = w * ss(-.35, -1., r) * .30 + ss(9.6, 7.6, hh) * ss(3, 5, hh) * front * .55; col[m] = c * (1 - dk[:, None] * np.array([.85, 1., 1.15]))
    j = np.char.startswith(pn, 'Jaw') & own; x = X[j]; ax = np.abs(x[:, 0]); low = np.interp(ax, [0, 11, 24, 33, 41, 50, 63], [1.604, 1.606, 1.609, 1.615, 1.621, 1.630, 1.655]); e = (x[:, 2] - low) * 1000; out = ss(.1, .5, np.abs(nor[j][:, 0]) - nor[j][:, 1]); rim = np.exp(-((e - 4.5) / 2.6) ** 2) * out; hol = np.exp(-((e - 13.) / 4.5) ** 2) * out * ss(9, 17, ax * 1000)
    h[j] += (rim * 1.1 - hol * .9) * 4.0 / rb_; col[j] *= (1 + .16 * rim - .20 * hol - .30 * ss(1.0, -3.0, e))[:, None]          # chin: a lit rim along the lower edge, a hollow above it, dark below
    for sx in (-1, 1): q = x - np.array([sx * .0215, 0, 1.6235]); q[:, 1] = 0; d = np.linalg.norm(q * [1, 0, 1.2], axis=1) * 1000; k = ss(1.7, .8, d) * out; col[j] *= (1 - .75 * k)[:, None]; h[j] -= k * 2.5 / rb_
    teeth.paint(col, orm, h, relief, bone, noise)
def skirt(T, col, orm, mask, h, X, pn, own, cloth):
    m = np.char.startswith(pn, 'Coat.skirt'); x = X[m]; c = col[m]; mk = mask[m]; front = x[:, 1] < .02; n = noise(x, .012, 21) * .6 + noise(x, .005, 22) * .4
    for (cx, cz), (rx, rz), tilt in T['holes']:
        u, w = x[:, 0] - cx, x[:, 2] - cz; tear = .20 * noise(x, .0075, 23) + .13 * noise(x, .0032, 24); q = np.hypot((u + tilt * w) / rx, (w - tilt * u) / rz); e = q + tear; mm = (e - 1) * min(rx, rz) * 1000          # about millimetres from the torn edge, outside positive
        hole = ss(.35, -.35, mm) * front; lip = ss(-.2, .3, mm) * ss(2.6, 1.4, mm) * front; worn = ss(7., 2., mm) * (1 - hole) * front
        c = c * (1 - .30 * worn[:, None]); c = c * (1 - lip[:, None]) + np.array([.30, .205, .130]) * (.85 + .25 * n[:, None]) * lip[:, None] * (.55 + .45 * ss(.4, -.6, w / rz))[:, None]          # raw leather in the cut, lighter below where the light falls on it
        up = np.sqrt(np.maximum(1 - np.clip((u + tilt * w) / rx, -1, 1) ** 2, 0)) * rz - (w - tilt * u); shadow = ss(6.5, 1.5, up * 1000); thr = np.sin(2 * np.pi * (x[:, 0] + .5 * x[:, 2]) / .0034) * .16 + np.sin(2 * np.pi * x[:, 2] / .0034) * .10
        cl = np.array(cloth) / 255 * ((.80 + thr + .08 * n) * (1 - .70 * shadow))[:, None]; c = c * (1 - hole[:, None]) + cl * hole[:, None]; mk = np.maximum(mk, hole); h[m] = h[m] * (1 - hole)
    for (cx, cz), (rx, rz), a in T['stains']:
        e = np.hypot((x[:, 0] - cx) / rx, (x[:, 2] - cz) / rz) + .45 * n; w = ss(1.05, .55, e) * front * a * (1 - mk); l = np.clip((c @ L) / .16, .4, 1.5); c = c * (1 - w[:, None]) + np.array(T['blood']) / 255 * l[:, None] * w[:, None]
    col[m] = c; mask[m] = mk; print('skirt holes', round(float((mk[own[m]] > .5).mean()), 3), 'of the skirt')
