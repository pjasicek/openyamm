"""The Crown's landmarks (fork V-L/crown): the rim and its passes (H-71), the Demon Gate (D11), the Forsaken Palace
(D12), the Hive-Ship (D13) and the Descent shaft (D14). Cells on the 160 grid, y south.

Ids follow V-O's shells (lanes/V-O.md), so the hook replaces them. The Crown Shield is not here: it is the decoration
hh_crown_shield (the dome) and hh_crown_curtain_s/_w (the pass sheets) of models/crown_shield_deco.py (H-85), placed
by V-O; V-O's pass curtains keep the collision.

Every row's `skirt` is the GLB's own depth below its z = 0 (read from the file), so models that make one landmark
together (the gate and its vortex, the ship and its glow) line up when Studio sets each one's lowest point on the land.
Show/hide (V-W, map-local state): `thing:lm_demon_gate_vortex` hides and `thing:lm_demon_gate_dead` (starts hidden)
shows on d11_cleared; `thing:lm_hive_ship_glow` hides on d13_cleared.
"""
import math

import registry
from registry import row, shot

CALDERA = (102.0, 52.0)


def skirt(glb):
    try:
        lo, _ = registry.glb_box(glb)
    except FileNotFoundError:
        return 0
    return round(-lo[2])


def lifted(glb, **extra):
    """A part that floats over its ground line (the vortex, the dead gate face, the ship's glow): registry raises
    only models that hang below z = 0, so raise this one by its lowest z here, or Studio drops it to the land."""
    try:
        lo, _ = registry.glb_box(glb)
    except FileNotFoundError:
        return extra
    return dict(extra, **({'raise': round(lo[2])} if lo[2] > 0.5 else {}))


def vo_rim():
    """V-O's rim spire places (maps/vharakesh/gen.py: every 22.5 degrees at r 25.1, clear of the passes and the
    palace ledge) as (index, cell, degrees); cells run y south, so the angle turns clockwise on the map."""
    out = []
    for i in range(1, 17):
        deg = (i - 1) * 22.5
        if min(abs(((deg - a) + 180) % 360 - 180) for a in (90, 182)) < 10 or -75 <= ((deg + 180) % 360 - 180) <= -32:
            continue
        cell = (CALDERA[0] + 25.1 * math.cos(math.radians(deg)), CALDERA[1] + 25.1 * math.sin(math.radians(deg)))
        out.append((i, (round(cell[0], 3), round(cell[1], 3)), deg))
    return out


