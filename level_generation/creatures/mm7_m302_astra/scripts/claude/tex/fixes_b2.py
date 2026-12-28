"""fixes_b2.py: the STOP B candidate beside the new one, same camera and light, for CLAUDE_FIXES.md F43 ff.; before = work/tmp/stopb_state/export"""
from stop_b import *
O = P / 'review/claude/fixes'; B_ = P / 'work/tmp/stopb_state/export'; old = Tex(B_ / 'mm7_m302_p.glb', 'm302_b1', [(B_ / 'mm7_m302_club_p.glb', 'Sword')]); light_old = Tex(B_ / 'mm7_m302_p.glb', 'm302_a3', [(B_ / 'mm7_m302_club_p.glb', 'Sword')])
s = (620, 620); w = lambda a, e, t, h: cam(a, e, t, h, 1.)
V = dict(f43_shoulder_front=(0, 5, (0, .92, 0), .75), f43_shoulder_back=(180, 5, (0, .92, 0), .75), f44_nose_front=(0, 0, (0, 1.12, .1), .30), f44_nose_side=(-90, 0, (0, 1.12, .1), .34), f46_beard=(-20, 3, (0, .92, .12), .45), f46_beard_profile=(-90, 3, (0, .92, .12), .55), f47_hand=(20, 5, (.30, .52, .05), .30), f48_boots=(-110, 8, (0, .12, 0), .42), f49_cap=(-70, 10, (0, 1.22, -.03), .40), f50_vest_back=(180, 5, (0, .88, 0), .45))
for n, c in V.items():
    if n == 'f47_hand':
        def c_(g): M = g.at('Standing', 0)['B_L_Hand']; return cam(20, 5, M[:3, 3] + M[:3, :3] @ [0, -.06, .01], .24, 1.)
    else: c_ = lambda g, c=c: w(*c)
    a, b = (light_old, cand('m302_a3')) if 'cap' in n else (old, cand())
    sheet([[label(g.shot('Standing', 0, c_(g), s), t) for g, t in ((a, 'STOP B'), (b, 'STOP B2'))]], O / f'{n}.jpg'); print(n, flush=True)
