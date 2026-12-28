# stride: speed of the planted sole
for c in ('Walking', 'Running'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []; h = .012 if c != 'Running' else .035
    for sd in (1, -1): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < h) & (lo[1:] < h); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((round(float(k.mean()), 2), round(float(np.median(vy[k])), 3)))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o])) * (len(s) - 1) / 30, 3)
for c,alias in [('Walking','Walk2'),('Running','Jog')]:
    for k in ('|R','|p','|s'): OUT_[alias+k]=OUT_[c+k]
np.savez_compressed(P / 'work/clips.npz', **OUT_); [print(k, v) for k, v in INFO.items()]
