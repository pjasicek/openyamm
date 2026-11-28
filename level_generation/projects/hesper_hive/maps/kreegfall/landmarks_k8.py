"""Lane K8's landmarks for Kreegfall: swaps K9's parametric shells (`thing:lm_*`) and lane M's tusk palisade for
the Blender GLB BModels of level_generation/props/hh_landmarks_claude (H-44, `kind: model`, `from: {glb}`).

Owned by lane K8 (lanes/K8.md); gen.py (lane K9) calls it once, on the finished structure list:

    things = structures() + placed_decorations()
    things = landmarks_k8.apply(things, sys.modules[__name__])   # K8 landmarks (lanes/K8.md)

Every door keeps K9's position (DUNGEONS / HALL_DOOR / FORT_GATE), its map and its title; each model is placed by
its door mesh, so the door's foot lands on that cell. Facings as K9's, except the Derelict's breach, which faces
west (its hull runs east over the Rift's lip; K9's DUNGEONS d03 facing is 'w' to match).
"""
import os
import sys
from pathlib import Path

K8 = next(p for p in Path(__file__).resolve().parents if (p / 'level_generation').is_dir()) \
    / 'level_generation/props/hh_landmarks_claude'
sys.path.insert(0, str(K8))
import landmarks as lmk  # noqa: E402

# K8 structure id -> (K9 ids it replaces).
REPLACES = {
    'thing:lm_hall_of_sins': ['thing:lm_hall_of_sins'],
    'thing:lm_ashgate_crucible': ['thing:lm_ashgate_crucible'],
    'thing:lm_ashgate_kennels': ['thing:lm_ashgate_kennels'],
    'thing:lm_derelict': ['thing:lm_derelict'],
    'thing:lm_spawning_pits': ['thing:lm_spawning_pits'],
    'thing:lm_gullet': ['thing:lm_gullet'],
    'thing:lm_fossil_skull': ['thing:lm_fossil_skull'],
    'thing:lm_gap_fort': ['thing:lm_gap_fort_gate', 'thing:lm_gap_fort_tower_1', 'thing:lm_gap_fort_tower_2'],
}


def _base(gen):
    # GLB paths are written relative to the project folder (K8's private build sets K8_GLB_BASE to its copy).
    return os.environ.get('K8_GLB_BASE') or str(gen.HERE)


def _row(glb):
    return next(r for r in lmk.ROWS if r['glb'] == glb)


def _by_door(gen, k8_id, glb, door, turn, title, into, hint, extra=None):
    r = dict(_row(glb))
    r.update(id=k8_id, title=title, into=into, hint=hint)
    s = lmk.structure(r, lmk.at_for_door(r, door, turn), turn, base=_base(gen))
    s['notes'] = f'K8 landmark ({glb}, level_generation/props/hh_landmarks_claude).'
    if extra:
        s.update(extra)
    return s