ROWS = [
    # Pass gates (two obelisks, two tusks) round V-O's curtains: south x 99.5-104.5 at y 79.5, west y 47.5-53.5 at
    # x 73.5. V-O's curtains keep the collision (H-85).
    row('thing:lm_crown_pass_south', 'crown_pass_s.glb', 'The south pass', (102, 79.5), turn=0,
        skirt=skirt('crown_pass_s.glb'), replaces=('thing:lm_pass_s_w', 'thing:lm_pass_s_e')),
    row('thing:lm_crown_pass_west', 'crown_pass_w.glb', 'The west pass', (73.5, 50.5), turn=90,
        skirt=skirt('crown_pass_w.glb'), replaces=('thing:lm_pass_w_n', 'thing:lm_pass_w_s')),
] + [
    # Colossal horns on the rim crest at V-O's spire places (same ids), curling in over the caldera.
    row(f'thing:lm_crown_rim_{i}', 'crown_rim_horn.glb', 'Horn spire of the Crown', cell, turn=round(deg - 90),
        skirt=skirt('crown_rim_horn.glb'), notes="Rim horn on V-O's rim crest.")
    for i, cell, deg in vo_rim()
] + [
    # D11: the gate faces south (plan; V-O's arrival (86, 44)), the ring behind it to the north.
    row('thing:lm_demon_gate', 'demon_gate.glb', 'Enter the Demon Gate', (86, 42), turn=0,
        skirt=skirt('demon_gate.glb'), into='hh_d11.blv', hint='The Demon Gate',
        replaces=('thing:lm_demon_gate_horn_1', 'thing:lm_demon_gate_horn_2'),
        # Lane ST: the stair's invisible walking ramp (models/demon_gate.py).
        extra={'textures': {'hh_stairramp': {'texture': 'hh_obsflr', 'invisible': True}}}),
    # V-L2: the round gate's vortex and dead faces fill the ring's throat in front of the ring's back plate (the
    # `door` of thing:lm_demon_gate, event 164); each carries D11's door too, so a click on what shows enters.
    row('thing:lm_demon_gate_vortex', 'demon_gate_vortex.glb', 'Enter the Demon Gate', (86, 42), turn=0,
        skirt=skirt('demon_gate_vortex.glb'), into='hh_d11.blv', hint='The Demon Gate', door='gate_vortex',
        extra=lifted('demon_gate_vortex.glb', ethereal=True),
        notes='The live vortex; V-W hides it on d11_cleared.'),
    row('thing:lm_demon_gate_dead', 'demon_gate_dead.glb', 'Enter the Demon Gate', (86, 42), turn=0,
        skirt=skirt('demon_gate_dead.glb'), into='hh_d11.blv', hint='The Demon Gate', door='gate_dead',
        extra=lifted('demon_gate_dead.glb', hidden=True),
        notes='The dead gate face; V-W shows it on d11_cleared.'),
    row('thing:lm_forsaken_palace', 'palace.glb', 'Enter the Forsaken Palace', (114, 32), turn=90,
        skirt=skirt('palace.glb'), into='hh_d12.blv', hint='The Forsaken Palace'),
    row('thing:lm_hive_ship', 'hive_ship.glb', 'Enter the Hive-Ship', (104, 54), turn=0,
        skirt=skirt('hive_ship.glb'), into='hh_d13.blv', hint='The Hive-Ship'),
    row('thing:lm_hive_ship_glow', 'hive_ship_glow.glb', 'The Hive-Ship', (104, 54), turn=0,
        skirt=skirt('hive_ship_glow.glb'), extra=lifted('hive_ship_glow.glb', ethereal=True),
        notes='Reactor glow; V-W hides it on d13_cleared.'),
    # D14: the lift cage's door at (116, 44) facing west (V-O's arrival (114, 44)); the shaft's centre 3 cells east,
    # (119, 44).
    row('thing:lm_brood_shaft', 'brood_shaft.glb', 'Descend to the Brood Throne', (116, 44), turn=90,
        skirt=skirt('brood_shaft.glb'), into='hh_d14.blv', hint='The Descent',
        notes="Sealed until Kill the Ship: V-O's condition and locked text carried over by the hook."),
    # The Shield's collision in the passes (lead, 2026-11-26, orchestrator): invisible solid slabs replacing V-O's
    # `kind: wall` shells, which drew opaque red; V-O's translucent curtain decorations stand in front. The hook
    # carries V-O's effects (the Shield's text) over; V-O/V-W hide both at Break the Crown.
    row('thing:lm_crown_wall_south', 'crown_wall.glb', 'The Crown Shield', (102, 79), turn=0,
        extra={'textures': {'hh_wardray': {'texture': 'hh_wardray', 'invisible': True}}}),
    row('thing:lm_crown_wall_west', 'crown_wall.glb', 'The Crown Shield', (75, 50), turn=90,
        extra={'textures': {'hh_wardray': {'texture': 'hh_wardray', 'invisible': True}}}),
]

