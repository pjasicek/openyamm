"""posedpics.py [figure belt fixes]: STOP A2 pictures of the posed game mesh (club in its loop, hands in the stand) and the before/after pairs of the fix log. Before = work/stopA_state (its own GLB)."""
import os, sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); WHAT = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, shot; from shot import view, small, hcat, vcat, save; from fk import G; from motion import C; from PIL import Image, ImageDraw; from boards import font
P = Path(__file__).resolve().parents[1]; O = P / 'review/claude/stopC1'; FX = P / 'review/claude/fixes'
S_, T_, L_ = shot.COL['skin'], (.09, .21, .10), (.30, .19, .10)
PC = {'Face': S_, 'R_Palm': S_, 'L_Palm': S_, 'LEye': (.6, .62, .58), 'REye': (.6, .62, .58), 'Crop': (.13, .065, .035), 'Cap': (.16, .16, .155), 'Doublet': T_, 'R_Sleeve': T_, 'L_Sleeve': T_, 'Robe': T_, 'Collar': (.05, .09, .32), 'Binding': (.33, .17, .045), 'Belt': (.20, .20, .20), 'Tail': (.20, .20, .20), 'Buckle': (.42, .42, .42), 'Loop': L_, 'Tab1': L_, 'Tab-1': L_, 'Purse': (.21, .16, .08), 'Flap': (.33, .22, .11), 'Latch': (.17, .06, .03), 'Stud': (.6, .4, .1), 'L_Boot': (.13, .05, .025), 'R_Boot': (.13, .05, .025), 'ClubW': (.27, .11, .045), 'Lining': (.035, .07, .05)}; shot.COL |= {'~' + k: c for k, c in PC.items()}
class Model:
    def __init__(s, glb, club, mesh):
        s.g = G('', Path(glb)); p = s.g.j['meshes'][0]['primitives'][0]; a = p['attributes']; s.v = s.g.acc(a['POSITION']) @ C.T * 1000; s.F = s.g.acc(p['indices']).reshape(-1, 3).astype(int); s.w, s.j = s.g.acc(a['WEIGHTS_0']), s.g.acc(a['JOINTS_0']); s.n = s.g.acc(a['NORMAL']) @ C.T
        ps = json.loads(Path(mesh).read_text())[1]; s.lab = np.concatenate([np.repeat(k, len(q)) for k, q, *_ in ps[:-1]]); s.lab = s.lab.astype('U12'); s.fc = np.concatenate([np.asarray(q[3], 'U12') for q in ps[:-1]]); assert len(s.fc) == len(s.F), (len(s.fc), len(s.F)); d = np.flatnonzero(s.lab == 'Doublet')[-588:]; s.lab[d[:294]] = 'R_Sleeve'; s.lab[d[294:]] = 'L_Sleeve'
        k = G('', Path(club)); p = k.j['meshes'][0]['primitives'][0]; s.cv = k.acc(p['attributes']['POSITION']) @ C.T * 1000; s.cf = k.acc(p['indices']).reshape(-1, 3).astype(int); sk = s.g.j['skins'][0]; s.ids = [s.g.n[i]['name'] for i in sk['joints']]; s.cn = next(n for n in s.g.h if 'lub' in n) if hasattr(s.g, 'h') else None
    def M(s, role): t, h = s.g.world(role); s.h = h; m = np.stack([h[n] for n in s.ids], 1); m = m.copy(); m[:, :, :3, :3] = C @ m[:, :, :3, :3] @ C.T; m[:, :, :3, 3] = m[:, :, :3, 3] @ C.T * 1000; return m
    def ms(s, m, club=True):
        ib = s.g.acc(s.g.j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).copy(); ib[:, :3, 3] = ib[:, :3, 3] @ C.T * 1000; ib[:, :3, :3] = C @ ib[:, :3, :3] @ C.T; T = m @ ib
        x = np.einsum('vk,vkab,vb->va', s.w, T[s.j, :3], np.c_[s.v, np.ones(len(s.v))]) * .001; q = s.lab[s.F]; first = q[:, 0]; o = [(x, s.F[first == k], '~' + k) for k in PC if (first == k).any() and k != 'Robe']; r0 = np.flatnonzero(s.lab == 'Robe')[0]; rb = first == 'Robe'; g_ = s.fc == 'Gold'; dk = s.fc == 'Lining'; o = [(x, s.F[(first == k) & ~g_ & ~dk], '~' + k) for k in PC if ((first == k) & ~g_ & ~dk).any() and k != 'Robe'] + [(x, s.F[rb & ~g_ & ~dk], '~Robe'), (x, s.F[g_], '~Binding')] + ([(x, s.F[dk], '~Lining')] if dk.any() else [])      # each face in the colour of its own region: gold bands, dark linings
        if club: c = m[s.ids.index('B_Club')] if 'B_Club' in s.ids else m[s.ids.index('Club')]; o.append(((s.cv @ c[:3, :3].T + c[:3, 3]) * .001, s.cf, '~ClubW'))
        return o
