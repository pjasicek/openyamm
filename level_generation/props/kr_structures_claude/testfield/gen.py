#!/usr/bin/env python3
"""Lane P's private test field (`kr_pfield.odm`, map 9397, PLAN.md 10.14; P.md section 6): lane P's structures and
decorations on a small outdoor map (side 64), for the build, capture and paint-over loop before a map lane sees
them. Never installed in the package: built into output/kore/P/testfield/ and installed only into the mount
output/kore/P/mount (build.sh), run with output/kore/bin/openyamm over output/kore/root plus that mount.

The structures go in as lane O's shells (`kore/maps/deck.py`'s hull_modules / hull_shell / hedge / rail) and come
out through lane P's hook (`hook.py`), so the field also tests the hand-over to lane O.

    python3 gen.py            writes project.yml, plan.yml, sketch.yml, atmosphere.yml here
    ./build.sh                validate, build, install into the mount; then tools/tour.sh for captures

Layout (cells, x east, y south; ground 1,024; walked square about 9.4 to 54.6):
- the west hull wall's face on x 12 (y 14 to 50, six modules, ribs every eight cells), the land behind it at the
  wall's top; the Arrival Terrace shelf at 2,816 from the wall to x 19 between y 24 and 40, its rail on x 19;
- a hedge patch at x 28 to 36, y 14 to 22 (two thin panels, a fault tag on a stake before one);
- the Cradle's rows on y 30 and 34 (x 24 to 42); fault tags on a crate; five cypresses, five broadleaves;
- the Fall's panel and snow column at (44, 44); the First Tree's crown box at (50, 16).
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / 'level_generation').is_dir())
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(REPO / 'level_generation/projects/web_world2/kore/maps'))
import hook  # noqa: E402
import deck  # noqa: E402  (lane O's shells; read only)

SIDE = 96          # stint 4: grown from 64 for wave 2's gallery (x 62 to 95)
GROUND = 1024
TERRACE = 2816
WALL_TOP = GROUND + 4096
MAP_ID = 9397
STEM = 'kr_pfield'


def gz(cell):
    """The land at a cell (the bands below), for lane P's hook (as lane O's generators give it)."""
    x, y = cell
    if x < 11:
        return WALL_TOP
    if x <= 19 and 24 <= y <= 40:
        return TERRACE
    return GROUND


def shell_top(sid):
    return GROUND + 3072 if 'lock' in sid else WALL_TOP


AQUEDUCT = (73.0, 58.0)    # wave 2: the gallery's north-facing hull line at y 58 has its aqueduct module here


class Pkg:
    """deck.py asks a package for textures by role; the hook replaces these shells anyway."""
    def texture(self, role, names):
        return 'kr_rahull' if role.startswith('hull') else ('kr_hwmoss' if 'hedge' in role else 'kr_ratrim')


def dump(name, data):
    (HERE / name).write_text(yaml.safe_dump(data, sort_keys=False, width=118))


def deco(did, name, at, turn=0, raise_=0, title=None):
    d = {'id': did, 'kind': 'decoration', 'at': [round(at[0], 3), round(at[1], 3)], 'decoration': name}
    if turn:
        d['turn'] = turn
    if raise_:
        d['raise'] = raise_
    if title:
        d['title'] = title
    return d


def shells():
    pkg = Pkg()
    out = [deck.hull_shell(m, pkg) for m in deck.hull_modules('W', 12, 14, 50, 4096, prefix='hull')]
    out.append(deck.rail('thing:terrace_rail', [(19, 24), (19, 40)], pkg))
    # A corner with the north edge (stint 2: corner posts shared, no faces in one plane).
    out.append(deck.rail('thing:terrace_rail_n', [(13.2, 24.06), (18.94, 24.06)], pkg))
    hedges = [((28, 14), (29, 14)), ((29, 14), (30, 14)), ((30, 14), (31, 14)), ((31, 14), (32, 14)),
              ((28, 16), (28, 17)), ((28, 17), (28, 18)), ((32, 16), (33, 16)), ((33, 16), (34, 16)),
              ((34, 16), (34, 17)), ((34, 17), (34, 18)), ((30, 20), (31, 20)), ((31, 20), (32, 20))]
    for k, (a, b) in enumerate(hedges):
        out.append(deck.hedge(f'thing:hedge_{k + 1}', a, b, pkg))
    out.append(deck.hedge('thing:hedge_thin_1', (32, 20), (33, 20), pkg, thin=True))
    out.append(deck.hedge('thing:hedge_thin_2', (33, 20), (34, 20), pkg, thin=True))
    out.append({'id': 'thing:lm_fall_panel', 'kind': 'building', 'at': [44, 44], 'size': [12, 12], 'height': 64})
    # Wave 1's structures (stint 3), each a shell `thing:lm_<name>` with its origin cell and turn 0 (door south).
    for sid, at in WAVE1_STRUCTURES:
        out.append({'id': sid, 'kind': 'building', 'at': list(at), 'size': [2, 2], 'height': 64, 'turn': 0})
    out += wave2_shells(pkg)
    return out


# Wave 2 gallery (stint 4): the First Tree, the spires, the Aviary's dome; a hull line at y 58 (x 64 to 88, facing
# north) whose module 70..76 is the aqueduct's; a Season Lock line at x 94 (y 50 to 94, facing west) with its gate
# house at y 69..75; wave 2's decorations on row y 90.
WAVE2_STRUCTURES = [('thing:lm_first_tree', (78, 16)), ('thing:lm_apiary_spire_1', (70, 40)),
                    ('thing:lm_apiary_spire_2', (73.5, 41.5)), ('thing:lm_apiary_spire_3', (77, 40)),
                    ('thing:lm_aviary_dome', (88, 42))]


def wave2_shells(pkg):
    out = []
    for sid, at in WAVE2_STRUCTURES:
        out.append({'id': sid, 'kind': 'building', 'at': list(at), 'size': [2, 2], 'height': 64, 'turn': 0})
    for m in deck.hull_modules('N', 58, 64, 88, 4096, prefix='hull'):
        sh = deck.hull_shell(m, pkg)
        if m['a'][0] <= AQUEDUCT[0] <= m['b'][0]:
            sh['variant'] = 'aqueduct'
        out.append(sh)
    for part, (s0, s1) in (('n', (57.5, 69)), ('s', (75, 94))):   # 11.5 cells: a module and a _c5h
        for m in deck.hull_modules('E', 94, s0, s1, 3072, prefix=f'lock_wall_{part}'):
            out.append(deck.hull_shell(m, pkg, title='The Season Lock wall'))
    gate = deck.hull_shell(deck.hull_modules('E', 94, 69, 75, 3072, prefix='lm_lock_gate')[0], pkg,
                           title='The Season Lock')
    gate['id'] = 'thing:lm_lock_gate'
    gate['effects'] = [{'text': 'The Season Lock is shut.'}]
    out.append(gate)
    return out


WAVE2_ROW = [('kr_honey_tap', 0), ('kr_sap_tap', 0), ('kr_smoker', 0), ('kr_wax_vat', 0), ('kr_comb_chest', 0),
             ('kr_coolant_coupling', 0), ('kr_valve_cover', 160), ('kr_cable_anchor', 0), ('kr_fungus_cap', 200),
             ('kr_impeller', 0)]


def wave2_gallery():
    out = [deco(f'deco:w2_{name}', name, (64.5 + 2.4 * k, 90), raise_=r) for k, (name, r) in enumerate(WAVE2_ROW)]
    out.append(deco('deco:w2_petal_storm', 'kr_petal_storm', (70, 80)))
    for k, at in enumerate(((65, 26), (67.5, 28.5), (65, 31))):
        out.append(deco(f'deco:w2_blossom_{k + 1}', 'kr_tree_blossom', at))
    for k, at in enumerate(((71, 27), (74, 31))):
        out.append(deco(f'deco:w2_willow_{k + 1}', 'kr_tree_willow', at))
    return out


# Wave 1 gallery (stint 3): every wave-1 piece, so a finished model shows on the next capture (tour.py's
# wave1_* shots). Structures north of the hedges; the Rind's big pieces east; the kit and set pieces on row y 59.
WAVE1_STRUCTURES = [('thing:lm_glasshouse_l', (20, 6.5)), ('thing:lm_glasshouse_s', (33, 6.5)),
                    ('thing:lm_halt', (40.5, 6.5)), ('thing:lm_ice_block', (44, 6.5)),
                    ('thing:lm_lift_door_frame', (47.5, 6.5))]
WAVE1_ROW = [('kr_canister', 0), ('kr_canister_stock', 0), ('kr_seed_canister', 0), ('kr_scan_emitter', 160),
             ('kr_specimen_tube', 0), ('kr_specimen_tube_broken', 0), ('kr_index_lamp', 160),
             ('kr_index_console', 0), ('kr_orchid_bank', 0), ('kr_planter_urn', 0), ('kr_planter_urn_broken', 0),
             ('kr_hanging_basket', 420), ('kr_spray_valve', 160), ('kr_signal_lamp', 0), ('kr_beacon_lamp_lit', 0),
             ('kr_door_lamp', 300), ('kr_hung_hive', 420), ('kr_hung_hive_fallen', 0)]
WAVE1_ROW_X0, WAVE1_ROW_DX, WAVE1_ROW_Y = 12.5, 1.6, 59
WAVE1_BIG = [('kr_antenna_dish', (57.5, 27.5)), ('kr_gate_ring', (54.5, 45)), ('kr_spill_arch', (59.5, 45)),
             ('kr_radiator_fin_door', (58, 57.5))]


def wave1_gallery():
    out = [deco(f'deco:w1_{name}', name, at) for name, at in WAVE1_BIG]
    for k, (name, raise_) in enumerate(WAVE1_ROW):
        out.append(deco(f'deco:w1_{name}', name, (WAVE1_ROW_X0 + WAVE1_ROW_DX * k, WAVE1_ROW_Y), raise_=raise_))
    return out



# Stint 4, W-9 (Studio's `destructible:`, oymap 19:10): every breakable structure of lane P's is made a destructible
# here, so the build shows each breaks as a model of its own (its own cog, bound to the models named after it).
BREAKS = [('_pane1', 30, 'glass', True), ('_pane2', 30, 'glass', True), ('_pane3', 30, 'glass', True),
          ('_pane4', 30, 'glass', True), ('_pane5', 30, 'glass', True), ('_pane6', 30, 'glass', True),
          ('_pane7', 30, 'glass', True), ('_pane8', 30, 'glass', True), ('_pane9', 30, 'glass', True), ('thing:hedge_thin', 120, 'wood', True), ('thing:lm_ice_block', 150, 'glass', False),
          ('_cap', 80, 'wood', False), ('thing:lm_aqueduct_pier', 400, 'stone', False)]


def breakables(things):
    for t in things:
        tid = t.get('id', '')
        for key, hp, mat, thin in BREAKS:
            if key in tid and t.get('kind') == 'model':
                t['destructible'] = {'hp': hp, 'material': mat, 'thin': thin}
                break


def structures(pkg=None):
    """The shells, for tools/overlap_check.py (its --fn default)."""
    return shells()


def decorations():
    out = []
    rows = ['kr_cradle_empty', 'kr_cradle_sapling', 'kr_cradle_young', 'kr_cradle_ripe_ironwood', 'kr_cradle_bare',
            'kr_typebed_ripe', 'kr_typebed_empty']
    for k, name in enumerate(rows):
        out.append(deco(f'deco:cradle_{k + 1}', name, (24 + 3 * k, 30), turn=0))
    for k, kind in enumerate(['skyseed', 'pearl', 'stonefruit', 'aimgrain', 'quickpod', 'clover']):
        out.append(deco(f'deco:ripe_{kind}', f'kr_cradle_ripe_{kind}', (24 + 3 * k, 34), turn=0))
    # Fault tags: one on the hull wall's face at eye height (plate middle at 160 over the plinth's foot), one on a
    # stake before the thin hedge, the 1.5x and 2x on the crate's face.
    out.append(deco('deco:tag_wall', 'kr_fault_tag', (12.03, 34), turn=-90, raise_=96))
    out.append(deco('deco:tag_hedge', 'kr_fault_tag_stake160', (33, 21.0), turn=0))
    out.append(deco('deco:tag_15', 'kr_fault_tag_15', (24.5, 25.26), turn=0, raise_=40))
    out.append(deco('deco:tag_20', 'kr_fault_tag_20', (25.5, 25.26), turn=0, raise_=40))
    out.append(deco('deco:tag_stake128', 'kr_fault_tag_stake128', (27, 25.5), turn=0))
    for k in range(5):
        out.append(deco(f'deco:cypress_{k + 1}', 'kr_tree_cypress', (29 + 1.5 * k, 24)))
        out.append(deco(f'deco:broadleaf_{k + 1}', 'kr_tree_broadleaf', (40 + 3 * k, 22 + (k % 2) * 2)))
    out.append(deco('deco:snow_column', 'kr_snow_column', (44, 44)))
    # Wave 1 (stint 2): the monorail (pylons every two cells, beams 768 up between them), the Rind's ice, saplings,
    # and a few kit boxes for scale.
    for k, x in enumerate((22, 24, 26, 28)):
        out.append(deco(f'deco:pylon_{k + 1}', 'kr_rail_pylon', (x, 46)))
    for k, x in enumerate((23, 25, 27)):
        out.append(deco(f'deco:beam_{k + 1}', 'kr_rail_beam', (x, 46), raise_=768))
    out.append(deco('deco:blister', 'kr_ice_blister', (22, 50.5)))
    out.append(deco('deco:ice_case', 'kr_ice_case', (25, 50.5)))
    out.append(deco('deco:ice_shelf', 'kr_ice_shelf', (28, 50.5), raise_=320))
    out.append(deco('deco:icicle_1', 'kr_icicle', (30, 50.5), raise_=420))
    out.append(deco('deco:icicle_2', 'kr_icicle', (30.6, 50.7), raise_=470))
    for k, at in enumerate(((32, 46), (33.2, 47.2), (34.4, 46))):
        out.append(deco(f'deco:sapling_{k + 1}', 'kr_tree_sapling', at))
    out.append(deco('deco:handcar', 'kr_handcar', (32.5, 51)))
    out.append(deco('deco:beacon', 'kr_beacon_lamp', (35, 51)))
    out.append(deco('deco:dew_basin', 'kr_dew_basin', (36.5, 52.5)))
    out.append(deco('deco:fin', 'kr_radiator_fin', (16, 52)))
    out.append(deco('deco:mast_1', 'kr_antenna_mast', (20, 54)))
    out.append(deco('deco:mast_2', 'kr_antenna_mast_m', (21.5, 55)))
    out.append(deco('deco:mast_3', 'kr_antenna_mast_s', (23, 54.5)))
    out.append(deco('deco:typebed_plate', 'kr_typebed_plate', (26, 54)))
    out += wave1_gallery()
    out += wave2_gallery()
    return out


def main():
    dump('project.yml', {
        'format': 0, 'id': STEM, 'name': 'Lane P Test Field', 'world': 'kore', 'kind': 'outdoor', 'profile': 'odm',
        'terrain': {'side': SIDE}, 'map_stats': {'id': MAP_ID, 'continent': 9},
    })
    dump('plan.yml', {
        'format': 0,
        'pitch': "Lane P's test field: Kore's structures, set pieces and rows on a level field for captures.",
        'entrances': [{'id': 'entrance:start', 'space': 'zone:field', 'kind': 'arrival', 'facing': 'e'}],
        'height_bands': [{'id': 'band:field', 'range': [GROUND - 32, GROUND + 32]},
                         {'id': 'band:terrace', 'range': [TERRACE - 32, TERRACE + 32]},
                         {'id': 'band:behind', 'range': [WALL_TOP - 32, WALL_TOP + 32]}],
        'spaces': [{'id': 'zone:field', 'kind': 'zone'}],
        'sketch': {'file': 'sketch.yml', 'grid': 512},
    })
    things = hook.apply(shells(), sys.modules[__name__], base=str(HERE), middle=(SIDE / 2, SIDE / 2))
    breakables(things)
    things += decorations()
    dump('sketch.yml', {
        'format': 0, 'grid': 512,
        'notes': 'Written by testfield/gen.py (lane P). Cells [x, y], x east, y south.',
        # Studio takes the first band whose outline holds a node: the specific ones first, the field last.
        'heights': {'bands': [
            {'band': 'band:behind', 'polygon': [[0, 0], [11, 0], [11, SIDE], [0, SIDE]]},
            {'band': 'band:terrace', 'polygon': [[11, 24], [19, 24], [19, 40], [11, 40]]},
            {'band': 'band:field', 'polygon': [[0, 0], [SIDE, 0], [SIDE, SIDE], [0, SIDE]]}]},
        'points': [{'id': 'entrance:start', 'at': [16, 32], 'facing': 'e'}],
        'structures': things,
    })
    dump('atmosphere.yml', {'format': 0})   # the sky: the mount's sky.yml maps the field to kr_first_morning


if __name__ == '__main__':
    main()
