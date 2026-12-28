"""stope.py: the boards of STOP E. Old = the version of the second review (work/before_final2), new = work/cand/painted; same angle, same pose, same size. 1 changed places, 2 knee in white, 3 hit and walk beside the sprite, 4 head, 5 corpse with heights."""
import sys; A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
from tx_look import *
O = P / 'review/claude/stopE'; OLD, NEW = W / 'before_final2', GL; fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17); C_ = {}; GG = {OLD: G('', OLD / 'mm7_m438.glb'), NEW: G('', GL / 'mm7_m438.glb')}
def mod(fold, clip, s, tier='a', white=False):
    k = (str(fold), clip, s, tier, white)
    if k not in C_:
        t, M, _ = mats(GG[fold], clip); j = int(np.abs(t - s).argmin()); m = Model(clip, j, tier, fold)
        if white: m.parts = [(v, n, f, uv, np.full((4, 4, 3), .52), np.dstack([np.zeros((4, 4, 2)), np.ones((4, 4))]), np.dstack([np.zeros((4, 4)), np.ones((4, 4)), np.zeros((4, 4))])) for v, n, f, uv, *_ in m.parts]
        C_.clear() if len(C_) > 6 else None; C_[k] = (m, M[j])
    return C_[k]
def shot(fold, clip, s, az, el, jn, d, sp, z, tier='a', white=False): m, M = mod(fold, clip, s, tier, white); return m.shot(az, el, (M[NAMES.index(jn)] @ np.r_[BIND['p'][NAMES.index(jn)] * 1000, 1])[:3] + d, sp, z)
def pairs(name, V, z=430, cols=3, tier='a', white=False):
    """old and new side by side, cols pairs in a row"""
    rows = -(-len(V) // cols); im = Image.new('RGB', (cols * (2 * z + 14), rows * (z + 24)), (24, 26, 30)); dr = ImageDraw.Draw(im)
    order = sorted(range(len(V)), key=lambda i: (V[i][1], V[i][2]))
    for fold in (OLD, NEW):
        for i in order:
            t, clip, s, az, el, jn, d, sp = V[i]; x, y = i % cols * (2 * z + 14), i // cols * (z + 24); n = fold is NEW; im.paste(shot(fold, clip, s, az, el, jn, d, sp, z, tier, white), (x + n * (z + 4), y + 22)); dr.text((x + n * (z + 4) + 4, y + 1), ('new: ' if n else 'old: ') + t, fill=(255, 220, 120) if n else (170, 175, 185), font=fo)
    im.save(O / name, quality=90); print(O / name, im.size)
if not A_ or '1' in A_:
    pairs('01_legs.jpg', [('shin, front', 'Standing', 0, 0, 0, 'R_Calf', (0, 0, -160), 560), ('shin, his right', 'Standing', 0, -90, 0, 'R_Calf', (0, 0, -160), 560), ('shin, back', 'Standing', 0, 180, 0, 'R_Calf', (0, 0, -160), 560), ('Attack 0.40', 'Attack', .4, 0, 0, 'R_Calf', (0, 0, -160), 560), ('Walk 0.30', 'Walk2', .3, -90, 0, 'R_Calf', (0, 0, -150), 560), ('Walk 0.90', 'Walk2', .9, -90, 0, 'R_Calf', (0, 0, -150), 560), ('tears, his right', 'Standing', 0, -90, 0, 'R_Thigh', (0, 0, -170), 520), ('tears, his left', 'Standing', 0, 60, 0, 'L_Calf', (0, 0, 0), 640), ('inner thigh', 'Standing', 0, -25, 0, 'L_Calf', (0, 0, 200), 420)])
    pairs('02_arms.jpg', [('torn arm, front', 'Standing', 0, 0, 0, 'R_Forearm', (30, 0, 60), 460), ('torn arm, his right', 'Standing', 0, -90, 0, 'R_Forearm', (0, 0, 60), 460), ('ribs from behind', 'Standing', 0, -130, 0, 'Pelvis', (0, 0, 200), 420), ('raised arm, 0.40', 'Attack', .4, 0, 0, 'L_UpperArm', (90, 0, 40), 560), ('raised arm, 0.50', 'Attack', .5, 0, 0, 'L_UpperArm', (90, 0, 60), 560), ('reach, 0.60', 'Attack', .6, -90, 0, 'L_Forearm', (0, 0, 0), 620), ('grip, his left', 'Standing', 0, 90, 0, 'L_Hand', (0, 0, -20), 300), ('grip, his right', 'Standing', 0, -90, 0, 'L_Hand', (0, 0, -20), 300), ('hand in Dead', 'Dead', 0, 0, -80, 'L_Hand', (40, 0, 0), 300)])
if not A_ or '2' in A_:
    K = ('L_Calf', (0, 0, 40), 560); pairs('03_knee_white.jpg', [('Jog 0.083, front', 'Jog', .083, 0, 0, *K), ('Jog 0.083, 45 left', 'Jog', .083, 45, 0, *K), ('Sprint 0.050, front', 'Sprint', .05, 0, 0, *K), ('Death f21, front', 'Death', .7, 0, 0, *K), ('Death f21, above', 'Death', .7, 30, -50, *K), ('Dead, front above', 'Dead', 0, 0, -35, *K), ('Dead, his left', 'Dead', 0, 90, -20, *K), ('Sprint 0.367, right thigh', 'Sprint', .367, -20, 0, 'R_Thigh', (0, 0, -120), 560), ('Jog 0.542, right thigh', 'Jog', .542, -20, 0, 'R_Thigh', (0, 0, -120), 560)], white=True)
    pairs('04_knee_colour.jpg', [('Jog 0.083, front', 'Jog', .083, 0, 0, *K), ('Sprint 0.050, front', 'Sprint', .05, 0, 0, *K), ('Death f21, front', 'Death', .7, 0, 0, *K), ('Death f21, above', 'Death', .7, 30, -50, *K), ('Dead, front above', 'Dead', 0, 0, -35, *K), ('Sprint 0.367, right thigh', 'Sprint', .367, -20, 0, 'R_Thigh', (0, 0, -120), 560)])
if not A_ or '4' in A_:
    z = 520; H_ = ('Head', (0, 0, 70), 330); V = [('front', 0, 0), ('his right, three quarter', -45, 0), ('his right', -90, 0), ('back', 180, 0), ('his left', 90, 0), ('his left, three quarter', 45, 0), ('above, front', 0, -60), ('above, back', 180, -50), ('above, his right', -90, -45), ('below, front', 0, 25)]; im = Image.new('RGB', (5 * z, 2 * z)); dr = ImageDraw.Draw(im)
    for i, (t, az, el) in enumerate(V): im.paste(shot(NEW, 'Standing', 0, az, el, *H_, z, 'a'), (i % 5 * z, i // 5 * z)); dr.text((i % 5 * z + 6, i // 5 * z + 4), t, fill=(255, 220, 120), font=fo)
    im.save(O / '05_head.jpg', quality=92)
    pairs('06_neck_face.jpg', [('front', 'Standing', 0, 0, 0, 'Neck', (0, 0, 40), 420), ('back', 'Standing', 0, 180, 0, 'Neck', (0, 0, 40), 420), ('face', 'Standing', 0, 0, 0, 'Head', (0, -40, 30), 190), ('cheek', 'Standing', 0, -90, 0, 'Head', (0, -50, 40), 190), ('band from above', 'Standing', 0, -90, -45, 'Head', (0, 0, 110), 320), ('band from above, left', 'Standing', 0, 90, -45, 'Head', (0, 0, 110), 320)])
if not A_ or '3' in A_:
    mi, wa = (Image.open(P / f'review/lead_native/{n}.png').convert('RGB') for n in ('misc', 'walk')); w, h = mi.width / 8, 452; cells = []
    for t, i, s, az in (('na', 9, .133, 0), ('nb', 10, .3, 0), ('nc', 11, .467, 0), ('nd', 12, .567, 0)): k = i - 8; q = mi.crop((round(k * w), 462, round((k + 1) * w), 904)); cells.append((q.resize((round(q.width * 1.3), round(q.height * 1.3)), 0), f'sprite m438{t}0', 'Hit', s, az))
    ww = wa.width / 8
    for t, k, s in (('wc', 2, .6), ('wd', 3, .75), ('we', 4, .9), ('wf', 5, 1.033)): q = wa.crop((round(k * ww), 470, round((k + 1) * ww), 912)); cells.append((q.resize((round(q.width * 1.3), round(q.height * 1.3)), 0), f'sprite m438{t}2', 'Walk2', s, -90))
    z = 590; im = Image.new('RGB', (4 * 880, 2 * (z + 24)), (24, 26, 30)); dr = ImageDraw.Draw(im)
    for i, (q, t, clip, s, az) in enumerate(cells):
        x, y = i % 4 * 880, i // 4 * (z + 24); q = q.crop((0, 0, min(q.width, 420), q.height)); im.paste(q, (x, y + 22)); m = mod(NEW, clip, s)[0]; im.paste(m.shot(az, 0, np.array([0, 0, 860.]) if az == 0 else np.array([0, mod(NEW, clip, s)[1][0][1, 3] * 0, 860.]), 1860, z).crop((75, 0, 525, z)), (x + 424, y + 22)); dr.text((x + 4, y + 1), t, fill=(170, 175, 185), font=fo); dr.text((x + 428, y + 1), f'model {clip} {s:.2f} s', fill=(255, 220, 120), font=fo)
    im.save(O / '07_hit_walk.jpg', quality=90)
if not A_ or '5' in A_:
    m, M = mod(NEW, 'Dead', 0); z = 1500; im = Image.new('RGB', (z, 2 * 430), (24, 26, 30)); dr = ImageDraw.Draw(im); B_ = dict(np.load(W / 'body.npz')); pt_ = B_['part']; V_ = B_['v'] * 1000; WW = np.zeros((len(V_), len(NAMES))); [np.add.at(WW, (np.arange(len(V_)), B_['j'][:, b].astype(int)), B_['w'][:, b]) for b in range(4)]; A = np.einsum('ij,jkl->ikl', WW, M); vp = np.einsum('ikl,il->ik', A[:, :3, :3], V_) + A[:, :3, 3]; c = (vp.min(0) + vp.max(0)) / 2
    S = dict(skull=np.isin(pt_, ('Skull', 'Band')), back=(pt_ == 'Torso') & (V_[:, 2] > 1250), seat=np.isin(pt_, ('Seat', 'L trouser', 'R trouser')) & (V_[:, 2] > 800), heel=np.isin(pt_, ('R heel', 'R foot')), sole=np.isin(pt_, ('L heel', 'L foot', 'L toes')), hand=np.isin(pt_, ('Palm', 'Digit1', 'Digit2', 'Digit3', 'Digit4')), stump=np.isin(pt_, ('Stump', 'R arm')))
    for r, az in enumerate((-90, 90)):
        sp = 2150; R = Rotation.from_euler('ZX', [az, 0], degrees=True).as_matrix()[:, [0, 2, 1]]; pic = m.shot(az, 0, np.array([c[0], c[1], 210.]), sp, z); im.paste(pic.crop((0, z // 2 - 215, z, z // 2 + 215)), (0, r * 430)); fy = r * 430 + 215 + 210 / sp * z; dr.line((0, fy, z, fy), fill=(255, 210, 90))
        for n, (k, s) in enumerate(S.items()): i = np.flatnonzero(s)[vp[s][:, 2].argmin()]; x = ((vp[i] - [c[0], c[1], 210.]) @ R)[0] / sp * z + z / 2; ty = fy + 6 + 18 * (n % 3); dr.line((x, fy - 6, x, ty + 4), fill=(255, 210, 90)); dr.text((min(x + 3, z - 130), ty), f'{k} {vp[i, 2]:.1f} mm', fill=(255, 230, 150), font=fo)
    im.save(O / '08_corpse.jpg', quality=92)
