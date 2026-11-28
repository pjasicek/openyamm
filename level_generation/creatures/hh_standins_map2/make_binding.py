#!/usr/bin/env python3
"""Map-2 stand-in bindings (lane V-D2 for the map-2 dungeons and Vharakesh; DECISIONS H-47, H-73): every map-2 monster
row of world/source/monsters.yml whose own model lanes V-C1/V-C2 have not installed yet, bound to a map-1 model already
in output/hesper_hive/root (a copy of that descriptor's binding with another scale). Without a binding a row has no
body in the game. Writes binding.yml beside this file; world/tools/build_world.py reads it as a fragment.

A descriptor another lane's fragment binds with an installed model is skipped by itself, so a creature lane's
delivery replaces its stand-in on the next run of this script (then build.py). STATUS.md lists
every stand-in."""
from pathlib import Path
import copy
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ROOT = REPO / 'output/hesper_hive/root'
ACTORS = REPO / 'level_generation/projects/hesper_hive/world/models/actors.yml'

# descriptor: (map-1 source descriptor, scale or None to keep the source's)
STANDINS = {
    # V-C2 demon body (the MM6 Demon, as hh_kreegan): Lancers, Harrowers and their bosses.
    'HH Lancer A': ('HH Kreegan B', 110), 'HH Lancer B': ('HH Kreegan B', 116), 'HH Lancer C': ('HH Kreegan B', 122),
    'HH Forgemaster': ('HH Kreegan B', 160),
    'HH Harrower A': ('HH Kreegan A', 104), 'HH Harrower B': ('HH Kreegan A', 110),
    'HH Harrower C': ('HH Kreegan A', 116), 'HH Huntmaster Vreth': ('HH Kreegan A', 135),
    # V-C2 winged body (the Overseer's): Nobles and the noble bosses.
    'HH Noble A': ('HH Kreegan C', 120), 'HH Noble B': ('HH Kreegan C', 126), 'HH Noble C': ('HH Kreegan C', 132),
    'HH Lady Ssekh': ('HH Kreegan C', 150), 'HH Lord Xith': ('HH Kreegan C', 152),
    'HH Lord Mraal': ('HH Pit Lord C', 186), 'HH Gatekeeper': ('HH Kennelmaster Vharg', 160),
    'HH Conductor': ('HH Kreegan C', 170), 'HH Hierarch': ('HH Kennelmaster Vharg', 280),
    # V-C2 machines.
    'HH Siege Turret A': ('HH Machine B', None), 'HH Lightning Turret B': ('HH Machine B', None),
    'HH Bulwark C': ('HH Machine C', 150), 'HH Great Cannon': ('HH Machine B', 150),
    'HH Capacitor Column A': ('HH Ganglion A', None), 'HH Throne Conduit B': ('HH Ganglion A', None),
    # V-C1.
    'HH Hellwyrm A': ('HH Ashkite A', None), 'HH Hellwyrm B': ('HH Ashkite B', None),
    'HH Hellwyrm C': ('HH Ashkite C', None), 'HH Cinder Matriarch': ('HH Ashkite C', 230),
    'HH Hive Queen': ('HH Brood Mother', 500), 'HH Egg Cluster B': ('HH Egg Cluster A', 140),
    # Map-2 tiers of map-1 families (V-W's "II" rows) are not listed here: as_standins() binds each to the map-1 tier
    # its family's `model: as <family> B, C, C` names (lane V-Q, KX's open question 7).
    'HH Ruin Warden': ('HH Grafted Custodian', None),
    **{f'HH Brood Heart {k}': ('HH Spawn Pod 1', None) for k in range(1, 7)},
    **{f'HH Spawn Pod {k}': ('HH Spawn Pod 1', None) for k in range(13, 21)},
}


# A II tier's own scale where the map-1 body's would not fit (the descriptor: the scale).
AS_SCALES = {'HH Hound II B': 140}


def tier_height(family, letter):
    return float((family['tiers'].get(letter) or {}).get('height') or family.get('height') or 0)


