"""Before / after per fault: small JPEGs in review/claude/fixes. Before = the round-6 mesh and clips."""
from view import *
from PIL import Image, ImageDraw
O = P / 'review/claude/fixes'; new, old = Model(), Model(P / 'work/bind_c6/rig.npz', face=False); cn, co = np.load(P / 'work/cr/clips.npz'), np.load(P / 'work/bind_c6/stance.npz')
def pic(M, c, clip, f, az, el, at, size, joint=None, ps=0):
    v, n = (M.v, M.n) if clip is None else M.pose(c[clip + '|R'][f], c[clip + '|p'][f], float(c[clip + '|s'][f])); q = np.array(at, float)
    if joint: q = q + (M.pos[RIG.ix[joint]] if clip is None else c[clip + '|p'][f][RIG.ix[joint]])
    return Image.fromarray((np.clip(M.draw(v, n, az, el, q, size, 420, 2, ('Arrow.live',) if clip is None else (), ps), 0, 1) * 255).astype('u1'))
def pair(name, shots):
    for w, M, c in (('before', old, co), ('after', new, cn)):
        r = [pic(M, c, *s) for s in shots]; o = Image.new('RGB', (sum(i.width for i in r), 420)); x = 0
        for i in r: o.paste(i, (x, 0)); x += i.width
        ImageDraw.Draw(o).text((8, 6), w, fill=(255, 255, 200)); o.save(O / f'{name}_{w}.jpg', quality=82)
    print(name)
B = None
pair('F01_head', [(B, 0, 0, 0, (0, -.03, 1.615), .33, None, 1.), (B, 0, -40, 0, (0, -.03, 1.615), .33, None, 1.), (B, 0, -90, 0, (0, -.03, 1.615), .33, None, 1.)])
pair('F02_hair', [(B, 0, 180, 0, (0, -.03, 1.63), .33, None, 1.), (B, 0, 0, 45, (0, -.03, 1.63), .33, None, 1.), (B, 0, 90, 0, (0, -.03, 1.63), .33, None, 1.)])
pair('F03_bones', [(B, 0, 0, 0, (0, 0, .87), 1.86), (B, 0, -90, 0, (0, 0, .87), 1.86)])
pair('F04_shoulder_arm', [(B, 0, 0, 0, (-.05, 0, -.10), .55, 'B_R_UpperArm'), (B, 0, -90, 0, (0, 0, -.10), .55, 'B_R_UpperArm'), (B, 0, 180, 0, (.05, 0, -.10), .55, 'B_L_UpperArm')])
pair('F05_leg_foot', [(B, 0, 0, 0, (0, 0, .25), .60), (B, 0, -90, 0, (0, 0, .25), .60), (B, 0, -60, 14, (0, -.05, -.03), .30, 'B_R_Foot')])
pair('F06_torso_trims', [(B, 0, 0, 0, (0, 0, 1.25), .58), (B, 0, -45, 0, (0, 0, 1.25), .58), (B, 0, 180, 10, (0, 0, 1.38), .40)])
pair('F07_hands', [(B, 0, -90, 0, (0, 0, -.07), .24, 'B_R_Hand'), (B, 0, 0, 0, (0, 0, -.07), .24, 'B_R_Hand'), (B, 0, 60, -15, (0, 0, -.07), .24, 'B_R_Hand')])
pair('F08_edges', [(B, 0, 0, -40, (0, 0, 1.10), .45), (B, 0, 20, -50, (.2, 0, .27), .30), (B, 0, 0, 60, (0, 0, 1.42), .40)])
pair('F09_reach', [('Attack', 4, -90, 0, (0, -.1, 1.05), 2.1), ('Attack', 8, -90, 0, (0, -.1, 1.05), 2.1), ('Attack', 10, 180, 0, (0, 0, 0), .42, 'B_R_Hand'), ('Attack', 13, 180, 0, (0, 0, 0), .42, 'B_R_Hand')])
pair('F10_follow', [('Attack', f, -90, 0, (0, -.1, 1.05), 2.1) for f in (33, 35, 37, 39, 42)])
pair('F11_bow_face', [('Attack', f, 0, 11, (0, -.1, 1.25), 1.5) for f in (40, 43, 45, 47)])
pair('F12_hit', [('Hit', f, -90, 0, (0, -.05, .95), 2.1) for f in (3, 6, 9, 12)])
