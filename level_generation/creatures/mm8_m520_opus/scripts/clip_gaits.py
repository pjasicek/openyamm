# the gaits, run from clips.py: legs and trunk from a donor giant, feet planted at one speed; arms swing long and wide, trunk well forward, head up (sprite WAa-WAh)
OPEN = np.array([[-12, -2], [-9, -3], [-7, -1], [-5, 1], [-3, 3.]])      # open hands with stretched fingers
CALM = dict(Walking=(.80, 1.), Jog=(.85, .62), Running=(.85, .62), Sprint=(.85, .6))
G_ = dict(Walking=('walk', 36, dict(trunk=.30, lean=22, sm=.7, longer=1.42, dip=.050, kick=1.15, swing=([.200, .375, -.270], [.115, -.415, -.290], .03, .195), pole=(.42, .90, -.1), dr=([.85, .25, .45], [.80, -.25, .55]), back=(4, -2)), dict(wide=.105, lift=.034)),
          Jog=('run', 26, dict(trunk=.74, lean=21, sm=.6, longer=1.10, dip=.030, swing=([.205, .310, -.290], [.105, -.385, -.240], .03, .12), pole=(.60, .78, -.2), dr=([.85, .2, .5], [.70, -.3, .65]), back=(6, 0)), dict(wide=.090)),
          Running=('run', 24, dict(trunk=.74, lean=24, sm=.5, longer=1.22, dip=.035, kick=1.05, swing=([.205, .340, -.265], [.100, -.400, -.200], .03, .12), pole=(.60, .78, -.2), dr=([.85, .2, .5], [.70, -.3, .65]), back=(6, 0), quick=(.06, .45)), dict(wide=.085)),
          Sprint=('run', 20, dict(trunk=.74, lean=28, sm=.5, longer=1.32, dip=.045, kick=1.10, swing=([.200, .365, -.235], [.095, -.410, -.150], .03, .12), pole=(.60, .78, -.2), dr=([.85, .2, .5], [.70, -.3, .65]), back=(6, 0), quick=(.10, .45)), dict(wide=.080)))
for nm, (key, fr_, kw, fw) in G_.items():
    if W_(nm):
        R, root, t = cyc(nm, key, fr_ / 30, cur=OPEN + (0 if nm == 'Walking' else 7), **kw); root = level(root, *CALM[nm]); R, root = feet(R, root, t, nm, **fw)
        for j_ in range(len(NM)): R[-1, j_] = R[0, j_]
        root[-1] = root[0]; report(nm, R, root, t); q_ = r.skin(R, r.fk(R, root), np.nonzero(r.W[:, ix['B_Head']] > .5)[0])[..., 2].max(1); print('   head bob % of the height', round(100 * float(np.ptp(q_)) / 1.69, 1), 'game stride m', round(float(CL[nm + '|v'][0]) * t[-1] * 1.4, 3))
