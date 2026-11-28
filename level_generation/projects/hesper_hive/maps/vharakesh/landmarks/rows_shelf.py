"""The Brimstone Shelf's landmarks (lane V-L lead): Gap mouth, Shelf camp, Ruins of the Eaten and the Archive spire,
the Hellforge (D08), the Roost mouth (D09), the Storm Spire (D10) and the rib causeway. Cells on the 160 grid, y south
(concept/map2/layout.json and the dungeon plans' "Outdoor entrance")."""
from registry import row, shot

ROWS = [
    # The canyon mouth from Kreegfall's Brimstone Gap: glass crags framing the road; the opening looks ENE down the
    # road (V-O's gap road along y 122). Origin: the road's middle between the crags.
    row('thing:lm_gap_mouth', 'gap_mouth.glb', 'The Brimstone Gap', (30.5, 122), turn=270, skirt=256),
    # An empty Kreegan relay post: two horned chitin huts, a fire bowl, a paved apron; F1 (V-W/V-P) and a cache.
    row('thing:lm_shelf_camp', 'shelf_camp.glb', 'A Kreegan relay post', (42, 115), turn=225, skirt=128),
    # The Ruins of the Eaten: a broken alloy wall with an open doorway on V-O's ruins road, five overgrown towers.
    row('thing:lm_ruins_core', 'ruins_core.glb', 'The Ruins of the Eaten', (72, 105.7), turn=130, skirt=256),
    # The Archive spire: the vault door faces north-west onto the plaza (84, 116).
    row('thing:lm_archive_spire', 'archive_spire.glb', 'The Archive spire', (88, 120), turn=135, skirt=256,
        door='door', hint='The Archive spire'),
    # Ruin fragments over the Ruins' wider zone (stumps and fallen hull slabs).
    row('thing:lm_ruin_frag_a', 'ruin_frag_a.glb', 'Ruins of the Eaten', (58, 100), turn=20, skirt=256),
    row('thing:lm_ruin_frag_b', 'ruin_frag_b.glb', 'Ruins of the Eaten', (82, 104), turn=-35, skirt=256),
    row('thing:lm_ruin_frag_c', 'ruin_frag_c.glb', 'Ruins of the Eaten', (64, 124), turn=70, skirt=256),
    # D08: the forge facade in the west cliff, gate facing east.
    row('thing:lm_hellforge', 'hellforge.glb', 'Enter the Hellforge', (38, 68), turn=270, skirt=256,
        into='hh_d08.blv', hint='The Hellforge', door=('door', 'gate')),
    # D09: a rib-framed cave mouth under the Ashen Heights, facing south.
    row('thing:lm_roost_mouth', 'roost_mouth.glb', 'Enter the Hellwyrm Roost', (44, 32), turn=0, skirt=256,
        into='hh_d09.blv', hint='The Hellwyrm Roost'),
    # D10: the conductor spire on its rock, hatch facing west onto the causeway.
    row('thing:lm_storm_spire', 'storm_spire.glb', 'Enter the Storm Spire', (128.5, 103), turn=90, skirt=512,
        into='hh_d10.blv', hint='The Storm Spire'),
    # Ward III's beam over the spire (same cell and turn); V-W/V-O hide it when Ward III falls (QBit 120071).
    row('thing:lm_storm_spire_beam', 'storm_spire_beam.glb', 'The red beam', (128.5, 103), turn=90,
        extra={'ethereal': True}),
    # The rib causeway: deck from (108, 103) to the spire's apron; origin at its west end, running east (+x at
    # turn 0 means the model is built along +x already: turn 0).
    row('thing:lm_rib_causeway', 'rib_causeway.glb', 'The rib causeway', (108, 103), turn=0, skirt=384),
]

