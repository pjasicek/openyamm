"""Before / after of the five corrections after STOP A2 (F25 on): before = the STOP A2 state in work/stop_a2. Small JPEGs in review/claude/fixes."""
from view import *
from PIL import Image, ImageDraw
O = P / 'review/claude/fixes'; new, old = Model(), Model(P / 'work/stop_a2/rig.npz'); cn, co = np.load(P / 'work/cr/clips.npz'), np.load(P / 'work/stop_a2/clips.npz')
HIDE = ('Arrow.live',)
def pic(M, c, clip, f, az, el, at, size, joint=None, ps=0):
    f = min(f, len(c[clip + '|p']) - 1) if f >= 0 else len(c[clip + '|p']) - 1; v, n = M.pose(c[clip + '|R'][f], c[clip + '|p'][f], float(c[clip + '|s'][f])); q = np.array(at, float)
    if joint: q = q + c[clip + '|p'][f][RIG.ix[joint]]
    return Image.fromarray((np.clip(M.draw(v, n, az, el, q, size, 420, 2, HIDE, ps), 0, 1) * 255).astype('u1'))
def pair(name, shots):
    for w, M, c in (('before', old, co), ('after', new, cn)):
        r = [pic(M, c, *s) for s in shots]; o = Image.new('RGB', (sum(i.width for i in r), 420)); x = 0
        for i in r: o.paste(i, (x, 0)); x += i.width
        ImageDraw.Draw(o).text((8, 6), w, fill=(255, 255, 200)); o.save(O / f'{name}_{w}.jpg', quality=82)
    print(name)
S, h = 'Standing', (0, -.03, .075)
pair('F25_parting', [(S, 0, 0, 0, h, .30, 'B_Head', 1.), (S, 0, -40, 0, h, .30, 'B_Head', 1.), (S, 0, 0, 50, h, .30, 'B_Head', 1.)])
pair('F26_armpit', [(S, 0, 0, 0, (0, 0, -.03), .30, 'B_L_UpperArm'), (S, 0, 20, 0, (0, 0, -.03), .30, 'B_L_UpperArm'), ('Attack', 31, 40, 0, (0, 0, -.03), .34, 'B_L_UpperArm')])
HIDE = ()
pair('F27_arrow', [('Attack', 30, 90, 0, (0, 0, 1.25), 1.7), ('Attack', 30, 0, 90, (0, 0, 1.25), 1.7), ('Attack', 16, -90, 0, (0, 0, 1.25), 1.9)])
pair('F28_bow_hand', [('Dead', 0, 90, 5, (0, 0, 0), .30, 'B_L_Hand'), ('Dead', 0, 0, 60, (0, 0, 0), .30, 'B_L_Hand'), ('Death', 20, 60, 20, (0, 0, 0), .30, 'B_L_Hand')])
# proof for the cloth samples: every frame poke.py names, from two sides
r = []
for clip, fr, j, a in (('Attack', 4, 'B_R_UpperArm', -90), ('Attack', 7, 'B_R_UpperArm', -40), ('Attack', 13, 'B_R_UpperArm', -40), ('Attack', 32, 'B_Spine1', 0), ('Running', 5, 'B_L_UpperArm', 40), ('Running', 6, 'B_R_UpperArm', -40)):
    r.append([pic(new, cn, clip, fr, a, 0, (0, 0, 0), .42, j), pic(new, cn, clip, fr, a + 50, 15, (0, 0, 0), .42, j)])
o = Image.new('RGB', (420 * 6, 840))
for i, q in enumerate(r):
    for k, x in enumerate(q): o.paste(x, (420 * i, 420 * k))
o.save(P / 'review/claude/stop_a3/no_skin_through_cloth.png')