def apply(things, gen):
    by_id = {t['id']: t for t in things}
    drop = {i for ids in REPLACES.values() for i in ids}
    drop |= {t['id'] for t in things if t['id'].startswith('thing:palisade_panel_')}
    drop.add('thing:hall_beam')
    out = [t for t in things if t['id'] not in drop]
    D = gen.DUNGEONS
    turn_s, turn_w = 0, 90   # door modelled facing -Y (south); 90 clockwise faces it west
    out.append(_by_door(gen, 'thing:lm_hall_of_sins', 'hall_of_sins.glb', gen.HALL_DOOR, turn_s, D['d05'][3], D['d05'][0],
                        'The Hall of Sins'))
    out.append(_by_door(gen, 'thing:lm_ashgate_crucible', 'ashgate_furnace.glb', D['d01'][1], turn_s, D['d01'][3],
                        D['d01'][0], 'The crucible'))
    out.append(_by_door(gen, 'thing:lm_ashgate_kennels', 'ashgate_kennel.glb', D['d02'][1], turn_w, D['d02'][3],
                        D['d02'][0], 'The kennel hive'))
    # The Derelict's breach faces 145 degrees (north-west); the hull runs south-east over the Rift's lip, seen
    # lengthwise from the l06 approach.
    out.append(_by_door(gen, 'thing:lm_derelict', 'derelict.glb', D['d03'][1], 35, D['d03'][3], D['d03'][0],
                        'The Derelict'))
    out.append(_by_door(gen, 'thing:lm_spawning_pits', 'spawning_mound.glb', D['d04'][1], turn_s, D['d04'][3],
                        D['d04'][0], 'The spawning mound'))
    out.append(_by_door(gen, 'thing:lm_gullet', 'gullet_throat.glb', D['d06'][1], turn_s, D['d06'][3], D['d06'][0],
                        'The Gullet'))
    out.append(_by_door(gen, 'thing:lm_fossil_skull', 'ossuary_skull.glb', D['d07'][1], turn_s, D['d07'][3], D['d07'][0],
                        'The Leviathan skull'))
    # The Gap fort: the gate faces west; it stays shut (K9's text on the gate, the rest says its name).
    gap = by_id.get('thing:lm_gap_fort_gate', {})
    fort = _by_door(gen, 'thing:lm_gap_fort', 'gap_fort.glb', gen.FORT_GATE, turn_w, 'The jaw gate of the Brimstone Gap',
                    None, None)
    if gap.get('effects'):
        fort.update(effects=gap['effects'], click=['gate'], hint='The Gap fort')
    out.append(fort)
    # The Gap's curtain walls: K8's modelled runs (big triangle plates, horn merlons, fire bowls) in place of K9's
    # parametric walls, the same ids (wall_s is split in four: s1 the stub south of the fort, s2-s4 the east leg).
    wall_effects = by_id.get('thing:lm_gap_fort_wall_n', {}).get('effects')
    out = [t for t in out if t['id'] not in ('thing:lm_gap_fort_wall_n', 'thing:lm_gap_fort_wall_s')]
    for r in lmk.ROWS:
        if r['place'] == 'gap_wall':
            at, turn = lmk.gap_place(r, gen.FORT_GATE)
            s = lmk.structure(r, at, turn, base=_base(gen))
            if r['id'] == 'thing:lm_gap_fort_wall_s1':
                s['id'] = 'thing:lm_gap_fort_wall_s'
            if wall_effects:
                s['effects'] = wall_effects
            s['notes'] = f'K8 landmark ({r["glb"]}): the Gap fort\'s curtain wall.'
            out.append(s)
    # Ashgate: the palisade arcs round the camp and the gatehouse at the west gate.
    for r in lmk.ROWS:
        if r['place'] in ('camp_arc', 'camp_gate'):
            at, turn = lmk.camp_place(r, gen.CAMP_C)
            s = lmk.structure(r, at, turn, base=_base(gen))
            s['notes'] = f'K8 landmark ({r["glb"]}): Ashgate\'s horn palisade round CAMP_C.'
            out.append(s)
    # Gate Mesa: the ring platform round lane M's ring, which stands on its top.
    r = _row('mesa_platform.glb')
    out.append(lmk.structure(r, lmk.at_for_origin(r, gen.GATE, 90), 90, base=_base(gen)))
    for t in out:
        if t['id'] == 'thing:gate_ring_model':
            t['raise'] = int(lmk.MESA_TOP)
    # Ward I's beam rises from the Hall's spire tip: K8's beam model under K9's id (its event hides it).
    hall = _row('hall_of_sins.glb')
    beam = dict(_row('hall_beam.glb'))
    hx, hy = lmk.door_point(hall)
    cell = (gen.HALL_DOOR[0] + (lmk.SPIRE[0] - hx) / 512, gen.HALL_DOOR[1] - (lmk.SPIRE[1] - hy) / 512)
    s = lmk.structure(beam, cell, 0, base=_base(gen))
    s['raise'] = int(lmk.SPIRE[2])
    s['notes'] = "Ward I's beam (hall_beam.glb) from the Hall's spire tip: hidden on load once Ward I is broken."
    out.append(s)
    return out
