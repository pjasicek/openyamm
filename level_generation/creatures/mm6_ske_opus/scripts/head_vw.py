"""head_vw.py: view inputs for head_view.py: installed skull with its paint, ours before, ours new"""
import numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; H = P / 'work/head'; s = np.load(H / 'src.npz'); at = np.array([0, -.093, 1.470])
u = s['tp_u'].reshape(-1, 3, 2) if len(s['tp_u']) == 3 * len(s['tp_f']) else s['tp_u'][s['tp_f']]; np.savez(H / 'v_up.npz', v=s['tp_v'] / 2 * [.168, .162, .172] + [.0003, -.093, 1.4796], f=s['tp_f'], uv=u * [1, -1] + [0, 1], at=at, scale=.187)
if not (H / 'up.png').exists(): Image.open(P.parent / 'mm6_ske_texpass_claude/meshy/head_retexture_v1/texture_urls_0_base_color.png').convert('RGB').save(H / 'up.png')
for o, d in (('v_was', 'before_head/frozen'), ('v_new', 'frozen')): q = np.load(P / f'work/{d}/geo_Head.npz'); np.savez(H / f'{o}.npz', v=q['v'], f=q['f'], uv=q['uv'], n=q['n'], at=at, scale=.187)
