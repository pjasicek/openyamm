"""The class bars' ramp (advanced_classes/RESULTS.md, "The user's second round"): seconds of fighting from an
empty bar to the first Cleave (the Barbarian's party page) or Thunder Rune (the Jarl), advfight.py's class model with
every gain the layer's class_resources.yml has now (CLASS_RESOURCES: another file), against monsters that do not die
(their HP x 1000), so the fight lasts until the cast.

    python3 -I ramp.py maw <work dir> pool_out_<dk>.jsonl     MAW: of each real group of the level the monster of
                                                              median damage, alone (a whole group kills him first)
    python3 -I ramp.py std <work dir> <std_out.jsonl>         Standard: std_table.py's three median monsters

Prints one JSON line a fight: build, stage (MAW's Lc or Standard's level), difficulty, seed, the first cast's second
and the plain swing's first full bar's (no casts spending it; null: none before he died or 1800 s), the monster's
landed hits a second on him and its mean landed hit as a per cent of his full HP.
"""
import json
import os
import sys

os.environ['CARRY'] = '0'
os.environ['START_BAR'] = '0'
os.environ['RAMP_STOP'] = '1'
MODE, WORK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BUILDS = ('barbarian', 'jarl')
HP_SCALE = 1000


def maw():
    sys.argv = [sys.argv[0], WORK, OUT]
    import advfight as af
    rf = af.rf
    for line in open(os.path.join(WORK, OUT)):
        d = json.loads(line)
        m = rf.meta.get(d['id'])
        if m is None or m.get('party') or m['build'] not in BUILDS or m['Lc'] not in (10, 50, 200):
            continue
        group = {'none': (d, dict(m, build=m['build'] + '@party'))}
        for mp in rf.FIGHTS.get(f"{m.get('tag', m['diff'])}|{m['seed']}|{m['Lc']}", []):
            # One monster of the group as it hits (realfight's damage and hits a second), the one of median damage,
            # its HP x HP_SCALE: a whole group that does not die kills him before any bar fills.
            mons = sorted((dict(hp=a[2]*HP_SCALE, dps=rf.monster_dps(a, d), hps=af.hits_per_second(a, d),
                                boss=bool(a[5])) for a in mp['actors']), key=lambda x: x['dps'])
            if not mons:
                continue
            mons = [mons[len(mons)//2]]
            r = af.class_fight(group, [], True, 'party', prebuilt=[dict(x) for x in mons])
            full = af.class_fight(dict(none=(d, dict(m, build=m['build'] + '@plain'))), [], True, 'plain',
                                  prebuilt=[dict(x) for x in mons])
            print(json.dumps(dict(build=m['build'], stage=m['Lc'], diff=m['diff'], seed=m['seed'], dead=r['dead'],
                                  first=r['first_cast'], full=full['full_at'], hits=round(mons[0]['hps'], 2),
                                  hit_percent=round(100*mons[0]['dps']/max(1e-9, mons[0]['hps'])/d['hp'], 1))))


def std():
    sys.argv = [sys.argv[0], WORK, 'pool_out_nightmare.jsonl']
    import advfight as af
    import std_table as st
    af.CARRY = 0
    rows = {json.loads(line)['id']: json.loads(line) for line in open(OUT)}
    for kind in BUILDS:
        for level in st.LEVELS:
            r = rows.get(f'{kind}_{level}')
            if r is None:
                continue
            c = st.case(kind, level)
            recovery = r.get('melee_recovery', 1.0) or 1.0
            d0 = dict(hp=1e12, regen_full=0.0, regen_half=0.0, regen_potion=0.0,
                      cp_melee=[r['melee_dps']*recovery, 0.0, recovery], my_hit_melee=1.0,
                      cp_ability={str(k): v for k, v in st.CAST_RECOVERY.items()}, leech_melee=0.0,
                      pot_heal_large=0.0, bar_hp=r['hp'])
            mons = [dict(hp=r['anchor'][0]*HP_SCALE, dps=r['monster_dps'], hps=r['hit_on_me']*0.6, boss=False)
                    for _ in range(3)]
            group = {'none': (d0, dict(build=kind + '@party', skills=dict(c['skills'])))}
            result = af.class_fight(group, [], False, 'party', prebuilt=[dict(x) for x in mons], diminishing=False)
            full = af.class_fight({'none': (d0, dict(build=kind + '@plain', skills=dict(c['skills'])))}, [], False,
                                  'plain', prebuilt=[dict(x) for x in mons], diminishing=False)
            print(json.dumps(dict(build=kind, stage=level, diff='standard', seed=0, first=result['first_cast'],
                                  full=full['full_at'], hits=round(mons[0]['hps'], 2),
                                  hit_percent=round(100*mons[0]['dps']/max(1e-9, mons[0]['hps'])/r['hp'], 1))))


if __name__ == '__main__':
    maw() if MODE == 'maw' else std()
