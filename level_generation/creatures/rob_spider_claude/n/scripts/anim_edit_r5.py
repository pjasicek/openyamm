"""r5 edits to anim_spider.py: (1) SWING_OUT: the rear legs (3, 4) swing on an outward arc (metres at mid-swing), so
their raised femurs and tibias pass beside the abdomen instead of through it; (2) corpse_fold turns the rear femurs
forward (DEAD_REAR_FWD degrees, about the belly axis) before folding, so they fold beside the abdomen, not into it;
(3) DEAD_SPREAD: every femur fans away from its neighbours in the fold so the tips do not cross in the roll."""
from pathlib import Path

F = Path(__file__).resolve().parent / 'anim_spider.py'
s = F.read_text()
rep = [
    ("        m = place_tip(leg, Vector((cx, y, TIP_Z[leg] + z)), curl)\n",
     "        x_out = 0.0\n"
     "        if q >= c['duty'] and leg[1] in '34':\n"
     "            x_out = SWING_OUT * math.sin(math.pi * u) * (1 if leg[0] == 'L' else -1)\n"
     "        m = place_tip(leg, Vector((cx + x_out, y, TIP_Z[leg] + z)), curl)\n"),
    ("def corpse_fold(w):\n",
     "SWING_OUT = float(os.environ.get('SWING_OUT', '0.05'))\n"
     "DEAD_REAR_FWD = float(os.environ.get('DEAD_REAR_FWD', '25'))\n"
     "DEAD_SPREAD = float(os.environ.get('DEAD_SPREAD', '0'))\n\n\n"
     "def corpse_fold(w):\n"),
    ("    for leg in LEGS:\n"
     "        for bone, deg in ((f'Femur_{leg}', FOLD), (f'Tibia_{leg}', FOLD_T)):\n",
     "    fwd = ((W @ th.matrix).to_3x3() @ (th.bone.matrix_local.to_3x3().inverted() @ -Y)).normalized()\n"
     "    for leg in LEGS:\n"
     "        femur = rig.pose.bones[f'Femur_{leg}']\n"
     "        d = ((W @ femur.tail) - (W @ femur.head)).normalized()\n"
     "        # rear femurs forward, away from the abdomen; DEAD_SPREAD fans legs 1/4 out from 2/3 (deg)\n"
     "        turn = {'3': DEAD_REAR_FWD * 0.6, '4': DEAD_REAR_FWD}.get(leg[1], 0.0) \\\n"
     "            + {'1': DEAD_SPREAD, '2': DEAD_SPREAD * 0.3, '3': -DEAD_SPREAD * 0.3, '4': -DEAD_SPREAD}[leg[1]]\n"
     "        axis = d.cross(fwd)\n"
     "        if turn and axis.length > 1e-4:\n"
     "            P.rotate_world(rig, femur.name, axis, turn * w)\n"
     "        for bone, deg in ((f'Femur_{leg}', FOLD), (f'Tibia_{leg}', FOLD_T)):\n"),
]
for old, new in rep:
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
F.write_text(s)
print('EDITED', len(rep))
