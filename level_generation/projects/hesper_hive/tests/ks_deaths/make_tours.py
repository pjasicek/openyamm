#!/usr/bin/env python3
"""Lane KS: desktop input tours that kill one Hesper monster of each family on Gate Mesa and capture its death.

    python3 make_tours.py <out_dir>     writes <out_dir>/tour_a.yml and tour_b.yml (captures go to <out_dir>/<half>/)

The party stands at the Kreegfall arrival point facing north (yaw 90, open ground). The tour first kills the map's
monsters within 9,000 and moves every corpse away; then each family is summoned (friendly, immobile) at the same
spot ahead, killed with `actor damage last`, captured at OFFSETS seconds after the blow, and its corpse moved away.
The egg cluster goes last in its half (its hatchlings stay alive). run.sh runs both halves through tools/slot.sh.
"""
import math, sys
from pathlib import Path

PARTY = (-23552.0, -20480.0, 3585.0)
# (monster id, label, distance ahead)
FAMILIES = {
    'a': [(10010, 'kreegan_drudge', 520), (10011, 'kreegan_trooper', 520), (10012, 'kreegan_overseer', 560),
          (10020, 'hound', 480), (10023, 'cerberus', 520), (10030, 'cinderling', 480),
          (10040, 'pyregog', 560), (10049, 'high_pyre', 760), (10050, 'machine_drone', 520),
          (10051, 'machine_sentinel', 560), (10059, 'grafted_custodian', 620), (10060, 'ashkite', 560)],
    'b': [(10070, 'spawn_pod', 480), (10080, 'brood', 420), (10089, 'brood_mother', 560), (10090, 'crawler', 440),
          (10110, 'bile_bloat', 520), (10120, 'ganglion', 520), (10129, 'gullet_maw', 1400),
          (10130, 'gloamer', 520), (10140, 'pit_lord', 800), (10149, 'ossuary_tyrant', 900),
          (10148, 'sin_harvester', 900), (10100, 'egg_cluster', 440)],
}
OFFSETS = [0.15, 0.4, 0.7, 1.0, 1.4, 1.9, 2.5, 3.2, 4.2, 5.2]
YAW = math.pi / 2
# Every dead actor goes far behind the party (out of view), so the next family dies on clean ground.
CLEAR = ('- console: lua for i = 0, 800 do if evt.GetMapActorMonsterId(i) and evt.IsMapActorDead(i) then '
         'evt.SetMapActorPosition(i, -23552, -27000, 4000) end end')


def tour(half, out_dir):
    lines = [f'output_dir: {out_dir / half}', 'exit: true', 'steps:', '- wait: 2', '- console: qbit set 120070',
             '- console: actor kill 9000', '- wait: 6', CLEAR]
    for monster, label, distance in FAMILIES[half]:
        yaw = YAW
        x = PARTY[0] + math.cos(yaw) * distance
        y = PARTY[1] + math.sin(yaw) * distance
        lines += [f'- console: tp {PARTY[0]:.0f} {PARTY[1]:.0f} {PARTY[2]:.0f} {yaw:.4f} -6',
                  f'- console: actor spawn {monster} 1 {x:.0f} {y:.0f} {PARTY[2] + 40:.0f} friendly',
                  '- console: actor immobile last on', '- wait: 2.5', f'- capture: {label}_00_alive',
                  '- console: actor damage last 999999']
        elapsed = 0.0
        for frame, offset in enumerate(OFFSETS, 1):
            lines += [f'- wait: {offset - elapsed:.2f}', f'- capture: {label}_{frame:02d}_t{int(offset * 100):03d}']
            elapsed = offset
        lines += [CLEAR]
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for half in FAMILIES:
        (out / f'tour_{half}.yml').write_text(tour(half, out))
