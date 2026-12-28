"""Last round: boards_b3.py jobs -> work/tmp/b3.json (candidate) and b3old.json (the candidate the reviewers saw, work/tmp/old_ready) for close.sh; boards_b3.py join -> review/claude/final/*.png and review/claude/fixes/F47..F49"""
import json, sys
from pathlib import Path
P = Path(__file__).resolve().parents[2]; T = P / 'work/tmp'; O = P / 'review/claude/final'; X = P / 'review/claude/fixes'; O.mkdir(exist_ok=True); RUN = (.0333, .05, .0667, .0833)
AZ = (0, -45, -90, -135, 180)
def jobs(d, k):
    b = dict(glb=str(d / 'mm8_m632.glb'), attach=[[str(d / 'mm8_m632_crossbow_astra.glb'), 'Crossbow']]); o = lambda n: str(T / f'{k}_{n}.png')
    r = [dict(b, clip='Standing', t=0, shots=([[o(f'body{i}'), [0, 0, .70], az, 0, 1.6, 0, 1000] for i, az in enumerate(AZ)] + [[o('head0'), [0, -.06, 1.17], 0, 4, .50, 1.2, 900], [o('head1'), [0, -.06, 1.17], 60, 4, .55, 1.2, 900], [o('fist'), 'B_L_Finger20', 0, 5, .30, 1., 640]] if k == 'b3' else []) + [[o('spike'), [.25, 0, 1.0], 0, 3, .55, 1.5, 640]]),
         dict(b, clip='Attack', t=.75, shots=[[o('sh0'), 'B_R_UpperArm', -100, 10, .55, 1.4, 640], [o('sh1'), 'B_L_UpperArm', 75, -25, .55, 1.4, 640]] + ([[o('hold'), 'B_L_Finger20', 40, 12, .45, 1.2, 640]] if k == 'b3' else []))]
    return r + [dict(b, clip='Running', t=t, shots=[[o(f'run{i}'), 'B_Spine2', 60, 5, .95, 0, 560]]) for i, t in enumerate(RUN)]
if sys.argv[1] == 'jobs': json.dump(jobs(P / 'work/ready_b3', 'b3'), open(T / 'b3.json', 'w')); json.dump(jobs(T / 'old_ready', 'b3o'), open(T / 'b3old.json', 'w')); sys.exit()
src = (Path(__file__).parent / 'boards_b2.py').read_text(); a = src.index('import native'); b = src.index("board('face_front_1m.png'"); from PIL import Image, ImageDraw, ImageFont; import numpy as np; sys.path[:0] = [str(P / 'scripts')]; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); exec(src[a:b].replace('d=O', 'd=O'))
board('five_views.png', [[sp(f'sa{i}', -.1, 1.5, 620) for i in range(5)], [im(f'b3_body{i}', 620) for i in range(5)]], ['native bitmap', 'candidate, same height'])
board('head.png', [[im('b3_head0', 800), im('b3_head1', 800)]], ['head, from the front and from his left'])
board('hands.png', [[im('b3_fist'), im('b3_hold')]], ['left fist at rest; the left hand under the stock, Attack 0.75 s'])
for f, n, h in (('F47_shoulders', ('sh0', 'sh1'), 560), ('F48_elbow', [f'run{i}' for i in range(4)], 460), ('F49_side_spike', ('spike',), 560)): board(f + '.png', [[im(f'b3o_{x}', h) for x in n], [im(f'b3_{x}', h) for x in n]], ['before', 'after'], X)
