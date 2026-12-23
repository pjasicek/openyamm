"""Step 1c: the two skirts. The underskirt is a bell with soft flutes; the overskirt a second bell, split
in front, whose flutes start at the hips, grow to the hem and differ in width and depth, as a full skirt hangs. Writes work/skirt.blend (Underskirt, Overskirt)."""
exec(open(__file__.replace('skirt.py', 'helpers.py')).read()); exec(open(__file__.replace('skirt.py', 'trunk.py')).read())
T = json.loads((P / 'scripts/tune.json').read_text())['skirt']; F = -math.pi / 2
HEM_U, HEM_O = T['hem_under'], T['hem_over']
# half axes of the bell by height: waist and hips from the body, then opening to the hem
def bell(a, z, off=0.0):
    z = np.asarray(z, float); r0 = trunk(a, np.maximum(z, .90)); k = ss(.98, .60, z) ; rx, ryf, ryb = T['bell']; s = np.sin(a); ry_ = np.where(s < 0, ryf, ryb); e = 1 / np.sqrt((np.cos(a) / rx) ** 2 + (s / ry_) ** 2)
    q = np.clip((.98 - z) / (.98 - HEM_U), 0, 1); lin = r0 + (e - trunk(a, .90)) * q ** T['flare']; return np.maximum(r0 * (1 - .15 * k), lin) + off
_bell = bell; _Z = np.linspace(HEM_U - .02, WAIST + .02, 120); _A = np.linspace(0, 2 * math.pi, 181)
_G = np.array([_bell(_A, np.full(181, z)) for z in _Z]); _G = np.maximum(gaussian_filter1d(_G, 9, axis=0), np.array([trunk(_A, np.full(181, max(z, .80))) if z > .86 else 0 * _A for z in _Z])); _G = gaussian_filter1d(_G, 3, axis=0)      # no crease at the hips
def bell(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float) % (2 * math.pi), np.asarray(z, float)); fa = a / (2 * math.pi) * 180; i = np.clip(fa.astype(int), 0, 179); u = fa - i; fz = np.clip((z - _Z[0]) / (_Z[1] - _Z[0]), 0, 118.999); k = fz.astype(int); w = fz - k
    return (_G[k, i] * (1 - u) + _G[k, i + 1] * u) * (1 - w) + (_G[k + 1, i] * (1 - u) + _G[k + 1, i + 1] * u) * w + (off - .0035) * (1 - ss(1.03, 1.075, z)) + .0035 - (_G[k, i] * (1 - u) + _G[k, i + 1] * u - trunk(a, z)) * ss(1.03, 1.075, z)      # under the belt: the trunk
def place(a, z, r): return np.stack([np.cos(a) * r, CY + .012 * ss(1, .2, z) + np.sin(a) * r, z], -1)
S, R = 288, 100; a = np.linspace(0, 2 * math.pi, S, endpoint=False); z = np.interp(np.linspace(0, 1, R), [0, 1], [WAIST - .005, HEM_U]); A, Z = np.meshgrid(a, z)
nw = T['under_waves']; uph = lambda A: nw * A + .9 * np.sin(2 * A + .4) + .35 * np.sin(3 * A + 1); g = ss(T['under_top'], HEM_U + .01, Z); am = 1 - .28 * np.exp(-((np.angle(np.exp(1j * (A - F)))) / .5) ** 2) + .22 * np.sin(3 * A + 2); wv = np.sin(uph(A) + .35 * np.sin(2 * A) * (1 - g)); fl = T['under_amp'] * g * am * (wv - .25 * np.cos(2 * uph(A))) + .0012 * g * np.sin(3 * uph(A))      # soft waves that grow to the hem
U3 = place(A, Z - .007 * g ** 3 * wv * am + .008 * g ** 3 * np.sin(2 * A + 1), bell(A, Z, -.010) + fl); v, f = grid(U3); under = fix(obj('Underskirt', v, f, 'chemise')); p_ = uph(a); under['lo'] = sorted({int(np.argmin(np.abs(p_ - p_[0] - math.pi / 2 * m))) for m in range(4 * nw)})
# ---- the cloth: columns 0 and S-1 are the edges of the split
S, R = 300, 100; s = np.linspace(0, 1, S); q = np.linspace(0, 1, R); L = WAIST - HEM_O; Zc = WAIST - L * q; hx = .001 + T['open'] * np.clip((T['split'] - Zc) / (T['split'] - HEM_O), 0, 1) ** T['open_pow']; N = T['flutes']; Q = np.repeat(q[:, None], S, 1); Z = WAIST - L * Q; A = np.zeros((R, S))
for i in range(R): r_ = bell(np.array([F]), Zc[i:i + 1], .012)[0]; g_ = math.asin(min(.6, hx[i] / r_)); A[i] = F + g_ + s * (2 * math.pi - 2 * g_)
g = np.clip((WAIST - .06 - Z) / (WAIST - .06 - HEM_O), 0, 1); e = np.minimum(s, 1 - s)[None]; edge = ss(0, .035, e)                                     # the split's edges lie close to the bell
B = A - F; ph = N * B + 1.1 * np.sin(2 * B + .5) + .6 * np.sin(3 * B + 2) + .55 * np.sin(2.6 * g + 2 * np.sin(2 * B + 1)) ; amp = T['flute_amp'] * g * ss(0, .55, g) * (1 + .35 * np.sin(5 * B + 1)) * edge; k = np.sin(ph)
sh = .5 * (1 + k) ** 1.0; r = bell(A, Z, .012) + .012 * g ** 2 * edge + amp * 2 * sh + .004 * g * np.sin(2 * ph + 1.0) * edge; A2 = A + edge * .42 * amp / bell(A, Z) * np.sin(2 * ph)            # the flutes belly out sideways, the valleys are narrow
X = place(A2, Z + .012 * g ** 3 * np.sin(3 * B + 1) + .005 * g ** 3 * k * edge, r); hem = X[-1] * 1.0; d_ = hem - [0, CY, 0]; d_[:, 2] = 0; d_ /= np.linalg.norm(d_, axis=1)[:, None]
v, f = grid(X, close_u=False); over = fix(obj('Overskirt', v, f, 'dress')); h = X[-1]; print('HEM z', h[:, 2].min().round(3), h[:, 2].max().round(3), 'x', h[:, 0].min().round(3), h[:, 0].max().round(3), 'y', h[:, 1].min().round(3), h[:, 1].max().round(3), 'split', (h[0] - h[-1]).round(3))
for o in list(bpy.data.objects):
    if o.name not in ('Underskirt', 'Overskirt'): bpy.data.objects.remove(o)
    else: o.modifiers.clear()
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/skirt.blend'))
