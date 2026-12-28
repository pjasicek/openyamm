"""Pictures of stop C1 (final review, round 1, shape and motion in grey): c1boards.py [attack corpse death]. Writes review/claude/stopC1/."""
import os, sys; W_ = sys.argv[1:]; os.environ['CULL'] = '1'; os.environ['OLDSTATE'] = 'stopB_state'; sys.argv = ['x']
from posedpics import *
OUT = P / 'review/claude/stopC1'; COLS = (42 / 255, 120 / 255, 214 / 255)
def lab_(a, t): im = Image.fromarray(a); ImageDraw.Draw(im).text((8, 6), t, fill='white', font=font(17)); return np.asarray(im)
def sp(A, role):
    M = A.M(role); k = [A.ids.index('B_' + b) for b in ('R_Hand', 'R_Finger10')]; c = M[:, A.ids.index('B_Club' if 'B_Club' in A.ids else 'Club')]; kn = c[:, :3, 3] + c[:, :3, 2] * 380; q = M[:, k[1], :3, 3]; f = lambda x: np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1) * .030]; return f(q), f(kn)
if 'attack' in W_:
    N = Image.open(P / 'review/lead_native/attack.png').convert('RGB'); s = 700 / N.height; N = N.resize((round(N.width * s), 700)); w6 = N.width / 6; M = NEW.M('Attack'); row = []
    for i, f in enumerate((1, 6, 14, 16, 21, 33)):
        a = np.asarray(N.crop((round(i * w6), 0, round((i + 1) * w6), 700))); b = small(view(NEW.ms(M[f]), (0, -1, .04), box=(-.95, .95, -.05, 1.95), h=1400, ao=8)); row.append(vcat([a, lab_(b, f'frame {f}' + ('  (hit is 17)' if f == 16 else ''))]))
    save(hcat(row), OUT / 'attack_beside_sprite.png')
    save(vcat([hcat([lab_(small(view(NEW.ms(M[f]), d, center=(0, -.2, .95), wide=2.0, h=700, ao=6)), f'{f}' + ('  HIT' if f == 17 else '')) for f in r]) for d in ((0, -1, .05), (-1, 0, .05)) for r in (range(8, 20, 2), (17, 18, 19, 20, 21, 22), (24, 26, 28, 31, 34, 37))]), OUT / 'attack_frames_front_and_side.png')
    (oh, ok), (nh, nk) = sp(OLD, 'Attack'), sp(NEW, 'Attack'); w_, h_ = 1000, 520; fg = Image.new('RGB', (2 * w_, h_), 'white'); D_ = ImageDraw.Draw(fg)
    for a, (o, n, t) in enumerate(((oh, nh, 'hand (knuckles)'), (ok, nk, 'head of the club'))):
        x0, y0, pw, ph = a * w_ + 70, 60, w_ - 100, h_ - 120; top_ = np.ceil(max(o.max(), n.max()) / 2) * 2; px = lambda i, v: (x0 + i / 44 * pw, y0 + ph - v / top_ * ph); D_.text((x0, 14), f'Attack: speed of the {t}, m/s', fill='#222', font=font(22))
        for v in range(0, int(top_) + 1, 2): D_.line([px(0, v), px(44, v)], fill='#dddddd'); D_.text((x0 - 34, px(0, v)[1] - 9), str(v), fill='#555', font=font(16))
        for f in range(0, 45, 4): D_.text((px(f, 0)[0] - 8, y0 + ph + 8), str(f), fill='#555', font=font(16))
        D_.line([px(17, 0), px(17, top_)], fill='#444444'); D_.text((px(17, top_)[0] + 6, y0), 'hit', fill='#444', font=font(16)); D_.line([px(i, v) for i, v in enumerate(o)], fill='#8a8f98', width=3); D_.line([px(i, v) for i, v in enumerate(n)], fill='#2a78d6', width=4)
        D_.text((x0 + pw - 230, y0 + 4), 'grey: before (stop B)', fill='#8a8f98', font=font(17)); D_.text((x0 + pw - 230, y0 + 26), 'blue: now', fill='#2a78d6', font=font(17)); D_.text((x0 + pw / 2 - 90, h_ - 26), 'frame, 30 per second', fill='#555', font=font(16))
    fg.save(OUT / 'attack_speed.png')
    t = ['frame, hand m/s before, now, share of the frame before kept (now), club head m/s before, now'] + [f'{i:2d}  {oh[i]:5.1f} {nh[i]:5.1f}  {nh[i] / max(nh[i-1], .01):4.2f}   {ok[i]:5.1f} {nk[i]:5.1f}' for i in range(1, 45)]; (OUT / 'attack_speed.txt').write_text('\n'.join(t)); print('\n'.join(t[8:32]))
if 'corpse' in W_:
    m = NEW.M('Dead')[0]; at_ = lambda k: m[NEW.ids.index('B_' + k), :3, 3] * .001; J = [((-1, .1, .5), (0, -.2, .15), 2.1), ((1, .1, .5), (0, -.2, .15), 2.1), ((0, .5, 1), (0, -.2, .15), 2.1), ((.3, 1, .4), (0, 0, .15), 1.5)] + [((-.6, .3, 1), at_('R_UpperArm'), .5), ((-1, -.3, .1), at_('R_UpperArm'), .5), ((.6, .3, 1), at_('L_UpperArm'), .5), ((1, -.3, .1), at_('L_UpperArm'), .5)]
    a = [small(view(NEW.ms(m), d, center=c, wide=w, h=1100, ao=9)) for d, c, w in J]; save(vcat([hcat(a[:4]), hcat(a[4:])]), OUT / 'corpse_and_armholes.png')
if 'death' in W_:
    M = NEW.M('Death'); save(vcat([hcat([lab_(small(view(NEW.ms(M[f]), d, center=(0, -.02, .50 if f < 24 else .35), wide=1.75, h=800, ao=6)), f'{f}') for f in r]) for d in ((.3, 1, .3), (-1, .1, .12)) for r in ((8, 12, 15, 18, 21), (25, 28, 32, 36, 60))]), OUT / 'death_behind_and_side.png')
if 'hands' in W_:
    m = NEW.M('Standing')[0]; h_ = NEW.M('Hit'); r = []
    for b, x in (('R', -1), ('L', 1)): r.append(hcat([lab_(small(view(NEW.ms(m), d, center=m[NEW.ids.index(f'B_{b}_Hand'), :3, 3] * .001 + [0, 0, -.06], wide=.30, h=1000, ao=8)), f'Standing {b}') for d in ((x, -.4, .05), (.2, -1, .05), (-x, -.5, .15))]))
    r.append(hcat([lab_(small(view(NEW.ms(h_[f]), d, center=h_[f][NEW.ids.index(f'B_{b}_Hand'), :3, 3] * .001, wide=.36, h=1000, ao=8)), f'Hit {f} {b}') for f, b, d in ((6, 'L', (.3, -1, .5)), (8, 'L', (1, -.2, .3)), (8, 'R', (-.3, -1, .4)))])); save(vcat(r), OUT / 'hands_and_wrists.png')