NEW = Model(P / 'export/mm6_mer1.glb', P / 'export/mm6_mer1_club_astra.glb', P / 'work/mesh.json'); ST = P / 'work' / os.environ.get('OLDSTATE', 'stopA_state'); SG = ST / 'export' if (ST / 'export').exists() else ST; OLD = Model(SG / 'mm6_mer1.glb', SG / 'mm6_mer1_club_astra.glb', ST / 'mesh.json')
def jpg(n, t, a, **k): Image.fromarray(a).save(FX / f'F{n}_{t}.jpg', quality=84); print(FX / f'F{n}_{t}.jpg', a.shape[:2], flush=True)
def shots(A, items, h=1000, ao=8):
    r = []
    for role, i, d, c, w in items: m = A.M(role)[i]; r.append(small(view(A.ms(m), d, center=c if not callable(c) else c(A, m), wide=w, h=h, ao=ao)))
    return hcat(r)
def pair(n, items, h=1000): jpg(n, 'before', shots(OLD, items, h)); jpg(n, 'after', shots(NEW, items, h))
at = lambda k, o=(0, 0, 0): (lambda A, m: m[A.ids.index('B_' + k), :3, 3] * .001 + np.array(o))
if 'figure' in WHAT:
    m = NEW.M('Standing')[0]; save(hcat([small(view(NEW.ms(m), d, box=(-.56, .56, -.02, 1.78), h=2000, ao=9)) for d in ((0, -1, 0), (-.7, -.72, 0), (-1, 0, 0), (-.7, .72, 0), (0, 1, 0))]), O / 'figure_five_views_game_mesh.png')
if 'belt' in WHAT: save(shots(NEW, [('Standing', 0, (-.45, -1, .12), (-.10, -.12, .87), .56), ('Standing', 0, (-1, -.12, .08), (-.2, -.05, .87), .56), ('Standing', 0, (.8, -.8, .1), (.1, -.1, .9), .56), ('Standing', 0, (-.5, 1, .1), (-.1, .05, .90), .56)], 1300, 9), O / 'belt_purse_loop_posed.png')
if 'f36' in WHAT: pair(36, [('Attack', 18, (-.57, -.82, 0), (0, -.2, .40), .5), ('Hit', 10, (-.57, -.82, 0), (0, -.2, .40), .5)])
if 'fixes' in WHAT:
    pair(22, [('Standing', 0, d, (0, -.02, 1.55), .44) for d in ((0, -1, .02), (-1, 0, .02), (0, 1, .02))])
    pair(24, [('Standing', 0, (-.9, -.5, .05), at('R_Hand', (0, 0, -.07)), .26), ('Standing', 0, (.3, -1, .05), at('L_Hand', (0, 0, -.07)), .26), ('Attack', 17, (.9, .3, .3), at('R_Hand', (0, 0, 0)), .30)])
    pair(25, [('Standing', 0, (-1, -.35, .1), (-.2, 0, .9), .42), ('Standing', 0, (-.55, .85, .1), (-.2, 0, .9), .42)]); pair(26, [('Standing', 0, (-.45, -1, .12), (-.17, -.16, .84), .36), ('Standing', 0, (-1, -.1, .1), (-.17, -.16, .84), .36)])
    pair(27, [('Attack', 18, (0, 1.1, 1.25), at('Neck'), .40), ('Dead', 0, (0, .2, 1), at('Neck'), .40)]); pair(28, [('Standing', 0, (-.7, -.72, .05), (0, -.03, .95), 1.25), ('Standing', 0, (0, 1, .02), (0, 0, .95), 1.25)])
    pair(29, [('Standing', 0, (-1, 0, 0), (-.28, 0, .64), .60)]); pair(30, [('Standing', 0, (-.9, .45, .02), (0, 0, 1.6), .30), ('Standing', 0, (0, 1, .02), (0, 0, 1.6), .30)]); pair(31, [('Standing', 0, (0, -1, 0), (.35, 0, 1.1), .60)])
    pair(32, [('Death', 14, (-.8, -.6, .1), at('Pelvis', (-.1, 0, -.15)), .8), ('Jog', 13, (-.8, -.6, .1), at('Pelvis', (-.1, 0, -.15)), .8)]); pair(33, [('Walk2', 3, (-.9, -.45, .1), at('Pelvis', (-.1, -.12, -.08)), .5), ('Hit', 10, (-.9, -.45, .1), at('Pelvis', (-.1, -.12, -.08)), .5)]); pair(36, [('Attack', 18, (-.57, -.82, 0), (0, -.2, .42), .6)])
    pair(37, [('Attack', 30, d, at('L_Hand', (0, 0, -.03)), .26) for d in ((0, -1, .1), (-.9, .3, .1))] + [('Hit', 12, (-1, -.3, .1), at('L_Hand', (0, 0, .03)), .26)]); pair(38, [('Standing', 0, (-1, 0, 0), (0, -.02, .87), 1.84)], 1400)
