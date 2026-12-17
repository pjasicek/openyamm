"""r5 edit 2 to anim_spider.py: Death's leg flail damped (DEATH_DAMP, 0..1): each leg bone's rotation away from rest
is blended toward the thorax's, so the legs roll with the body in their clean rest spread instead of the MM6
spider's crossing flail (our legs are three times longer); corpse_fold then curls them. Dead uses the same damping."""
from pathlib import Path

F = Path(__file__).resolve().parent / 'anim_spider.py'
s = F.read_text()
rep = [
    ("def transfer_pose(act, t, plant=True, amp=1.0):\n",
     "DEATH_DAMP = float(os.environ.get('DEATH_DAMP', '0.6'))\n\n\n"
     "def transfer_pose(act, t, plant=True, amp=1.0, damp=0.0):\n"),
    ("        d = q_src @ SRC_REST_ROT[name].inverted()\n",
     "        d = q_src @ SRC_REST_ROT[name].inverted()\n"
     "        if name == 'Thorax':\n"
     "            d_body = d.copy()\n"
     "        elif damp and name.split('_')[0] in ('Femur', 'Tibia', 'Tarsus'):\n"
     "            if d_body.dot(d) < 0:\n"
     "                d = -d\n"
     "            d = d.slerp(d_body, damp)\n"),
    ("        transfer_pose(act, t, plant=(mode != \"death\" or t < 0.3 * sec), amp=AMP.get(name, 1.0))\n",
     "        transfer_pose(act, t, plant=(mode != \"death\" or t < 0.3 * sec), amp=AMP.get(name, 1.0),\n"
     "                      damp=DEATH_DAMP * ss(t / (0.3 * sec)) if mode == \"death\" else 0.0)\n"),
    ("transfer_pose(SRC_ACTIONS['Death'], 1.0, plant=False)",
     "transfer_pose(SRC_ACTIONS['Death'], 1.0, plant=False, damp=DEATH_DAMP)"),
]
for old, new in rep:
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
F.write_text(s)
print('EDITED', len(rep))
