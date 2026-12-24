"""What rides on the moving body: elbow discs, shoulder plates, skirt panels with tabs, scabbard. Everything is measured on the skinned game mesh, frame by frame, then smoothed over time."""
from motion import *
from nb import Tree, W as WK
SC = np.load(WK / 'props/parts/Scabbard.npz')['lv']; YC = .006; SA = np.radians(np.arange(8) * 45.); PV = 0
F_ = lambda *k: FC[np.isin(np.array(PARTS)[part[FC[:, 0]]], k)]
LEGS, LEGL, SKF = F_('Trousers.L', 'Trousers.R', 'Fur.L', 'Fur.R'), F_('Trousers.L', 'Fur.L', 'Boot.L'), F_('Tunic', 'Tabs')
SKF = SKF[(np.hypot(V[SKF][:, :, 0], V[SKF][:, :, 1] - YC) > .05).all(1)]      # without the dark ceiling inside
_m = np.array([str(x) for x in g['mat']]) == 'dark'; LINING = np.zeros(len(V), bool); LINING[np.setdiff1d(FC[_m & np.isin(np.array(PARTS)[part[FC[:, 0]]], ('Tunic',))].ravel(), FC[~_m].ravel())] = True; LINING &= V[:, 2] > .78      # the gap to the leg is measured from the outer cloth
fr = lambda R, j: R[:, j] @ BR[j].T
def smooth_t(x, sig, loop, up=0):
    """x (n,...): optional widening of peaks, then a low pass; a loop's last frame equals its first."""
    from scipy.ndimage import maximum_filter1d
    y = x[:-1] if loop else x; m = 'wrap' if loop else 'nearest'
    if up: y = maximum_filter1d(y, up, axis=0, mode=m)
    y = gaussian_filter1d(y, sig, axis=0, mode=m); return np.concatenate([y, y[:1]]) if loop else y
def elbows(R):
    for s in 'LR': i = ix[f'B_{s}_Elbow']; R[:, i] = slerpR(fr(R, ix[f'B_{s}_UpperArm']), fr(R, ix[f'B_{s}_Forearm']), np.full(len(R), .5)) @ BR[i]
PAUL = .38
def plates(R, loop):
    """The shoulder plate takes a share of the arm's lift, none of its roll; less inwards, where the helmet and the horns are."""
    for s, k in (('L', 1), ('R', -1)):
        u = ix[f'B_{s}_UpperArm']; q = fr(R, ix[f'B_{s}_Clavicle']); a = np.einsum('nji,nj->ni', q, -R[:, u][:, :, 0]); d0 = -BR[u][:, 0]; w = np.array([Ro.from_matrix(minrot(d0, x)).as_rotvec() for x in a]); l = np.linalg.norm(w, axis=1, keepdims=True); w = w * PAUL * .62 * np.tanh(l / .62) / np.maximum(l, 1e-9) * 1.0
        w[:, 1] = np.where(-w[:, 1] * k > 0, w[:, 1] * .75, w[:, 1]); R[:, ix[f'B_{s}_Pauldron']] = q @ rv(smooth_t(w, .8, loop)) @ BR[ix[f'B_{s}_Pauldron']]
HG = np.array([Bp[ix[f'Skirt{i + 1}']] for i in range(8)]); TG = np.array([Bp[ix[f'Tab{i + 1}']] for i in range(8)]); OD = np.c_[np.sin(SA) * np.where(np.arange(8) % 2, .30, 1), -np.cos(SA), 0 * SA]; OD /= np.linalg.norm(OD, axis=1)[:, None]; TD = np.cross(OD, Z)
# the four corner panels open forwards and backwards with the legs, not sideways: otherwise the skirt stands like a bell
A0 = np.arctan2(((TG - HG) * OD).sum(1), HG[:, 2] - TG[:, 2]); L1 = np.linalg.norm(((TG - HG)[:, 2], ((TG - HG) * OD).sum(1)), axis=0)
_t = Tree(V, SKF); DH = np.array([.03, .07, .11, .15, .19, .23, .27, .31]); PROF = np.array([[(lambda h: (h[0] - HG[i]) @ OD[i] if h else np.nan)(_t.cast(HG[i] * [i % 2, 0, 1] + [0, YC, -d], OD[i], .4)) for d in DH] for i in range(8)]); PROF = np.array([np.interp(DH, DH[~np.isnan(q)], q[~np.isnan(q)]) for q in PROF])      # inside of the cloth below each hinge
def panel_rot(a, i): return rv(np.outer(a, np.cross(-Z, OD[i])))      # opens outwards by a radians, in the pelvis' rest axes
def set_skirt(R, al, be):
    q = fr(R, PV); sw = {2: al[:, 1] - al[:, 3], 6: al[:, 7] - al[:, 5]}      # the side panels hang, but go a little forwards and back with their neighbours
    for i in range(8): m = (q @ rv(np.outer(-.45 * sw[i], X)) if i in sw else q) @ panel_rot(al[:, i], i); R[:, ix[f'Skirt{i + 1}']] = m @ BR[ix[f'Skirt{i + 1}']]; R[:, ix[f'Tab{i + 1}']] = m @ panel_rot(be[:, i], i) @ BR[ix[f'Tab{i + 1}']]