if 'fixb' in WHAT:                                        # OLDSTATE=stopA2_state: the corrections after stop A2
    pair(39, [('Attack', 11, (-.55, .75, .38), at('Pelvis', (0, .05, .05)), .62), ('Attack', 9, (.55, .75, .38), at('Pelvis', (0, .05, .05)), .62), ('Death', 15, (-.55, .75, .38), at('Pelvis', (0, .05, .05)), .62)])
    pair(41, [('Standing', 0, d, (0, -.02, 1.55), .42) for d in ((-1, 0, 0), (-.8, -.6, 0))]); pair(42, [('Standing', 0, (-1, 0, 0), (-.13, -.05, .20), .5), ('Standing', 0, (-1, 0, 0), (0, .05, 1.0), .7)])
    pair(43, [('Dead', 0, (-.35, -.3, -.9), at('R_Hand'), .40), ('Dead', 0, (0, .1, -1), at('BeltEnd'), .40)]); pair(44, [('Standing', 0, (-1, 0, 0), (0, -.02, .55), 1.15)])
    pair(46, [('Death', 14, (.6, -.8, .1), at('Pelvis', (0, 0, -.25)), .95), ('Death', 18, (1, .1, .1), at('Pelvis', (0, .1, -.25)), .95)])
print('posed done')
if 'fixc' in WHAT:                                        # OLDSTATE=stopB_state: the final review, round 1, shape and motion. The hit frame is 17 before and after
    PV = lambda o=(0, 0, 0): at('Pelvis', o); FR, SD, BK = (0, -1, .05), (-1, 0, .05), (0, 1, .05); only = [int(x[1:]) for x in WHAT if x[0] == 'n' and x[1:].isdigit()]
    def p_(n, items, h=900):
        if not only or n in only: pair(n, items, h)
    p_(54, [('Standing', 0, dd, (0, -.02, 1.40), .52) for dd in ((0, -1, .12), (-.7, -.72, .12), (0, 1, .12))]); p_(55, [('Dead', 0, (0, .5, 1), at('Neck'), .50), ('Dead', 0, (-.9, .1, .5), at('Neck'), .50)])
    p_(56, [('Standing', 0, dd, (0, -.03, 1.56), .36) for dd in ((0, -1, .02), (-1, 0, .02))]); p_(57, [('Standing', 0, (-.9, -.5, .05), at('R_Hand', (0, 0, -.07)), .30), ('Standing', 0, (.3, -1, .05), at('L_Hand', (0, 0, -.07)), .30), ('Attack', 17, (-1, -.2, .2), at('R_Finger10'), .30)])
    p_(58, [('Hit', f, dd, at('L_Hand'), .34) for f, dd in ((6, (.3, -1, .5)), (8, (.3, -1, .5)), (8, (1, -.2, .3)))]); p_(59, [('Standing', 0, dd, (0, .02, 1.62), .32) for dd in ((-1, .15, .02), (-.7, .72, .02), (0, 1, .02))])
    p_(60, [('Dead', 0, (-.6, .3, 1), at('R_UpperArm'), .55), ('Dead', 0, (.6, .3, 1), at('L_UpperArm'), .55), ('Attack', 14, (-.9, -.5, -.1), at('R_UpperArm'), .55), ('Hit', 8, (-.9, -.6, -.1), at('R_UpperArm'), .55)]); p_(61, [('Standing', 0, (-1, 0, 0), (-.25, 0, .68), .62)]); p_(62, [('Standing', 0, dd, (0, 0, 1.68), .34) for dd in ((-1, 0, 0), (0, 1, 0))])
    p_(63, [('Standing', 0, dd, (0, 0, .24), .62) for dd in ((0, -1, .04), (-1, 0, .04), (0, 1, .04))]); p_(64, [('Attack', 10, (-.3, -1, .3), at('L_Forearm'), .40), ('Hit', 8, (0, -1, .2), at('R_Forearm'), .40)])
    p_(65, [('Attack', f, FR, (0, -.2, 1.0), 2.0) for f in (17, 19, 21, 24, 28, 33)], 700); p_(66, [('Attack', f, SD, (0, -.2, .95), 2.0) for f in (14, 17, 20, 24)], 700); p_(67, [('Attack', 18, SD, (0, -.05, .55), 1.2), ('Attack', 18, BK, (0, -.05, .55), 1.2), ('Hit', 9, SD, (0, .02, .55), 1.2)])
    p_(68, [('Attack', f, (-1, -.25, .1), at('R_Hand', (0, 0, 0)), .40) for f in (2, 3, 5, 38)]); p_(69, [('Death', f, (-1, .1, .15), (0, 0, .45), 1.6) for f in (12, 20, 28, 32, 40)], 700); p_(70, [('Death', f, (.25, 1, .35), PV((0, .1, -.15)), 1.3) for f in (18, 22, 28, 60)], 800); p_(71, [('Death', 60, (0, .6, 1), (0, .33, .18), .40)])
    p_(72, [('Hit', 8, (-1, .3, .1), at('Spine1'), .75), ('Attack', 12, (-.3, 1, .1), at('Spine1'), .75)]); p_(73, [('Attack', 17, dd, at('R_Hand'), .30) for dd in ((-.8, -1, .1), (1, -.4, .1), (0, -.2, 1))]); p_(74, [('Dead', 0, (.9, -.8, 0), at('Neck'), .32)])
