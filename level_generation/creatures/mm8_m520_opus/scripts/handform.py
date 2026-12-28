# run inside bulk.py after headform.py: a giant's hands (fingers shorter and a third thicker, blunt), thicker legs above the boots. Moves the finger joints with the skin.
FK = {}
for i in range(1, 6):
    for s_, S in ((1, 'L'), (-1, 'R')):
        k0 = 2 if i == 1 else 1; nm = [f'finger{i}-{k}.{S}' for k in range(k0, 4)]; K = J[nm[0]].copy(); w = W[:, [bn.index(n) for n in nm]].sum(1); w = np.clip(w, 0, 1); SH = .93 if i > 1 else .95; own = np.flatnonzero(w > .01)
        for n in nm: FK[n] = (K, SH); J[n] = K + (J[n] - K) * SH
        C['J'][[list(map(str, C['bn'])).index(n) for n in nm]] = [J[n] for n in nm]; p = v[own] - (v[own] - K) * ((1 - SH) * w[own])[:, None]; ax = np.array([J[n] for n in nm]); ax = np.vstack([ax, ax[-1] + un(ax[-1] - ax[-2]) * .035]) if i > 1 else np.vstack([ax, ax[-1] + un(ax[-1] - ax[-2]) * .045])
        best = np.full(len(p), 9.); foot = p.copy(); al = np.zeros(len(p)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]
        for a in range(len(ax) - 1):
            d = ax[a + 1] - ax[a]; t = ((p - ax[a]) @ d) / (d @ d); t = np.clip(t, 0 if a else -9, 1 if a < len(ax) - 2 else 9); q = ax[a] + t[:, None] * d; e = np.linalg.norm(p - q, axis=1); m = e < best; best = np.where(m, e, best); foot[m] = q[m]; al[m] = (L[a] + t * (L[a + 1] - L[a]))[m]
        mid = np.array([foot[(w[own] > .8) & (np.abs(al - x) < .004)].mean(0) * 0 + (p - foot)[(w[own] > .8) & (np.abs(al - x) < .004)].mean(0) if ((w[own] > .8) & (np.abs(al - x) < .004)).any() else [0, 0, 0] for x in np.linspace(0, L[-1], 9)]); off = np.stack([np.interp(al, np.linspace(0, L[-1], 9), gaussian_filter(mid[:, j], 1)) for j in range(3)], 1)      # the bone does not run in the middle of the finger
        g = np.interp(al / L[-1], [-.2, .15, .6, 1.], [1.12, 1.30, 1.34, 1.42]) if i > 1 else np.interp(al / L[-1], [-.2, .2, .6, 1.], [1.05, 1.22, 1.26, 1.32]); c_ = foot + off; v[own] = p + (p - c_) * ((g - 1) * w[own])[:, None]
hm = grp('wrist', 'finger', 'metacarpal'); v = smooth(v, E, 6, .4, np.clip(hm * 2 - .6, 0, 1) * np.exp(-((grp(*[f'finger{i}-1' for i in range(1, 6)]) - .5) / .35) ** 2))
lw = grp('upperleg', 'lowerleg', 'foot', 'toe')
for s_, S in ((1, 'L'), (-1, 'R')):
    a, b, c_ = (J[n + '.' + S] for n in ('upperleg01', 'lowerleg01', 'foot')); m = np.flatnonzero((v[:, 0] * s_ > 0) & (v[:, 2] > .30) & (v[:, 2] < .84) & (lw > .3)); z = v[m, 2]; q = np.where((z > b[2])[:, None], b + (a - b) * ((z - b[2]) / (a[2] - b[2]))[:, None], b + (c_ - b) * ((z - b[2]) / (c_[2] - b[2]))[:, None]); k = np.interp(z, [.30, .37, .44, .50, .58, .70, .82], [0, .05, .15, .14, .10, .05, 0]); v[m, :2] += (v[m, :2] - q[:, :2]) * k[:, None]
print('HANDFORM')
