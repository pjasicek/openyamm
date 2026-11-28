"""Monster rows for the map-2 dungeons (lane V-D1, also usable by V-D2): the row lane V-W publishes, or a stand-in.

`row('HH Lancer B')` returns the descriptor itself once world/source/monsters.yml has it, else an existing map-1 row
of a similar body and role (STANDINS). Every stand-in returned is listed by `standins_used()`, which the generators
print, and is logged in STATUS.md. The stand-ins disappear on their own: rerun gen.py after V-W adds a family.
Bosses stand in as a non-boss tier (never another boss: kill hooks and Directives key on the boss rows).
"""
import os

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
MONSTERS = os.path.join(HERE, '..', 'world', 'source', 'monsters.yml')

# TODO(V-W): each of these goes away when lane V-W's rows land (MAP2_CREATURES.md ids).
STANDINS = {
    'HH Lancer A': 'HH Kreegan B', 'HH Lancer B': 'HH Kreegan B', 'HH Lancer C': 'HH Kreegan C',
    'HH Harrower A': 'HH Kreegan A', 'HH Harrower B': 'HH Kreegan B', 'HH Harrower C': 'HH Kreegan C',
    'HH Hellwyrm A': 'HH Ashkite A', 'HH Hellwyrm B': 'HH Ashkite B', 'HH Hellwyrm C': 'HH Ashkite C',
    'HH Cinder Matriarch': 'HH Ashkite C',
    'HH Siege Turret A': 'HH Machine B', 'HH Lightning Turret B': 'HH Machine B', 'HH Bulwark C': 'HH Machine C',
    'HH Capacitor Column A': 'HH Ganglion A',
    # The plan's D10 machine names are V-W's HH Machine II A/B/C (use those); these keys stay for old generators.
    'HH Corrupted Drone': 'HH Machine II A', 'HH Corrupted Sentinel': 'HH Machine II B',
    'HH Grafted Warden': 'HH Machine II C',
    'HH Forgemaster': 'HH Pit Lord C', 'HH Conductor': 'HH Pit Lord C', 'HH Gatekeeper': 'HH Pit Lord C',
    'HH Noble A': 'HH Kreegan C', 'HH Noble B': 'HH Kreegan C', 'HH Noble C': 'HH Kreegan C',
    # Lane V-D2 (D12-D14).
    'HH Lady Ssekh': 'HH Kreegan C', 'HH Lord Mraal': 'HH Pit Lord C', 'HH Lord Xith': 'HH Kreegan C',
    'HH Hierarch': 'HH Pit Lord C', 'HH Throne Conduit B': 'HH Ganglion A',
    'HH Hive Queen': 'HH Brood D', 'HH Egg Cluster B': 'HH Egg Cluster A',
    # Map-2 tiers of map-1 families ("II" blocks, V-W, H-72): the map-1 tier of the same letter until they land.
    **{f'HH {fam} II {t}': f'HH {fam} {t}' for fam in ('Kreegan', 'Cinderling', 'Pyre-Gog', 'Hound', 'Machine',
                                                        'Brood', 'Crawler', 'Pit Lord', 'Bile Bloat', 'Egg Cluster')
       for t in 'ABCD'},
}

_used = {}


def descriptors():
    """Every descriptor monsters.yml defines: '<picture> <letter>' per tier, a boss's own picture."""
    data = yaml.safe_load(open(MONSTERS)) or {}
    out = set()
    for fam in (data.get('families') or {}).values():
        pic = fam.get('picture')
        for letter, tier in (fam.get('tiers') or {}).items():
            # A tier may name its own descriptor (V-W's War Machine block: HH Siege Turret A, HH Bulwark C).
            out.add((tier or {}).get('descriptor') or f'{pic} {letter}')
        for boss in fam.get('bosses') or []:
            out.add(boss.get('descriptor') or boss.get('picture'))
    return out


_known = None


def row(wanted):
    global _known
    if _known is None:
        _known = descriptors()
    if wanted in _known:
        return wanted
    standin = STANDINS.get(wanted)
    if standin is None or standin not in _known:
        raise SystemExit(f'map2_rows: no row {wanted!r} and no stand-in for it')
    _used[wanted] = standin
    return standin


def standins_used():
    return dict(_used)