if 'fixd' in WHAT:                                        # OLDSTATE=stopC1_state: the six corrections of STOP C1
    only = [int(x[1:]) for x in WHAT if x[0] == 'n' and x[1:].isdigit()]; p_ = lambda n, items, h=900: pair(n, items, h) if not only or n in only else None; SD = (-1, 0, .05)
    p_(75, [('Attack', 14, SD, (0, -.05, .55), 1.2), ('Attack', 21, SD, (0, -.05, .55), 1.2), ('Hit', 9, SD, (0, .02, .55), 1.2), ('Jog', 8, SD, (0, 0, .55), 1.2)]); p_(76, [('Attack', 19, (1, -.6, .2), at('L_Forearm'), .30), ('Attack', 23, (1, -.6, .2), at('L_Forearm'), .30), ('Attack', 19, (.2, -1, .3), at('L_Forearm'), .30), ('Attack', 23, (.2, -1, .3), at('L_Forearm'), .30)])
    p_(77, [('Dead', 0, (-1, .1, .5), (0, -.2, .15), 1.6), ('Dead', 0, (-1, -.3, .1), at('R_UpperArm'), .55), ('Dead', 0, (-.6, .3, 1), at('R_UpperArm'), .55)]); p_(78, [('Dead', 0, (.2, -1, .5), at('Neck'), .40), ('Dead', 0, (0, -.6, 1), at('Neck'), .40), ('Dead', 0, (.9, -.7, .4), at('Neck'), .40), ('Dead', 0, (0, .2, 1), at('Neck'), .40)])
    p_(79, [('Death', 18, (-1, .3, .2), (0, 0, .35), 1.3), ('Dead', 0, (-1, .1, .3), at('R_Calf'), .8), ('Jog', 15, SD, (0, 0, .45), .9)]); p_(80, [('Standing', 0, (-.5, -.6, -.7), at('R_Hand'), .30), ('Attack', 17, (-.8, -1, -.2), at('R_Hand'), .30), ('Hit', 8, (-.2, -1, .2), at('L_Hand'), .30)])