def as_standins(families):
    """{descriptor: (source descriptor, scale factor)} of the II families: `model: as <family> B, C, C` gives each
    tier, in order, the map-1 family's tier it borrows (one letter: every tier the same), so the body drawn is the
    declared tier's, as the collision and colours are. A II tier taller or shorter than the tier it borrows (Kreegan
    II C, the Brood II, every Gloamer II) scales the borrowed body by the heights' ratio, so model and collision
    agree; a `size` on the row is applied on top by build_world.py."""
    out = {}
    for family in families.values():
        model = str(family.get('model') or '')
        if not model.startswith('as '):
            continue
        source_key, _, letters = model[3:].partition(' ')
        source = families.get(source_key)
        if source is None:
            raise SystemExit(f'{family.get("picture")}: model {model!r} names no family')
        letters = [letter.strip() for letter in letters.split(',') if letter.strip()]
        tiers = list((family.get('tiers') or {}).keys())
        if len(letters) == 1:
            letters = letters * len(tiers)
        if len(letters) != len(tiers):
            raise SystemExit(f'{family.get("picture")}: model {model!r} gives {len(letters)} tiers for {len(tiers)}')
        for tier, letter in zip(tiers, letters):
            descriptor = f"{family.get('picture')} {tier}"
            ratio = tier_height(family, tier) / max(1.0, tier_height(source, letter))
            out[descriptor] = (f"{source.get('picture')} {letter}",
                               AS_SCALES.get(descriptor) or (('ratio', ratio) if abs(ratio - 1) > 0.01 else None))
    return out


def fragments():
    """{descriptor: binding row} of every other fragment."""
    out = {}
    for pattern in ('level_generation/creatures/hh_*/binding.yml', 'level_generation/props/hh_*/binding.yml'):
        for path in REPO.glob(pattern):
            if path.parent == HERE:
                continue
            data = yaml.safe_load(path.read_text()) or []
            for row in (data.get('actors', []) if isinstance(data, dict) else data):
                out[row['descriptor']] = row
    return out


def main():
    frags = fragments()
    compiled = {row['descriptor']: row for row in (yaml.safe_load(ACTORS.read_text()) or [])
                if isinstance(row, dict) and 'descriptor' in row}
    known = set()
    data = yaml.safe_load((REPO / 'level_generation/projects/hesper_hive/world/source/monsters.yml').read_text())
    for fam in (data.get('families') or {}).values():
        for letter, tier in (fam.get('tiers') or {}).items():
            # A tier may name its own descriptor (V-W's War Machine and pylon blocks: HH Siege Turret A, ...).
            known.add((tier or {}).get('descriptor') or f"{fam.get('picture')} {letter}")
        for boss in fam.get('bosses') or []:
            known.add(boss.get('descriptor') or boss.get('picture'))
    out, skipped = [], []
    for descriptor, (source, scale) in {**STANDINS, **as_standins(data.get('families') or {})}.items():
        own = frags.get(descriptor)
        if own is not None and (ROOT / own.get('model', '')).is_file():
            skipped.append(descriptor)
            continue
        if descriptor not in known and not descriptor.startswith(('HH Spawn Pod', 'HH Brood Heart')):
            continue
        base = frags.get(source) or compiled.get(source)
        if base is None or not (ROOT / base.get('model', '')).is_file():
            print(f'{descriptor}: source {source} not installed; no stand-in')
            continue
        row = copy.deepcopy(base)
        row['descriptor'] = descriptor
        if isinstance(scale, tuple):
            row['scale'] = round(float(row.get('scale', 100)) * scale[1], 2)
        elif scale is not None:
            row['scale'] = scale
        out.append({'descriptor': descriptor, **{k: v for k, v in row.items() if k != 'descriptor'}})
    header = ('# GENERATED by make_binding.py (lane V-D2 map-2 stand-ins, H-47; STATUS.md lists them). Do not edit.\n'
              '# A creature lane that installs its own model for a descriptor replaces the stand-in on the next run.\n')
    (HERE / 'binding.yml').write_text(header + yaml.safe_dump(out, sort_keys=False, width=120))
    print(f'wrote {len(out)} stand-in bindings; {len(skipped)} bound by their own lanes')


if __name__ == '__main__':
    main()
