"""stop_p.py <run tag>: the sheets of STOP P from the game pictures review/ingame/<tag>_a|b|f|s|w: review/stopP_*.png."""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; t = sys.argv[1]; I = lambda r, f: Image.open(P / f'review/ingame/{t}_{r}/{f}.png').convert('RGB')
def row(c, H): r = [x.resize((round(x.width * H / x.height), H), Image.LANCZOS) for x in c]; o = Image.new('RGB', (sum(x.width + 6 for x in r), H)); x0 = 0; [(o.paste(x, (sum(y.width + 6 for y in r[:i]), 0))) for i, x in enumerate(r)]; return o
def stack(rows): o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (20, 20, 20)); y = 0; [(o.paste(r, (0, sum(q.height + 6 for q in rows[:i])))) for i, r in enumerate(rows)]; return o
n = Image.open(P / 'review/inputs/stand.png').convert('RGB'); a, b = I('a', '01-close'), I('b', '01-close')
stack([n, row([a.crop((1130, 420, 1410, 900)), a.crop((700, 420, 920, 900)), b.crop((740, 420, 870, 900)), b.crop((250, 420, 420, 900)), a.crop((235, 420, 485, 900))], 880)]).save(P / 'review/stopP_native_vs_game.png')
f = [I('f', f'0{k}-face_{k}').crop((500, 420, 1100, 900)) for k in (1, 2, 3)]; stack([row(f, 700), row([I('a', '02-near').crop((560, 380, 1040, 620)), I('a', '03-mid').crop((680, 400, 920, 520))], 520)]).save(P / 'review/stopP_face.png')
row([I('s', '01-face_1').crop((590, 430, 1010, 900)), I('s', '02-face_2').crop((620, 430, 1000, 900)), I('s', '03-face_3').crop((600, 430, 1000, 900))], 1000).save(P / 'review/stopP_body_close.png')
w = [I('w', f'{k}').crop((600, 160, 1440, 700)) for k in ('approach_01', 'approach_06', 'fight_02', 'fight_05', 'fight_08', 'fight_11', 'fight_14', 'fight_17', 'fight_20')]; stack([row(w[i:i + 3], 540) for i in (0, 3, 6)]).save(P / 'review/stopP_fight.png'); print('ok')
