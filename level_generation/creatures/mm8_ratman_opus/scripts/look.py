"""Head turned to every corner of the look limits (35 deg sideways, 20 up, 8 down; neck and head share it) on every third frame: head against vest, arms and blade; snout against the hump. look.py [clip ...] ; pic = a sheet of the corners -> review/stopA/07_look_corners.png"""
import sys
from gates import *
def turned(R, p, yaw, pitch):
    v = (Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'): j = [ix[n]] + list(KIDS[ix[n]]); o = p[ix[n]].copy(); R[j] = q @ R[j]; p[j] = o + (p[j] - o) @ q.T
    return R, p
YAW, UP, DOWN = 35, 20, -8      # the look limits proposed in actors_rows.patch (installed: 45, 30, -30)
CN = [(y, q) for y in (-YAW, 0, YAW) for q in (DOWN, 0, UP)]
if __name__ == '__main__':
    if 'pic' in sys.argv:
        from stopa import many, text, O; R, p = c['Standing|R'][0], c['Standing|p'][0]; ce = p[ix['B_Neck']] + [0, -.08, .03]; J = [(meshes(*turned(R, p, *np.radians(q))), dict(d=d, center=ce, wide=.95, h=420, ao=6)) for d in ((-.6, -.8, .1), (.5, .8, .5)) for q in CN]; im = [text(x, 'yaw %d pitch %d' % CN[i % 9]) for i, x in enumerate(many(J))]; shot.save(shot.vcat([shot.hcat(im[i:i + 9][::1], 4) for i in (0, 9)]), O / '07_look_corners.png'); sys.exit()
    OUT = FC[MATS == 'vest'] if 'MATS' in globals() else np.load(P / 'work/rig.npz')['f'][np.load(P / 'work/rig.npz')['mat'] == 'vest']; he = JM('B_Head', 'B_Jaw', 'B_L_Ear', 'B_R_Ear') & soft; neck = JM('B_Neck', 'B_Spine2') & (PNV == 'Skin'); arms = ra | la
    for n in sys.argv[1:] or ('Standing', 'Walking', 'Attack', 'Fidget'):
        o = {}
        for f in range(0, len(c[n + '|R']), 3):
            for y, q in CN:
                R, p = turned(c[n + '|R'][f], c[n + '|p'][f], *np.radians([y, q])); x = skin(R[None], p[None])[0]
                for k, a, T in (('head>vest', he, TF(vest)), ('head>arms', he, TF(arms)), ('neck>vest seen from outside', neck, OUT), ('neck>lining (hidden)', neck, TF(vest))):
                    i = hits(x, T, edges_of(TF(a)), x)
                    if len(i): u = np.unique(edges_of(TF(a))); o.setdefault(k, []).append((len(i), f, y, q))
                i = hits(x, TF(he), SE, SV @ R[ix['Sword']].T + p[ix['Sword']])
                if len(i): o.setdefault('blade>head', []).append((len(i), f, y, q))
        print(n, {k: f'{len(v)}x, worst {max(v)[0]} edges (f{max(v)[1]} yaw {max(v)[2]} pitch {max(v)[3]})' for k, v in o.items()} or 'clear')
