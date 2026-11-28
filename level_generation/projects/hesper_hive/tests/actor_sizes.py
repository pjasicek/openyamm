"""Check the authored footprints and the sizes Map Studio wrote for every placed Hesper actor."""
import csv
from pathlib import Path
import sys

import yaml


def source_materials(material):
    """Row ids whose hit material is `material` in world/source/monsters.yml (ids as build_world.py assigns them)."""
    source = Path(__file__).resolve().parents[1] / 'world/source/monsters.yml'
    families = yaml.safe_load(source.read_text())['families']
    ids = set()
    for family in families.values():
        base = family.get('hit_material')
        for letter, tier in (family.get('tiers') or {}).items():
            tier = tier or {}
            if tier.get('hit_material', base) == material:
                ids.add(tier.get('id', family['block'] + 'ABCDEFGHIJ'.index(letter)))
        for boss in family.get('bosses') or []:
            if boss.get('hit_material', base) == material:
                ids.add(boss['id'])
    return ids


def main():
    world = Path(sys.argv[1]) / 'worlds/hesper'
    with (world / 'data_tables/monster_descriptors.txt').open() as stream:
        rows = {int(r[0]): (int(r[2]), int(r[3]), r[22]) for r in csv.reader(stream, delimiter='\t') if r[0].isdigit()}
    # Skull and central trunk define the imp's cylinder. The castes and their bosses share the rig.
    # Lane KX: the tiers are sized A x0.94, B x1, C x1.08 (monsters.yml `size`).
    for first, last, values in ((10030, 10030, (108, 18, 'Flesh')), (10031, 10031, (115, 19, 'Flesh')),
                                (10032, 10032, (124, 21, 'Flesh')), (10039, 10039, (345, 57, 'Flesh')),
                                (10040, 10040, (164, 34, 'Flesh')), (10041, 10041, (175, 36, 'Flesh')),
                                (10042, 10042, (189, 39, 'Flesh')), (10049, 10049, (219, 45, 'Flesh')),
                                (10070, 10079, (260, 152, 'Flesh'))):
        for actor_id in range(first, last + 1):
            assert rows[actor_id] == values, (actor_id, rows[actor_id], values)
    # Every row of a family, tier or boss that monsters.yml gives `hit_material: MetalHollow` (the machines of both
    # maps), and no other.
    assert {k for k, row in rows.items() if row[2] == 'MetalHollow'} == source_materials('MetalHollow')
    with (world / 'data_tables/monster_data.txt').open() as stream:
        flight = {int(r[0]): r[9] for r in csv.reader(stream, delimiter='\t') if r[0].isdigit()}
    # The Cinderlings fly since DECISIONS H-107 (lane CM); the Crucible Mother and the pods walk or stand.
    assert all(flight[k] == 'N' for k in (10039, *range(10070, 10080)))
    assert all(flight[k] == 'Y' for k in (10012, 10019, *range(10030, 10033), *range(10060, 10063)))
    # hh_cinder (the old slice map) is retired since the two-map layout: no door, travel or event leads into it, so
    # it is not rebuilt for the tier sizes (lane V-Q).
    for stem in sys.argv[2:] or ('hh_d01', 'hh_d02', 'hh_d03', 'hh_d05'):
        scene = yaml.safe_load((world / 'maps' / (stem + '.scene.yml')).read_bytes())
        actors = scene['initial_state']['actors']
        assert actors, stem
        for actor in actors:
            actor_id = int(actor['monster_info_id'])
            expected = rows[actor_id][:2]
            actual = (actor['height'], actor['radius'])
            assert actual == expected, (stem, actor['actor_index'], actor_id, actual, expected)
        print(f'{stem}: {len(actors)} placed actors match their collision cylinders')
    print(f'{len(rows)} descriptor rows verified')


if __name__ == '__main__':
    main()
