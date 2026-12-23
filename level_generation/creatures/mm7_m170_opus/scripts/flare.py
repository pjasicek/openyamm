"""Step 1b3: the simulated skirt opened to the bell shape of the sprite, folds kept, hem straight (the simulation had caught it on the shoes).
work/cloth_skirt.blend -> work/drape_skirt.blend."""
exec(open(__file__.replace('flare.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/cloth_skirt.blend')) as (a, b): b.objects = ['Skirt']
o = b.objects[0]; sc.collection.objects.link(o); me = o.data; R, S = list(o['grid'])[:2]; X = np.array([v.co[:] for v in me.vertices]).reshape(R, S, 3); q = np.linspace(0, 1, R)
i0, i1 = int(.50 * R), int(.80 * R); d = (X[i1] - X[i0]) / (q[i1] - q[i0]); d[:, :2] = (np.roll(d[:, :2], 1, 0) + 2 * d[:, :2] + np.roll(d[:, :2], -1, 0)) / 4      # below the knee the folds hang on in their own direction
for i in range(R): w = float(ss(.66, .84, q[i])); X[i] = X[i] * (1 - w) + (X[i1] + d * (q[i] - q[i1])) * w
for _ in range(3): X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4
k = np.linspace(0, 1, R) ** 1.15; X[..., 0] *= (1 + (.378 / np.abs(X[-1, :, 0]).max() - 1) * k)[:, None]; lo, hi = X[-1, :, 1].min(), X[-1, :, 1].max(); s = 1 + (.635 / (hi - lo) - 1) * k; c = (lo + hi) / 2; X[..., 1] = X[..., 1] * s[:, None] + ((-.015 - c * s[-1]) * k)[:, None]
ang = np.arctan2(X[-1, :, 1], X[-1, :, 0]); wv = np.sin(8 * ang + .9 * np.sin(2 * ang + .6) + .5); hem = .021 + .016 * (1 + .75 * wv + .25 * np.sin(3 * ang + 1)) / 2; out = X[-1] - X[-1].mean(0); out[:, 2] = 0; out /= np.linalg.norm(out, axis=1)[:, None]; X += (out * (.010 * np.sin(8 * ang + .9 * np.sin(2 * ang + .6) + 1.4))[:, None])[None] * (ss(.62, 1, q) ** 1.3)[:, None, None]; X[..., 2] += (hem - X[-1, :, 2])[None] * (q ** 3)[:, None]
# the two gold borders run down the crest of a fold each, not in a valley
c0 = X.mean(1, keepdims=True); rad = np.linalg.norm((X - c0)[..., :2], axis=2); crest = (rad - (np.roll(rad, 7, 1) + np.roll(rad, -7, 1)) / 2)[int(.15 * R):].mean(0); fr = -np.arctan2(X[-1, :, 0], -X[-1, :, 1] + .0); u = np.linspace(0, 360, S, endpoint=False); T = []
for a in (270 - 52, 270 + 52): d = np.abs((u - a + 180) % 360 - 180); sc_ = np.where(d < 17, crest - d * 2e-5, -9); T.append(int(sc_.argmax())); print('border at column', T[-1], 'angle', u[T[-1]], 'crest mm', round(1000 * crest[T[-1]], 1))
o['trims'] = T; st = np.linalg.norm(np.roll(X, -1, 1) - X, axis=2); tr = np.zeros((R, S))
for c in T:
    for sg in (1, -1):
        acc = np.zeros(R)
        for k_ in range(0, 9): j = (c + sg * k_) % S; tr[:, j] = np.maximum(tr[:, j], ss(.0125, .0095, acc)); acc += st[np.arange(R), j if sg > 0 else (j - 1) % S]
hemd = np.cumsum(np.r_[0, np.linalg.norm(np.diff(X[::-1, 0], axis=0), axis=1)])[::-1]; tr = np.maximum(tr, ss(.034, .031, hemd)[:, None]); me.attributes['trim'].data.foreach_set('value', tr.ravel().astype('f4'))
me.vertices.foreach_set('co', X.ravel()); me.update(); print('FLARE hem', X[-1].min(0).round(3), X[-1].max(0).round(3)); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/drape_skirt.blend'))
