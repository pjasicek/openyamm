"""Before / after of STOP A2 (F14 on): before = the STOP A state in work/stop_a1. Small JPEGs in review/claude/fixes."""
from view import *
from PIL import Image, ImageDraw
O = P / 'review/claude/fixes'; new, old = Model(), Model(P / 'work/stop_a1/rig.npz'); cn, co = np.load(P / 'work/cr/clips.npz'), np.load(P / 'work/stop_a1/clips.npz')
def pic(M, c, clip, f, az, el, at, size, joint=None, ps=0):
    f = min(f, len(c[clip + '|p']) - 1) if f >= 0 else len(c[clip + '|p']) - 1; v, n = M.pose(c[clip + '|R'][f], c[clip + '|p'][f], 1.); q = np.array(at, float)
    if joint: q = q + c[clip + '|p'][f][RIG.ix[joint]]
    return Image.fromarray((np.clip(M.draw(v, n, az, el, q, size, 420, 2, ('Arrow.live',), ps), 0, 1) * 255).astype('u1'))
def pair(name, shots):
    for w, M, c in (('before', old, co), ('after', new, cn)):
        r = [pic(M, c, *s) for s in shots]; o = Image.new('RGB', (sum(i.width for i in r), 420)); x = 0
        for i in r: o.paste(i, (x, 0)); x += i.width
        ImageDraw.Draw(o).text((8, 6), w, fill=(255, 255, 200)); o.save(O / f'{name}_{w}.jpg', quality=82)
    print(name)
S, h = 'Standing', (0, -.03, .075)
pair('F14_hair', [(S, 0, 0, 0, h, .33, 'B_Head', 1.), (S, 0, 45, 0, h, .33, 'B_Head', 1.), (S, 0, 90, 0, h, .33, 'B_Head', 1.), (S, 0, 180, 0, h, .33, 'B_Head', 1.), (S, 0, 0, 50, h, .33, 'B_Head', 1.)])
pair('F15_ear_jaw', [(S, 0, 0, 0, h, .27, 'B_Head', 1.), (S, 0, -40, 0, h, .27, 'B_Head', 1.), (S, 0, -90, 0, h, .27, 'B_Head', 1.)])
pair('F16_bow', [(S, 0, 0, 0, (0, 0, .87), 1.86), (S, 0, -90, 0, (0, 0, .87), 1.86), ('Walking', 8, -90, 0, (0, 0, .87), 1.86), ('Running', 5, -90, 0, (0, 0, .87), 1.86)])
pair('F17_trunk_trousers', [(S, 0, 0, 0, (0, 0, .95), .80), (S, 0, -90, 0, (0, 0, .95), .80), (S, 0, 0, 0, (0, 0, .55), .80), (S, 0, 180, 0, (0, 0, .85), .80)])
pair('F18_fur', [(S, 0, 0, 0, (0, 0, 1.32), .42), (S, 0, 180, 10, (0, 0, 1.38), .42), (S, 0, -90, 5, (0, 0, 1.36), .42)])
pair('F19_hands', [(S, 0, -90, 0, (0, 0, -.07), .24, 'B_R_Hand'), (S, 0, 0, 0, (0, 0, -.07), .24, 'B_R_Hand'), (S, 0, 90, 0, (0, 0, -.07), .24, 'B_L_Hand')])
pair('F20_corpse', [('Dead', 0, 90, 4, (0, 0, 0), 1.7, 'B_Spine1'), ('Dead', 0, 0, 80, (0, 0, 0), 1.9, 'B_Spine1'), ('Dead', 0, 90, 5, (0, 0, 0), .4, 'B_L_Hand'), ('Dead', 0, 0, 60, (0, 0, 0), .4, 'B_L_Forearm')])
pair('F21_deltoid', [(S, 0, 0, 0, (0, 0, -.08), .42, 'B_R_UpperArm'), (S, 0, 180, 0, (0, 0, -.08), .42, 'B_R_UpperArm'), (S, 0, -45, 0, (0, 0, -.08), .42, 'B_R_UpperArm')])
pair('F23_waist_skin', [('Attack', 28, -40, 10, (0, 0, .03), .36, 'B_Pelvis'), ('Attack', 38, -40, 10, (0, 0, .03), .36, 'B_Pelvis'), ('Attack', 38, -90, 0, (0, 0, .03), .36, 'B_Pelvis')])
