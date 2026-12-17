"""Reads the Standard headless pet fights (validation/make_standard_fights.py) and compares them with the harness's
Standard table (standard_table.py's output for the same builds).

    python3 standard_fights.py <table out.jsonl> <log> [<log> ...]

Per run: the pets called (record: row, HP, blow, armour), the group's HP over time, the seconds until it is dead (or
what was left after the run), the pets' damage a second in the game (the group's HP lost over the seconds it took)
against the table's (the blow, its hit chance and recovery), and the pets' HP lost and deaths."""
import json, re, sys

table = {r['id']: r for r in (json.loads(line) for line in open(sys.argv[1]))}
for log in sys.argv[2:]:
    name = re.search(r'std_(summoner_\d+)_(\w+)\.log', log)
    case, kind = name.group(1), name.group(2)
    pets, totals, pet_hp = [], [], []
    start = None
    for line in open(log, errors='replace'):
        if line.startswith('PETS step='):
            pets = re.findall(r'\[member \d+ monster (\d+) hp (\d+)/(\d+) damage (\d+) ac (\d+)', line)
            pet_hp.append([int(v) for v in re.findall(r'body \d+ at \d+ \(-?\d+ deg\) hp (-?\d+)', line)])
            totals.append(0)
        m = re.match(r'\s+#\d+ .+? \((\d+)\) at .*?, (\d+) away, hp (-?\d+)', line)
        if m and totals and int(m.group(2)) < 3000:
            totals[-1] += max(0, int(m.group(3)))
    fight = totals[1:]
    full = max(fight) if fight else 0
    dead_at = next((i + 1 for i, v in enumerate(fight) if v == 0), None)
    seconds = dead_at or len(fight)
    rate = (full - (fight[seconds - 1] if fight else 0))/max(1, seconds)
    r = table[case]
    pair = r['mastery'] >= 4
    keys = (['beast_pair', 'fiend_pair'] if pair else [kind if kind in ('beast', 'fiend') else 'beast'])
    model = sum(r[k][4] for k in keys if r.get(k))
    lowest = [min((p[i] for p in pet_hp[1:] if i < len(p)), default=None) for i in range(len(pets))]
    print(f"{case} {kind}: pets {[(int(p[0]), int(p[2]), int(p[3]), int(p[4])) for p in pets]}; group {full} HP; "
          f"{'dead after ' + str(dead_at) + ' s' if dead_at else 'alive after ' + str(seconds) + ' s, ' + str(fight[-1]) + ' left'}; "
          f"pets {rate:.1f}/s in the game (the walk in included), table {model:.1f}/s; pets' lowest HP {lowest}")
