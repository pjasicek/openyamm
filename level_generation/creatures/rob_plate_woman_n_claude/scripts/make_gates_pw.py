"""gates_<t>.json for claude_shared/gates/run_gates.sh, per tier, from rob_witch_claude/gates.json (EBORA bone map,
hand finger roots, posture limits) with the plate woman's palm axes (palm_axes.py) and her sword: the attachment GLB
export/<name>_sword.glb (socket Sword at the handle centre, +Y glTF = +Z here to the blade, +X glTF = the edge side,
the concave side of A's forward-curving blade), the grip surface = the handle span, the tip = the farthest blade
point, and the impact time of each attack = the frame of the tip's peak speed in the clip (EBORA-space tip path of
the runtime GLB). Cloth: [] (the skirt plates are open Meshy shells that run_gates cannot cap; scripts/skirt_gate_pw.py
is their gate). Args: <tier a|b|c> <handle half length m>"""
import json, sys
from pathlib import Path
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model

HERE = Path(__file__).resolve().parents[1]
t, half = sys.argv[1], float(sys.argv[2])
name = 'rob_plate_woman' if t == 'a' else f'rob_plate_woman_{t}'
cfg = json.loads((HERE.parent / 'rob_witch_claude/gates.json').read_text())
cfg['hands']['L']['palm_axis'] = [-0.524, -0.8463, -0.096]
cfg['hands']['R']['palm_axis'] = [-0.5259, 0.8496, -0.04]
sg = Glb(HERE / f'export/{name}_sword.glb')
P = np.concatenate([sg.accessor(p['attributes']['POSITION']) for me in sg.json['meshes'] for p in me['primitives']]).astype(float)
tip_g = P[np.argmax(P[:, 1])]  # glTF socket space, +Y to the blade
z_up = lambda v: [round(float(v[0]), 4), round(float(-v[2]), 4), round(float(v[1]), 4)]  # noqa: E731
# impact: the tip's peak speed in each attack clip
g = Glb(HERE / f'export/{name}.glb'); m = Model(g); names = [n.get('name') for n in g.json['nodes']]; ks = names.index('Sword')
impacts = {}
for clip in ('AttackMelee', 'AttackRanged'):
    ts = np.arange(0, m.clip_times(clip)[-1] + 1e-6, 1 / 48)
    tips = np.array([(m.world(m.sample(clip, float(x)))[ks] @ np.r_[tip_g, 1])[:3] for x in ts])
    sp = np.linalg.norm(np.diff(tips, axis=0), axis=1) * 48
    impacts[clip] = round(float(ts[int(np.argmax(sp)) + 1]), 4)
    print(f'IMPACT {clip} {impacts[clip]} s (tip peak speed {sp.max():.1f} m/s)')
cfg['props'] = [{
    'name': 'sword', 'file': f'export/{name}_sword.glb', 'node': 'Sword', 'kind': 'melee',
    'grip_point': [0, 0, 0], 'tip': z_up(tip_g), 'edge_axis': [1, 0, 0],
    'grip_surface': {'bounds': [[-0.03, -0.03, -half], [0.03, 0.03, half]]},
    'hands': [{'side': 'L'}], 'impacts': impacts}]
cfg['cloth'] = []
cfg['clips'] = {'rest': ['Standing', 'Fidget'], 'walk': ['Walking'], 'run': ['Running'],
                'attack': ['AttackMelee', 'AttackRanged']}
out = HERE / f'gates_{t}.json'; out.write_text(json.dumps(cfg, indent=1) + '\n')
print('GATES', out, 'tip', z_up(tip_g))
