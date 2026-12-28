"""bind.py <mm8|mm7> <actors.yml in> <out>: the three gog rows of that world for the new model, as a proposal (text edit of those rows only; the input is only read): look limits, times of blow and cast, palm offsets of work/palm.json. Also writes ready/actors_rows_<world>.yml, those rows alone."""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; w, src, dst = sys.argv[1:]; assert 'assets_dev' not in dst; s = open(src).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; rows = []; o = json.loads((P / 'work/palm.json').read_text()); v = lambda k: '[' + ', '.join(f'{x:.4f}' for x in o[k]) + ']'
for i, b in enumerate(parts):
    if not re.match((r'- descriptor: Gog [ABC]\n' if w == 'mm8' else r'- descriptor: AGog [ABC]\n') + r'  model: worlds/mm8/models/mm8_m612\.glb\n', b): continue
    for a, c in ((r'l_hand: \{node: B_L_Hand, offset: \[[^]]*\]\}', f'l_hand: {{node: B_L_Hand, offset: {v("L")}}}'), (r'r_hand: \{node: B_R_Hand, offset: \[[^]]*\]\}', f'r_hand: {{node: B_R_Hand, offset: {v("R")}}}'), (r'max_yaw_degrees: \S+', 'max_yaw_degrees: 20'), (r'max_pitch_degrees: \S+', 'max_pitch_degrees: 8'), (r'attack_melee: \{impact: [0-9.]+', 'attack_melee: {impact: 0.733'), (r'attack_ranged: \{impact: [0-9.]+', 'attack_ranged: {impact: 0.733'), (r'cast: \{impact: [0-9.]+', 'cast: {impact: 0.8')):
        b, k = re.subn(a, lambda _: c, b); assert k == 1, (a, k)
    parts[i] = b; rows.append(re.split(r'(?m)^(?=#)', b)[0].rstrip() + '\n'); n += 1
assert n == 3, n; open(dst, 'w').write(''.join(parts)); (P / 'ready').mkdir(exist_ok=True); (P / f'ready/actors_rows_{w}.yml').write_text('\n'.join(rows)); print('bound', w, n)