# Cameras: the paintings' cells (concept/map2/art_src/index.md), except l03 and l04, whose paintings frame the
# landmark as if from about 6 cells (the layout's cameras stand 17 and 19 cells off): those use the framing; and l05,
# whose painting looks straight at the gate: its camera stands on the doorway's axis, 9 cells out toward the road.
SHOTS = [
    shot('l01_gap_mouth', 'l01_gap_mouth.webp', (27.5, 122), (60, 110), eye=220,
         notes='The canyon mouth of black volcanic glass crags with glowing lava seams framing the road, the relay '
               'post\'s two horned chitin huts and fire bowl ahead on the right; keep the far horizon as it is.'),
    # The painting's look past the camp to the Crown Shield on the horizon (the dome check, H-85).
    shot('l01_to_crown', 'l01_gap_mouth.webp', (29, 122), (102, 52), eye=220, look_h=2500),
    shot('shelf_camp', 'l01_gap_mouth.webp', (37, 119), (42, 115), eye=200,
         notes='The Kreegan relay post: two conical horned chitin huts with glowing doorways and a fire bowl between '
               'them on a low paved chitin apron.'),
    shot('l05_ruins_approach', 'l05_ruins_approach.webp', (65.1, 99.9), (72, 105.7), eye=200, look_h=800,
         notes='A broken pale alloy hull wall with a dark hatch in its middle, five tall chamfered pale alloy towers '
               'behind it with cold blue window strips, red flesh creeping up them in veined masses with violet '
               'chitin spikes; the round Archive spire behind.'),
    shot('l06_archive_spire', 'l06_archive_spire.webp', (84, 116), (88, 120), eye=200, look_h=900,
         notes='The round tapered pale alloy tower in banded panels with blue lamp rings, its left half swallowed by '
               'a draped mass of red flesh wrapped by great bone ribs and violet chitin plates, a round vault door '
               'with glowing blue seams at its foot.'),
    shot('l03_hellforge', 'l03_hellforge.webp', (44, 69), (38, 68), eye=260, look_h=900,
         notes='The Hellforge: a long rib-domed hall of flesh panels between bone ribs on the cliff, a toothed jaw '
               'furnace mouth glowing in its middle, three horned chitin chimneys with fire on top, a molten metal '
               'fall pouring from a spout below the mouth down the cliff, a ramp road with horn railings.'),
    shot('l04_wyrm_cliffs', 'l04_wyrm_cliffs.webp', (46, 38.5), (44, 32), eye=220, look_h=500,
         notes='The Roost: a dark cave mouth glowing deep orange inside, framed by great bone rib arches and a '
               'violet chitin crest over it, set in a cliff of black glass and basalt.'),
    shot('l07_rib_causeway', 'l07_rib_causeway.webp', (110, 103), (130, 103), eye=220, look_h=1600,
         notes='A flat purple-black chitin deck running straight out over the lava sea, pairs of great bone ribs '
               'arching over it, smaller with distance, to the Storm Spire: a pale alloy tower wrapped in chitin and '
               'horns with lightning prongs at its crown.'),
]

# Close-ups of every door, special piece and texture join (MAP2_PLAN.md "Tiling and seams"), judged by eye; no
# paint-over. tools/tour.py adds them to every capture round.
CLOSE = [
    shot('close_forge_gate', 'l03_hellforge.webp', (41, 68), (38, 68), eye=200, look_h=350),
    shot('close_roost_mouth', 'l04_wyrm_cliffs.webp', (44, 35), (44, 32), eye=200, look_h=400),
    shot('close_spire_hatch', 'l07_rib_causeway.webp', (125.5, 103), (128.5, 103), eye=200, look_h=400),
    shot('close_ruins_doorway', 'l05_ruins_approach.webp', (69.7, 103.8), (72, 105.7), eye=200, look_h=400),
    shot('close_archive_door', 'l06_archive_spire.webp', (86.2, 118.2), (88, 120), eye=200, look_h=350),
    shot('close_causeway_deck', 'l07_rib_causeway.webp', (112, 103.6), (116, 103), eye=150, look_h=0),
    shot('close_camp_apron', 'l01_gap_mouth.webp', (39.5, 117.5), (42, 115), eye=180, look_h=100),
]
