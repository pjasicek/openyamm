# the gaits, run from clips.py: legs and trunk from the accepted gaits of the installed model, spear level at the right hip with the point ahead, shield arm out at the side
def phase_of(q, s):
    """+1 when foot s is furthest behind"""
    n = len(q); o = 'R' if s == 'L' else 'L'; d = q[:-1, ix[f'B_{s}_Foot'], 1] - q[:-1, ix[f'B_{o}_Foot'], 1]; th = 2 * math.pi * np.arange(n - 1) / (n - 1); return 2 * math.pi * np.arange(n) / (n - 1) + np.angle((d * np.exp(-1j * th)).sum())
def carried(R, root, p, z, amp, lift, side=24.):
    q = r.fk(R, root); c = np.cos(phase_of(q, 'R')); m = q[:-1, ix['B_Spine1']].mean(0); sh = q[:, ix['B_Spine1']] - m; kp = np.array(p) + m * [1, 1, 0] + sh * .85 + np.outer(c, [0, -amp, amp * .30]); kz = unit(np.array(z, float) + np.outer(c, [0, 0, lift])); return spear(R, root, kp, kz, [0, 0, 1.], 0., loop=True, side=side, wz=-.10)
def shielded(R, root, off, amp, dors, pole):
    q = r.fk(R, root); c = np.cos(phase_of(q, 'L')); H = q[:, ix['B_L_UpperArm']] + np.array(off) + np.outer(c, [0, -amp, amp * .35]); R = arm(R, root, 'L', H, pole)
    def one(Q): return twists(fingers(hand(Q, 'L', dors, BK['L'] - 3, 0), 'L', CU['L']))
    return guard(one(R), root, one, np.zeros(len(R)), loop=True, sides='L')
CALM = dict(Walk2=(.84, .9), Jog=(.95, 1.), Sprint=(.90, .60))
def level(root, up, side):
    """the hips: two rises a cycle and no faster shaking, a little less up and down and to the sides"""
    q = root[:-1]; f = np.fft.rfft(q, axis=0); f[4:] = 0; q = np.fft.irfft(f, len(q), axis=0); m = q.mean(0); q = m + (q - m) * [side, 1, up]; return np.vstack([q, q[:1]])
for nm, key, dur, kw, fw, sp, sl in (('Walk2', 'walk', 24 / 30, dict(trunk=.35, lean=1.5, sm=.6), dict(wide=.082), ([-.335, -.150, .845], [-.20, -.97, -.09], .040, .02), ([.205, -.075, -.495], .055, [.80, .50, .25], [.35, .93, 0])),
                                     ('Jog', 'run', 20 / 30, dict(trunk=.35, lean=4, sm=.6), dict(wide=.066), ([-.315, -.165, .935], [-.13, -.985, -.06], .050, .03), ([.200, -.190, -.400], .075, [.82, .20, .50], [.35, .90, -.2])),
                                     ('Sprint', 'sprint', 16 / 30, dict(trunk=.55, lean=5, sm=.6), dict(wide=.060), ([-.315, -.200, .925], [-.12, -.99, -.06], .035, .03, 21.), ([.195, -.210, -.375], .090, [.80, .10, .58], [.35, .88, -.25]))):
    if W_(nm): R, root, t = cyc(nm, key, dur, **kw); root = level(root, *CALM[nm]); R, root = feet(R, root, t, nm, **fw); R = carried(shielded(R, root, *sl), root, *sp); report(nm, R, root, t); tell(nm, CL[nm + '|R'], root)
