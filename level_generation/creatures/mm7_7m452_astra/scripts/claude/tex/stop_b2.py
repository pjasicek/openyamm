"""stop_b2.py: after STOP B: front beside native and beside the state of STOP B, bracer close-up. -> review/claude/stop_b2/"""
import sys; sys.argv = [sys.argv[0], 'none']
from stop_b import *
O2 = P / 'review/claude/stop_b2'; O2.mkdir(exist_ok=True); old = Fig(P / 'work/stop_b_state/ready/mm7_7m452.glb', P / 'work/stop_b_state/ready/mm7_7m452_billhook_astra.glb', 'Sword')
q = Image.new('RGB', (620, 960), (74, 80, 88)); s = native(497, 0, 846); on(q, s, 310 - s.width / 2, 62); w = lambda g, n: lab(g.view(az=0, el=4, at=[0, 0, .98], size=2.12, w=620, h=960, look=L8, ss=2), n)
grid([[w(old, 'STOP B'), w(f, 'now'), lab(q, 'native')]], O2 / 'front_beside_sprite.png')
up = lambda i: f.G[f.nm.index(i)][:3, 3] @ C; f.tris('Standing', 0); L, R = up('B_L_Hand'), up('B_R_Hand'); s = native(497, 0, 1500); x = s.crop((int(s.width * .60), int(s.height * .32), s.width, int(s.height * .32) + int(s.width * .40))).resize((800, 800), Image.LANCZOS); n = Image.new('RGB', (800, 800), (74, 80, 88)); n.paste(x, (0, 0), x)
grid([[lab(f.view(az=a, el=e, at=c, size=.30, w=800, h=800, look=L8), t) for a, e, c, t in ((10, 5, L + [.02, 0, .04], 'his left, front'), (70, 10, L + [0, 0, .04], 'his left, side'))], [lab(f.view(az=-50, el=8, at=R + [0, 0, .03], size=.30, w=800, h=800, look=L8), 'his right'), lab(n, 'native')]], O2 / 'bracer_close_up.png')
