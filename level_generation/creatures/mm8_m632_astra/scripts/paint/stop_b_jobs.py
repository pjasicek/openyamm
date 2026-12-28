"""Jobs for close.sh for the STOP B boards: stop_b_jobs.py -> work/tmp/sb.json (own model) and sb_ref.json (accepted models, same light and lens)."""
import json
from pathlib import Path
P = Path(__file__).resolve().parents[2]; C = P.parent; T = P / 'work/tmp'; g = str(P / 'work/ready_b3/mm8_m632.glb'); B = [[str(P / 'work/ready_b3/mm8_m632_crossbow_astra.glb'), 'Crossbow']]; o = lambda n: str(T / f'sb_{n}.png')
own = [dict(glb=g, attach=B, clip='Standing', t=0, shots=[[o(f'head{i}'), [0, -.06, 1.17], i * 45, 4, .66, 1., 800] for i in range(8)]
    + [[o(f'body{i}'), [0, 0, .70], az, 0, 1.6, 0, 1200] for i, az in enumerate((0, -45, -90, -135, 180))]
    + [[o(f'm_{n}'), at, az, el, .34, 1., 800] for n, at, az, el in (('skin', [.33, -.05, .83], 70, 5), ('steel', [0, -.05, 1.27], 30, 10), ('hair', [0, -.2, .98], 10, 0), ('mail', [-.02, -.2, .80], -30, 0), ('leather', [.13, -.15, .64], 25, 0), ('hide', [.27, -.05, 1.0], 40, 10), ('cloth', [.10, -.2, .47], 10, 0), ('boot', [.30, -.12, .16], 40, 10), ('bracer', [.40, -.08, .66], 50, 0), ('wood', [-.28, -.2, .42], -30, 0))])]
own += [dict(glb=g, attach=B, clip='Standing', t=0, override={'mm8_m632_basecolor': str(T / f'look_{k}.png')}, shots=[[o(f'look_{k}{i}'), [0, 0, .70], az, 6, 1.7, 3.2, 1000] for i, az in enumerate((20, 150))]) for k in 'abc']
json.dump(own, open(T / 'sb.json', 'w'))
crop = dict(dwa1=[('skin', [.32, -.05, .87], 70, 5), ('steel', [0, -.05, 1.27], 30, 10), ('hair', [0, -.2, .98], 10, 0), ('leather', [.13, -.15, .67], 25, 0), ('hide', [.2, -.05, 1.02], 40, 10), ('cloth', [.10, -.2, .50], 10, 0), ('boot', [.15, -.12, .14], 40, 10), ('bracer', [.33, -.08, .72], 50, 0)], m406=[('mail', [0, .02, 1.40], 180, 0)])      # the same crop at the same distance on accepted models (the dwarf has no mail)
R = [('dwa1', C / 'mm6_dwa1_opus/ready/mm6_dwa1.glb', .70, 1.6), ('m406', C / 'mm7_m406_reduce_claude/export/mm7_m406.glb', .92, 2.1), ('mfp', C / 'mm6_mfp_opus/ready/mm6_mfp.glb', .92, 2.1)]
json.dump([dict(glb=str(f), clip='Standing', t=0, shots=[[o(f'{n}{i}'), [0, 0, z], az, 0, s, 0, 1200] for i, az in enumerate((0, -45, -90, -135, 180))] + [[o(f'{n}_{m}'), at, az, el, .34, 1., 800] for m, at, az, el in crop.get(n, [])]) for n, f, z, s in R], open(T / 'sb_ref.json', 'w'))
