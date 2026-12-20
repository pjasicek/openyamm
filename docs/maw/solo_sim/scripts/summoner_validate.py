"""The Summoner validation: the game's headless runs (validation/validate_summoner_*.yml) against summonerfight.py's
model of the same fight (SUMMONER_RESULTS.md, "Validation").

    python3 summoner_validate.py <log of the run> <its mapmonsters tsv> <case name>

Reads the run's log: every second the pets' records and bodies (PETS lines: HP, target) and the spawned monsters'
HP (`actor remaining`, the actors within 3000 units of the party that were not on the map before). Reports, per
second, the monsters' HP left and the pets' HP; the time to kill them all and the pets' HP lost; then the model's
expected values for the same pets and monsters (their MAW numbers from the run's own map monster table)."""
import re, sys, os, json, math

sys.argv, ARGS = sys.argv[:1] + ['-', 'none.jsonl'], sys.argv[1:]
import summonerfight as sf
import realfight as rf

log, tsv, name = ARGS
pets_hp, mons_hp, seconds = [], [], []
pet_numbers = []
current = None
first_spawned = None
for line in open(log, errors='replace'):
    if line.startswith('PETS step='):
        hps = [int(v) for v in re.findall(r'body \d+ at \d+ \(-?\d+ deg\) hp (-?\d+)', line)]
        pet_numbers = re.findall(r'\[member \d+ monster (\d+) hp (\d+)/(\d+) damage (\d+) ac (\d+)', line)
        pets_hp.append(hps)
        current = {}
        mons_hp.append(current)
    m = re.match(r'\s+#(\d+) (.+?) \((\d+)\) at .*?, (\d+) away, hp (-?\d+)', line)
    if m and current is not None and int(m.group(4)) < 3000:
        current[int(m.group(1))] = (int(m.group(3)), int(m.group(5)))
# The first report is before the spawn; the second the first second after it.
spawned = mons_hp[1:]
ids = sorted({a for s in spawned for a in s})
full = {a: max(s[a][1] for s in spawned if a in s) for a in ids}
kill_time = next((i + 1 for i, s in enumerate(spawned) if not s), None)
print(f'== {name}: game')
print('pets', pet_numbers)
print('second  monsters HP left            pets HP')
for i, (s, p) in enumerate(zip(spawned, pets_hp[1:])):
    if i < 12 or i % 5 == 0:
        print(f'{i + 1:>5}  {sum(v[1] for v in s.values()):>10}  {len(s)} left   {p}')
pet_full = [int(n[2]) for n in pet_numbers]
lost = [f - min((p[k] for p in pets_hp[1:] if k < len(p)), default=f) for k, f in enumerate(pet_full)]
print('game: kill time', kill_time, 's; pets lowest HP lost', lost)

# The model: the same monsters at the map's MAW numbers, the same pets.
rows = {}
for line in open(tsv):
    f = line.rstrip('\n').split('\t')
    if f[1] == 'oute3.odm':
        rows[int(f[4])] = dict(level=int(f[6]), hp=int(f[7]), ac=int(f[8]), dmg=float(f[9]))
actors = []
for a in ids:
    mid = spawned[0].get(a, (None,))[0] or next(s[a][0] for s in spawned if a in s)
    r = rows[mid]
    actors.append([mid, r['level'], full[a], r['dmg'], 0, 0, r['dmg'], r['dmg']])
pets = []
for mid, hp, mx, dmg, ac in pet_numbers:
    role = 'beast' if int(mid) in (85, 86, 87, 280, 281, 282, 79, 80, 81) else 'fiend'
    pets.append(sf.new_pet(0, dict(kind=role, mid=int(mid), max=int(mx), dmg=int(dmg), ac=int(ac))))
print(f'== {name}: model')
for p in pets:
    out = 0.0; took = 0.0
    for a in actors:
        x = dict(a=a, ac=sf.monster_armour(a), lv=sf.monster_row_level(a), acts=rf.monster_actions(a),
                 interval=max(rf.MON[str(a[0])]['rec'], 10)/60*1.05)
        hit = sf.armour_roll(x['ac'], p['row']['level'])
        out += sum(sh*p['dmg']/rf.resist_div(a, t) for sh, t in p['mix'])*hit/(max(p['row']['rec'], 10)/60*1.05)
        took += sum(pr*(a[3]/3)*sf.armour_roll(p['ac'], x['lv']) for pr, d, t, mi in x['acts'] if d > 0)/x['interval']
    print(f"pet {p['mid']}: monster armour {sf.monster_armour(actors[0])}, its hit chance "
          f"{sf.armour_roll(sf.monster_armour(actors[0]), p['row']['level']):.2f}; damage a second on one monster "
          f"{out/len(actors):.0f}; taken a second if all {len(actors)} fight it {took:.0f} "
          f"(their hit chance {sf.armour_roll(p['ac'], sf.monster_row_level(actors[0])):.3f})")
total = sum(full.values())
rate = sum(sum(sh*p['dmg']/rf.resist_div(actors[0], t) for sh, t in p['mix'])
           * sf.armour_roll(sf.monster_armour(actors[0]), p['row']['level'])/(max(p['row']['rec'], 10)/60*1.05)
           for p in pets)
print(f'model: monsters {total} HP, pets {rate:.0f} a second together: about {total/max(rate, 1e-9):.1f} s of '
      f'fighting (the walk to them not counted)')