SHOTS = [
    shot('l08_crown_dome', 'l08_gun_ridges.webp', (96, 92), (102, 52), eye=200, look_h=2500,
         notes='The Crown seen from the Shelf road: the caldera rim with colossal horns on its skyline and the vast '
               'translucent red shield dome of hexagonal energy cells over it.'),
    shot('crown_pass_south', 'l09_crown_from_pass.webp', (102, 85), (102, 79), eye=200, look_h=1200,
         notes='The south pass gate: two tall four-sided chitin obelisks with fire-lit slit bands and horn crowns '
               'either side of the road, a great bone tusk from each curling over the road.'),
    shot('l09_ship_from_pass', 'l09_crown_from_pass.webp', (102, 76), (104, 46), eye=220, look_h=800,
         notes='The crashed Hive-Ship lying in the crater: a split chitin hull with a spiny crest of fins, bone '
               'spikes from its flanks, orange glowing cracks; the pass obelisk in the foreground.'),
    shot('ship_bow', 'l09_crown_from_pass.webp', (104, 59), (104, 53), eye=200, look_h=600,
         notes='The torn bow of the crashed Hive-Ship: a jagged tear through its chitin shell, an iron bulkhead deep '
               'inside with a round flesh iris door, reactor glow above it, a ramp of basalt rubble before it.'),
    shot('l10_demon_gate', 'l10_demon_gate.webp', (92, 46), (86, 42), eye=200, look_h=1400,
         notes='The Demon Gate: a curtain wall of red veined flesh bays between chitin piers with horn spines, a '
               'toothed jaw arch in its middle; over the wall the great ring of chitin and bone with two colossal '
               'horns, the green-black fire vortex filling it, fire bowls on horn posts at the ends.'),
    shot('demon_gate_front', 'l10_demon_gate.webp', (86, 48), (86, 42), eye=200, look_h=1400,
         notes='The Demon Gate from the caldera road, straight on: the curtain wall with the jaw arch, the vortex '
               'ring rising behind it on a stepped dais.'),
    shot('l11_forsaken_palace', 'l11_forsaken_palace.webp', (112, 42), (114, 32), eye=200, look_h=1000,
         notes='The Forsaken Palace: a long wall of crimson membrane panels between gilded bone ribs rising as '
               'tusks, a central keep with a pointed chitin crown ringed by horns and a toothed jaw on its face, two '
               'horned spires with fire-lit slits at the corners, the gilded jaw portico at its west end.'),
    shot('palace_portico', 'l11_forsaken_palace.webp', (109, 32), (114, 32), eye=200, look_h=600,
         notes='The palace portico from the rim road: a gilded bone pointed jaw arch with teeth, the jaw door '
               'inside, a chitin gable over it, two gilded tusks either side.'),
    shot('l12_brood_throne_descent', 'l12_brood_throne_descent.webp', (116, 48), (119, 44), eye=200, look_h=1000,
         notes='The Descent: a twelve-sided chitin lip round a black shaft with an opened iris of chitin petals, '
               'two colossal bone horns arching over it, the Kreegan dig winch and iron lift cage on its near lip.'),
]

# Close-ups of every door, special piece and texture join (MAP2_PLAN.md), judged by eye.
CLOSE = [
    shot('close_gate_door', 'l10_demon_gate.webp', (86, 43.6), (86, 41.5), eye=200, look_h=300),
    shot('close_gate_vortex', 'l10_demon_gate.webp', (86, 45), (86, 39.5), eye=200, look_h=1900),
    shot('close_gate_gutter', 'l10_demon_gate.webp', (88.3, 43.4), (86.8, 42.4), eye=180, look_h=40),
    shot('close_palace_door', 'l11_forsaken_palace.webp', (112.3, 32), (114, 32), eye=200, look_h=300),
    shot('close_palace_front', 'l11_forsaken_palace.webp', (116.5, 35.5), (116.5, 32.5), eye=200, look_h=500),
    shot('close_ship_door', 'l09_crown_from_pass.webp', (104, 55.6), (104, 52.75), eye=200, look_h=250),
    shot('close_shaft_cage', 'l12_brood_throne_descent.webp', (114.6, 44), (116, 44), eye=200, look_h=250),
    shot('close_pass_obelisk', 'l09_crown_from_pass.webp', (101, 82), (99.3, 79.5), eye=200, look_h=400),
]