def spread(a, d=.43):                                      # one cloth: a panel lifts its neighbours, within the front three and the back three; the sides follow by swinging (set_skirt)
    a = a.copy()
    for m, l, r in ((0, 1, 7), (4, 3, 5)):
        a[:, m] = np.maximum(a[:, m], np.maximum(a[:, l], a[:, r]) - d)
        for c in (l, r): a[:, c] = np.maximum(a[:, c], a[:, m] - d)
    return a
HANG = .0
def skirts(R, root, loop, gap=.0015, sway=None, rounds=6, name='', floor=False):
    """Each panel opens as far as the thigh behind it needs; the tab below hangs back towards the plumb line but stays off the leg. Then the real surfaces are compared and the panels opened where a leg still comes through."""
    p = fk(R, root); n = len(R); al, be = np.zeros((n, 8)), np.zeros((n, 8)); lv, li = np.unique(LEGS, return_inverse=True); li = li.reshape(-1, 3); q = fr(R, PV); sel = np.zeros(len(V), bool); sel[lv] = True; X_ = skin(R, p, sel); XL = np.einsum('nji,nvj->nvi', q, X_ - p[:, None, PV]) + Bp[PV]
    for i in range(8):
        d = XL - HG[i]; h = -d[..., 2]; o = (d * OD[i]).sum(-1); l = np.abs((d * TD[i]).sum(-1)); r = np.hypot(h, o); f = 1 - ss(.055, .115, l); nd = np.arctan2(o + gap * ss(.02, .17, h), h) - np.arctan2(np.interp(h, DH, PROF[i]), h); on = f * ss(.05, .09, r) * (r < L1[i] + .015) * (o > -.02); al[:, i] = np.maximum(-HANG, ((nd + HANG) * on - HANG).max(1))      # where the leg leaves room the panel hangs in, down to the plumb line
    al = spread(smooth_t(np.minimum(al, 1.45), 1.0, loop, 3)); up = q[:, 2, 2]
    skv, ski = np.unique(SKF, return_inverse=True); ski = ski.reshape(-1, 3); ssel = np.zeros(len(V), bool); ssel[skv] = True; low = (V[skv][:, 2] < .885) & ~LINING[skv]; inner = V[lv][li].mean(1)[:, 2] > .835; ang = np.arctan2(V[skv][:, 0], -(V[skv][:, 1] - YC)) % (2 * math.pi) / (2 * math.pi / 8); sec = np.round(ang).astype(int) % 8; tab = V[skv][:, 2] < .725; worst = 0
    be = -.55 * al
    GZ = .003 + .0055 * ss(.875, .790, V[skv][low][:, 2]); GZ[(np.array(PARTS)[part[skv][low]] == 'Tabs') & (V[skv][low][:, 2] > .716)] = .0045      # the cloth may lie close at the hip, the hem needs room
    for k in range(rounds + 1):
        set_skirt(R, al, be); p = fk(R, root); Y_ = skin(R, p, ssel); ea, eb = np.zeros_like(al), np.zeros_like(be); worst = 0
        for f in range(n):
            t = Tree(X_[f], li); y = Y_[f][low]; pt, tr, di = t.near(y, .12); ok = (tr >= 0) & (di < .045) & ~inner[np.maximum(tr, 0)]; sd = np.where(ok, ((y - pt) * t.N[np.maximum(tr, 0)]).sum(1), 9.); sd = np.where(ok, np.sign(sd) * di, 9.); need = np.maximum(0, GZ - sd); worst = max(worst, -min(0, sd.min())); dep = np.maximum(.06, HG[0, 2] - V[skv][low][:, 2])
            for i in range(8): m = sec[low] == i; a = m & ~tab[low]; b = m & tab[low]; ea[f, i] = (need[a] / dep[a]).max() if a.any() else 0; eb[f, i] = (need[b] / .07).max() if b.any() else 0
        if k == rounds: break
        al = np.minimum(al + smooth_t(np.minimum(ea, .25), .8, loop, 3) * 1.1, 1.45); al = spread(al); be = be + smooth_t(eb, .8, loop, 3) * .8; be = .6 * be + .2 * (np.roll(be, 1, 1) + np.roll(be, -1, 1)); be = np.clip(be, -.5, .4)
    if floor:                                              # under a lying body the ground presses the cloth flat: it wins over the leg
        zr = V[skv][:, 2]; dp = np.maximum(.06, HG[0, 2] - zr); a0, b0 = al.copy(), be.copy(); ws, wt = (np.stack([W[skv][:, ix[f'{k}{i + 1}']] for i in range(8)], 1) for k in ('Skirt', 'Tab')); m1 = [(ws + wt)[:, i] > .3 for i in range(8)]; m2 = [wt[:, i] > .3 for i in range(8)]
        for k in range(60):                                # every sinking point turns the joints that carry it; smooth in time while it settles
            s_ = np.maximum(0, .0025 - skin(R, fk(R, root), ssel)[..., 2])
            if s_.max() < .001: break
            e1 = np.stack([(s_[:, m] / dp[m]).max(1) for m in m1], 1); e2 = np.stack([s_[:, m].max(1) / .07 for m in m2], 1); al = np.maximum(al - e1 * .5, -.5); be = np.clip(be - e2 * .35, -.9, .5)
            if k < 45: al = a0 + smooth_t(al - a0, .7, False); be = b0 + smooth_t(be - b0, .7, False)
            set_skirt(R, al, be)
        print(f'  skirt {name}: {s_.max() * 1000:.1f} mm of cloth left under the floor after {k + 1} rounds')
    print(f'  skirt {name}: opens up to {np.degrees(al.max(0)).round().astype(int).tolist()} deg, tabs {np.degrees(be.min()).round():.0f}..{np.degrees(be.max()).round():.0f}; leg through cloth worst {worst * 1000:.1f} mm'); return al, be
