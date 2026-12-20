"""Summarise clear_fights.py's CLEAR lines: per build and level, the median clear time (immortal, held) and the
mortal rounds' outcome.

    python3 -I clear_summary.py <immortal CLEAR lines> <mortal CLEAR lines>
"""
import re
import statistics
import sys

LINE = re.compile(r'CLEAR (\w+) (\d+) round=(\d+) seconds=([\d.]+) left=(\d+) .*hp (-?\d+)/(\d+)')


def read(path):
    rows = {}
    for line in open(path):
        m = LINE.search(line)
        if m:
            kind, level, _, seconds, left, hp, full = m.groups()
            rows.setdefault((kind, int(level)), []).append((float(seconds), int(left), int(hp), int(full)))
    return rows


immortal = read(sys.argv[1])
mortal = read(sys.argv[2])
KINDS = ['knight_sns', 'knight_spear', 'knight_mace', 'knight_dualsw', 'knight_2h', 'archer', 'sorcerer', 'barbarian',
         'barbarian_axe', 'jarl', 'marksman']
print('| Level | Build | Clear seconds, immortal (median; rounds) | ÷ best existing '
      '| Mortal rounds: cleared, HP left |')
print('|---|---|---|---|---|')
for level in (10, 30, 60):
    medians = {}
    for kind in KINDS:
        rounds = immortal.get((kind, level))
        if rounds:
            done = [s for s, left, _, _ in rounds if left == 0]
            medians[kind] = statistics.median(done) if len(done) > len(rounds)/2 else None
    existing = [v for k, v in medians.items() if v and k not in ('barbarian', 'barbarian_axe', 'jarl', 'marksman')]
    best = min(existing)
    for kind in KINDS:
        rounds = immortal.get((kind, level))
        if not rounds:
            continue
        times = ' '.join(f'{s:.1f}' + ('' if left == 0 else f'({left} left)') for s, left, _, _ in rounds)
        med = medians[kind]
        ratio = f'{best/med:.2f}' if med else '-'
        m = mortal.get((kind, level), [])
        outcome = ', '.join(('cleared ' + f'{100*max(0, hp)/full:.0f} %') if left == 0 else f'died ({left} left)'
                            for _, left, hp, full in m)
        print(f"| {level} | {kind}{' (best)' if med == best else ''} | {'-' if med is None else f'{med:.1f}'} "
              f"({times}) | {ratio} | {outcome} |")
