#!/usr/bin/env python3
"""In-game check tour for remake_a (after xeen_tiers_claude/make_tour.py): each group of monster ids is spawned in a
row about 500 units ahead of the party in XD-21 (party at -2560 320 0 facing +Y, entry text closed with Escape),
captured frozen (<name>), then live after `--live` seconds (<name>_live, clips and spells playing), then killed.
`friendly` after an id (11213f) spawns it friendly so a caster stays in view (no spells then).

    make_tour_a.py <out tour.yml> <capture dir> [--live 2.5] [--y 820] <name>=<id>,<id>,... ...

Run: tools/run_game.sh --isolated <name> --binary build-xeen/game/openyamm --world xeen --map xeen_xd21.blv
--position -2560 320 0 --yaw-radians 1.5708 --pitch-degrees -8 --set debug.actor_models=true
--set debug.immortal=true --set debug.menu_input_tour_path=<tour> --warmup 3 --seconds <n>"""
import sys

args = sys.argv[1:]
out, capture_dir = args[0], args[1]
live = 2.5
y0 = 820
rest = args[2:]
if '--live' in rest:
    i = rest.index('--live'); live = float(rest[i + 1]); del rest[i:i + 2]
if '--y' in rest:
    i = rest.index('--y'); y0 = int(rest[i + 1]); del rest[i:i + 2]
lines = [f'output_dir: {capture_dir}', 'exit: true', 'steps:', '- expect: gameplay', '- wait: 0.5',
         '- key: Escape', '- wait: 0.5', '- console: render freeze on']
for group in rest:
    name, ids = group.split('=')
    ids = ids.split(',')
    spacing = 480 / max(len(ids) - 1, 1) if len(ids) > 1 else 0
    x0 = -2560 - spacing * (len(ids) - 1) / 2
    for i, monster in enumerate(ids):
        y = y0 + 40 if i % 2 else y0
        friendly = monster.endswith('f')
        lines.append(f'- console: actor spawn {monster.rstrip("f")} 1 {round(x0 + i * spacing)} {y} 0'
                     + (' friendly' if friendly else ''))
    lines += ['- wait: 0.4', f'- capture: {name}', '- console: render freeze off', f'- wait: {live}',
              f'- capture: {name}_live', '- console: actor kill 3000', '- wait: 2.5', '- console: render freeze on']
lines += ['- console: render freeze off', '- wait: 0.3']
open(out, 'w').write('\n'.join(lines) + '\n')
print('WROTE', out, len(rest), 'groups')