AXY = np.linspace(-.05, SC[:, 1].min() + .004, 16); AXR = np.array([np.abs(SC[np.abs(SC[:, 1] - y) < .05][:, 2]).max() if (np.abs(SC[:, 1] - y) < .05).any() else .014 for y in AXY]) + .009
def scabbard(R, root, loop, al, name=''):
    """Swings out or back as little as it can to stay off the left leg and the skirt: its middle line never crosses a surface and keeps half its thickness away. Where the panel under it opens (al, from skirts) its strap lets it move out as well. Returns that shift."""
    j = ix['Scabbard']; q = fr(R, PV); p = fk(R, root); sh = np.tan(np.minimum(.6 * al[:, 2] + .4 * al[:, 1], 1.)) * .085; sh = np.einsum('nij,j->ni', q, np.array([.98, -.17, 0])) * smooth_t(sh, .8, loop)[:, None]; p[:, j] += sh; n = len(R); sv, si = np.unique(np.vstack([LEGL, SKF]), return_inverse=True); si = si.reshape(-1, 3); sel = np.zeros(len(V), bool); sel[sv] = True; Y_ = skin(R, p, sel)
    ga, gb = np.meshgrid(np.radians(np.arange(-4, 65, 4.)), np.radians(np.arange(-32, 29, 4.)), indexing='ij'); G = np.c_[ga.ravel(), gb.ravel()]; mk = lambda G: rv(np.c_[-G[:, 1], -G[:, 0], 0 * G[:, 0]]) @ BR[j]; C = np.zeros((n, len(G))); AX = mk(G)[:, :, 1]
    def cost(t, P0, A):                                    # A (k,3): directions of the scabbard's y
        y = P0 + A[:, None] * AXY[None, :, None]; k = len(A); _, _, d = t.near(y.reshape(-1, 3), .10); d = np.minimum(d.reshape(k, -1), .1); a, b = y[:, 0], y[:, -1]; l = np.linalg.norm(b - a, axis=1); h, i, _ = t.rays(a, (b - a) / l[:, None], l); return np.maximum(0, AXR - d).max(1) + np.where(i >= 0, .02 + .5 * np.maximum(l - h, 0), 0), y[..., 2].min(1)
    for f in range(n): t = Tree(Y_[f], si); c, z = cost(t, p[f, j], AX @ q[f].T); C[f] = 1500 * c + 1500 * np.maximum(0, .016 - z)
    C += 6 * (G[:, 0] ** 2 + 5 * (G[:, 1] - .06) ** 2); D = ((G[:, None] - G[None]) ** 2).sum(-1) * 60 + 1e3 * (np.abs(G[:, None] - G[None]).max(-1) > math.radians(9)); rep = 2 if loop else 1; o = list(range(n - 1)) * rep + [0] if loop else list(range(n)); J = C[o[0]].copy(); back = []
    for f in o[1:]: T = J[None] + D; back.append(T.argmin(1)); J = T.min(1) + C[f]
    k = [int(J.argmin())]; [k.append(int(b[k[-1]])) for b in back[::-1]]; k = np.array(k[::-1]); g_ = G[k]; g_ = np.concatenate([g_[n - 1:2 * n - 2], g_[n - 1:n]]) if loop else g_; g_ = smooth_t(g_, .8, loop); R[:, j] = q @ mk(g_); w = [float(cost(Tree(Y_[f], si), p[f, j], R[f, j][:, 1][None])[0][0]) for f in range(n)]
    print(f'  scabbard {name}: out {np.degrees(g_[:, 0].min()):.0f}..{np.degrees(g_[:, 0].max()):.0f}, back {np.degrees(g_[:, 1].min()):.0f}..{np.degrees(g_[:, 1].max()):.0f} deg; too near leg or skirt by {max(w) * 1000:.1f} mm (frame {int(np.argmax(w))}), shifted out {np.linalg.norm(sh, axis=1).max() * 1000:.0f} mm'); return sh
