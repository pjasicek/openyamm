"""Boards of the game shots for STOP B: gameboards.py <name> -> review/stopB/7*.png, 8*.png"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; n = sys.argv[1] if len(sys.argv) > 1 else 'b2'; O = P / 'review/stopB'
def board(out, rows, w, crop=None):
    h = None; cells = []
    for r in rows:
        for f in r:
            im = Image.open(G / f'{n}_{f}').convert('RGB')
            if crop: W, H = im.size; im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
            h = h or round(w * im.size[1] / im.size[0]); cells.append(im.resize((w, h), Image.LANCZOS))
    k = len(rows[0]); o = Image.new('RGB', (w * k, h * len(rows)))
    for i, c in enumerate(cells): o.paste(c, (w * (i % k), h * (i // k)))
    o.save(O / out); print(O / out)
board('7_game_lods.png', [[f'{d}/10-all.png' for d in ('near', 'near1')], [f'{d}/10-all.png' for d in ('near2', 'near3')]], 1200)
board('7b_game_lods_head.png', [[f'{d}/05-head34_b.png' for d in ('near', 'near1')], [f'{d}/05-head34_b.png' for d in ('near2', 'near3')]], 1200)
board('8_game_tiers.png', [[f'near/{a}' for a in ('01-head_a.png', '04-head_b.png', '07-head_c.png')], [f'near/{a}' for a in ('03-hands_a.png', '06-hands_b.png', '09-hands_c.png')]], 900)
board('8b_game_old_new_m406.png', [['old/10-all.png', 'near/10-all.png'], ['m406/10-all.png', 'old/05-head34_b.png']], 1200)
board('8c_far_look_attack_fight.png', [['near/12-far1.png', 'near/14-far3.png', 'near/15-far4.png'], ['look/look_01.png', 'look/look_02.png', 'look/look_04.png'], ['fight/approach_08.png', 'fight/fight_05.png', 'fight/death_02.png']], 850)
board('8d_game_attack.png', [[f'attack/clip_{i:02d}.png' for i in range(1, 6)], [f'attack/clip_{i:02d}.png' for i in range(6, 11)]], 560)
board('8e_game_death.png', [[f'death/clip_{i:02d}.png' for i in range(1, 6)], [f'death/clip_{i:02d}.png' for i in range(6, 11)]], 560)
n = 't'; board('7c_game_lod3_sides.png', [['n60/10-all.png', 'n150/10-all.png', 'n300/10-all.png'], ['d3/clip_01.png', 'd3/clip_02.png', 'd3/clip_04.png']], 850)      # LOD3 from the sides and in Death: t_n60, t_n150, t_n300 (--near --lod 3 --turn N), t_d3 (--clip Death --lod 3)
