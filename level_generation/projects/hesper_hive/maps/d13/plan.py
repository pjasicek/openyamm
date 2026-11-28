#!/usr/bin/env python3
"""D13 The Hive-Ship (L): the plan's numbers. Three decks stacked round the reactor atrium; run it to check the links
and redraw plan.svg, plan.png (one panel per deck) and the tables in PLAN.md. The builder writes gen.py from these
outlines and heights (lane K3b)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

# Decks: the Hull Deck at 0, the Organ Deck at -768, the Keel Deck at -1536. A room on one deck ends 64 under the
# floor above it, so decks stack in plan; stairs, the lift, the forge, the crack and the atrium have nothing over them.
D1, D2, D3 = 0, -768, -1536
ATRIUM = ngon((0, 0), 1316, 8)          # flat sides N, E, S, W at 1216 from the centre, each 1007 long
BREACH = [[-5696, -512], [-5120, -768], [-4736, -512], [-4736, 512], [-5120, 768], [-5696, 512]]
# the galleries stacked on the atrium's four flat sides (the same outline on every deck)
GW = rect(-1696, -480, -1248, 480)
GE = rect(1248, -480, 1696, 480)
GN = rect(-480, 1248, 480, 2368)
GS = rect(-480, -2368, 480, -1248)
# the ring rooms of each deck
WALK_NW = rect(-3424, 2048, -512, 2368)
WALK_NE = rect(512, 2048, 3424, 2368)
WALK_SW = rect(-3424, -2368, -512, -2048)
WALK_SE = rect(512, -2368, 3424, -2048)
BOW = rect(-4704, -960, -3456, 960)
NW_BLOCK = rect(-4704, 992, -3456, 2368)
SW_BLOCK = rect(-4704, -2368, -3456, -992)
STERN = rect(3456, -960, 4704, 960)
NE_BLOCK = rect(3456, 992, 4704, 2368)
SE_BLOCK = rect(3456, -2368, 4704, -992)
SPINE_W = rect(-3424, -192, -1728, 192)
SPINE_E = rect(1728, -192, 3424, 192)
PUMPS_W = rect(-3424, -448, -1728, 448)
PUMPS_E = rect(1728, -448, 3424, 448)
SOUTH_HOLD = rect(-1280, -3584, 1280, -2400)
# the atrium floor: a perimeter walk, four causeways, the central dais; the rest is ichor pits at -1600
DAIS = ngon((0, 0), 640, 8)
PITS = ngon((0, 0), 1050, 8)
CAUSEWAYS = [rect(-1216, -160, -640, 160), rect(640, -160, 1216, 160), rect(-160, -1216, 160, -640),
             rect(-160, 640, 160, 1216)]

R = Room
rooms = [
    # ---- Deck 1, the Hull Deck (0): the shell, the crew and the crack ----
    R(1, 'room:breach', 'The Shell Breach', BREACH, D1, 640, 'shell',
      'Arrival; exit in the west wall to the crater. The torn bow: meteor rock outside, the hull\'s chitin layers '
      'peeled back like bark round the hole (horn spikes along the tear). 2 Lancer guards (HH Lancer B, placed, group '
      '40). 2 fire bowls by the exit (600, orange). Lava-crust floor where the impact fused the rock (hh_lavacrt, '
      'glows).'),
    R(2, 'room:bow', 'Bow Hall', BOW, D1, 640, 'hull',
      'The first Hive room: chitin bays framing calm flesh panels, girder frieze, a rib vault (rise 128). 1 Lancer '
      'pack (slot 1), 1 Overseer (HH Kreegan C, placed). Iris doors north and south. 4 fire bowls (600) on pier '
      'brackets. Step plate at the east door: "The ship is alive. It breathes through its walls."'),
    R(3, 'room:spine_w', 'West Spine', SPINE_W, D1, 384, 'corridor',
      'MM6 Hive corridor: flesh panels framed by girders, iris at each end. 1 Harrower pack (slot 3). 2 glow sacs '
      '(450).'),
    R(4, 'room:gal_w1', 'West Gallery', GW, D1, 512, 'gallery',
      'Painting d13_b side: the first view. Balcony (parapet 128) over the atrium at 0 (opening 512 wide in the '
      'atrium\'s west side). Step plate (once): the Hierarch\'s line and the four conduits (boss step 1). 1 fire bowl '
      '(500).'),
    R(5, 'room:warrens_n', 'Crew Warrens', NW_BLOCK, D1, 448, 'hull',
      'Kreegan barracks: sleeping niches cut into the chitin (alcove bays 192 deep, 1 m off the floor). 2 Kreegan packs '
      '(HH Kreegan B/C, placed, group 41), 1 Lancer pack (slot 1). War Coffer (treasure 6). 3 fire bowls (500).'),
    R(6, 'room:cells', "Brood-Keeper's Cell", rect(-5440, 1248, -4736, 1952), D1, 320, 'vault',
      'Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 glow sac (400).',
      kind='secret'),
    R(7, 'room:walk_nw', 'North Hull Walk, west', WALK_NW, D1, 384, 'corridor',
      'Painting d13_d (the Hive corridor). Flesh panels in girder frames, a rib every 256. The Gut Stair goes down from '
      'its south wall. 1 Lancer pack (slot 1). 3 glow sacs (450).'),
    R(8, 'room:gal_n1', 'North Gallery', GN, D1, 512, 'gallery',
      'A cross hall: balcony over the atrium in its south wall (512 wide, parapet 128), the Shell Crack\'s door in its '
      'north wall, the two north walks either side. 1 Harrower pack (slot 3). 2 fire bowls (500).'),
    R(9, 'room:crack', 'The Shell Crack', rect(-1280, 2400, 1280, 3840), D1, 1536, 'shell',
      'Painting d13_e. Where the shell split on impact: a tall hall whose roof is torn open to the eclipsed sky over '
      'rect(-768, 3008, 768, 3840) (`sky: true`, atmosphere `open_sky`); the hull\'s layers show in section in the '
      'walls (basalt shell, chitin, flesh). Rubble mounds (platforms rise 64-128). 2 Harrower packs (slot 3) drop from '
      'the tear (they are winged), 1 Overseer. Ichor seeps down the north wall (liquid wall panel, light 600, '
      '[235, 52, 36]). Light: the sky and the seep.', features=[('sky', rect(-768, 3008, 768, 3840))]),
    R(10, 'room:nav', "Navigator's Eye", rect(-2560, 2656, -1312, 3584), D1, 512, 'vault',
      'The ship\'s steering organ: a great dead eye in a horn frame on the west wall (membrane picture), a nerve '
      'lectern before it (dressing). 1 Noble (HH Noble A, placed, group 42). Ichor cask (Intellect, ember orange). '
      'Hoard Gizzard (treasure 6). Light: the eye\'s dim glow (500, [255, 120, 60], pulse 0.2).'),
    R(11, 'room:conduit_n', 'Conduit Root I', rect(1312, 2656, 2560, 3584), D1, 768, 'organ',
      'Throne Conduit I (HH Throne Conduit B, group 91) rooted in the floor at the centre, its cable running down '
      'through the hull towards the reactor (a horn-sheathed trunk into the floor). Guard (group 43): 1 Court '
      'Noble (HH Noble C) and 2 Lancers C. Reactor-green light from the conduit (700, [120, 255, 90], pulse '
      '0.8), off when it dies.', features=[('prop', ngon((1936, 3120), 160, 8))]),
    R(12, 'room:walk_ne', 'North Hull Walk, east', WALK_NE, D1, 384, 'corridor',
      'As the west walk. 1 Lancer pack (slot 1). 3 glow sacs (450).'),
    R(13, 'room:vent_n', 'North Vent Hall', NE_BLOCK, D1, 448, 'forge',
      'Exhaust vents of the dead engines: ember grates in the floor (hh_grate, glows), horn pistons frozen mid-stroke '
      '(dressing). 1 Pyre-Gog pack (HH Pyre-Gog C, placed, group 44). Breach Cache (treasure 6).'),
    R(14, 'room:stern', 'Stern Engine Hall', STERN, D1, 640, 'forge',
      'The ship\'s drive: two organic engine bulbs (platforms 8-gon r 256, rise 160, scorched iron and flesh) either '
      'side of the middle. 1 Lancer pack (slot 1), 1 Overseer. 4 fire bowls (600) and the bulbs\' furnace mouths (2, '
      '500, [255, 110, 40]).',
      features=[('pillar', ngon((4080, 560), 256, 8)), ('pillar', ngon((4080, -560), 256, 8))]),
    R(15, 'room:spine_e', 'East Spine', SPINE_E, D1, 384, 'corridor',
      'As the West Spine. 1 Harrower pack (slot 3). 2 glow sacs (450).'),
    R(16, 'room:gal_e1', 'East Gallery', GE, D1, 512, 'gallery',
      'Balcony over the atrium (parapet 128). 1 fire bowl (500).'),
    R(17, 'room:vent_s', 'South Vent Hall', SE_BLOCK, D1, 448, 'forge',
      'As the North Vent Hall. 1 Lancer pack (slot 1). Hoard Gizzard (treasure 6).'),
    R(18, 'room:walk_se', 'South Hull Walk, east', WALK_SE, D1, 384, 'corridor',
      'As the north walks; the Sinew Stair goes down from its north wall. 1 Harrower pack (slot 3). 3 glow sacs.'),
    R(19, 'room:gal_s1', 'South Gallery', GS, D1, 512, 'gallery',
      'Cross hall: balcony over the atrium in its north wall, the Trophy Hold\'s door south. 1 Lancer pack (slot 1). '
      '2 fire bowls (500).'),
    R(20, 'room:walk_sw', 'South Hull Walk, west', WALK_SW, D1, 384, 'corridor',
      'As the north walks. 1 Lancer pack (slot 1). 3 glow sacs.'),
    R(21, 'room:warrens_s', 'Lancer Barracks', SW_BLOCK, D1, 448, 'hull',
      'Lance racks along the walls (dressing). 2 Lancer packs (HH Lancer B, placed, group 45). Ichor cask (Might, '
      'blood red). War Coffer (treasure 6). The Sinew Lift\'s upper iris in the west wall (gate, opened by the lever '
      'at its foot). 3 fire bowls (500).'),
    R(22, 'room:trophy', 'Trophy Hold', SOUTH_HOLD, D1, 640, 'vault',
      'Plunder of eaten worlds hung from rib beams (dressing: banners, skulls, an Ancient hull plate). 1 Noble pack '
      '(HH Noble B, placed, group 46), 1 Pit Lord (HH Pit Lord B). Spoils Cage and War Coffer (treasure 6). 4 fire '
      'bowls (600).'),
    R(23, 'room:trophy_vault', 'Trophy Vault', rect(1312, -3328, 2112, -2656), D1, 448, 'vault',
      'Secret. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items, 5,000 gold).', kind='secret'),
    R(24, 'room:gut_stair', 'Gut Stair', rect(-2976, 480, -2592, 2016), D1, 320, 'corridor',
      '24 steps of 32 down to the south (0 → -768); ceiling slopes with it to -448. Ribbed flesh tube, girder every '
      '256. 1 Brood pack (slot 2) on the landing. Stair risers count as wall in the share check: alternate calm/busy '
      'flesh panels between the ribs.', slope='s', to=D2),
    R(25, 'room:sinew_stair', 'Sinew Stair', rect(2592, -2016, 2976, -480), D1, 320, 'corridor',
      '24 steps of 32 down to the north (0 → -768). As the Gut Stair. 1 Harrower pack (slot 3).',
      slope='n', to=D2),

    # ---- Deck 2, the Organ Deck (-768): the ship's living machinery ----
    R(26, 'room:pumps_w', 'West Ichor Pumps', PUMPS_W, D2, -128, 'organ',
      'Twin heart-pumps (platforms 8-gon r 192, rise 256, flesh with chitin bands) beating ichor through horn pipes '
      'along the ceiling. 1 Brood pack (slot 2), 2 Bile Bloats (HH Bile Bloat C, placed). Light: two ichor sight-'
      'tubes on the walls (liquid wall panels, 2 × 450, [235, 52, 36], pulse 1.0).',
      features=[('pillar', ngon((-2900, 0), 192, 8)), ('pillar', ngon((-2250, 0), 192, 8))]),
    R(27, 'room:gal_w2', 'West Pump Gallery', GW, D2, -128, 'gallery',
      'Balcony over the atrium at -768 (parapet 128). 1 glow sac (450).'),
    R(28, 'room:bladder', 'The Ichor Bladder', BOW, D2, -128, 'organ',
      'The Black Ichor Pool: sunken level 12-gon r 384 at (-4080, 0), floor -832, black ichor (liquid), rim deco '
      '`x_pool_black`; click: `Hesper.blackIchorPool()` (Hive Sight + a brood wave). Flesh walls stretched thin over '
      'the ichor sacs behind them. 2 Bile Bloats (placed). Light: the pool\'s sickly glow (height -800, 900, [120, '
      '200, 60], pulse 0.15) and 2 glow sacs.', features=[('tar', ngon((-4080, 0), 384, 12))]),
    R(29, 'room:nursery', 'Nursery Vats', NW_BLOCK, D2, -128, 'vat',
      'Rows of ichor vats (sunken levels 256 × 256 at -832, hh_ichor) with embryos (dressing). 4 egg clusters (HH Egg '
      'Cluster A, hatch 2 Brood each when the party enters, group 50), 1 Brood Mother (HH Brood D). Hoard Gizzard '
      '(treasure 6). Light: the vats (4 × 400, [235, 52, 36]).'),
    R(30, 'room:artery_nw', 'North Artery, west', WALK_NW, D2, -128, 'corridor',
      'A pulsing flesh tube under the north walk (floor ribs). 1 crawler pack (HH Crawler C, placed, group 51). 2 '
      'glow sacs.'),
    R(31, 'room:gal_n2', 'North Pump Gallery', GN, D2, -128, 'gallery',
      'Cross hall at -768: balcony over the atrium, the Feeding Font\'s door north. 1 Brood pack (slot 2). 1 glow sac.'),
    R(32, 'room:font', 'The Feeding Font', rect(-1280, 2400, 1280, 3584), D2, -128, 'organ',
      'Under the Shell Crack. The hive font (K6 `hh_hive_fount`) on a stepped dais (platform 8-gon r 384 at (0, '
      '3000), rise 64): `Hesper.FONTS.ship_fount`, an Ember Font (restores hit and spell points, cures Weak, once a '
      'day) with its own day counter, as the Hall\'s Brood Court fount. 2 Brood packs (slot 2) feed at it. Light: the '
      'font (700, [255, 90, 50], pulse 0.3).', features=[('liquid', ngon((0, 3000), 256, 8))]),
    R(33, 'room:marrow_sac', 'Marrow Sac', rect(-2560, 2656, -1312, 3328), D2, -320, 'vat',
      'Secret (behind a soft flesh leaf in the Font\'s west wall). Hoard Gizzard (treasure 6, 4 items). Breach Cache '
      '(treasure 6). 1 glow sac (400).', kind='secret'),
    R(34, 'room:artery_ne', 'North Artery, east', WALK_NE, D2, -128, 'corridor',
      'As the west artery. 1 Brood pack (slot 2). 2 glow sacs.'),
    R(35, 'room:forge', 'The Bio-forge', rect(1760, 512, 3424, 2016), D2, 640, 'forge',
      'Painting d13_c. Two decks tall (nothing above it): a flesh anvil-organ (platform rect(2304, 1056, 2880, 1472), '
      'rise 96) under a horn hammer on a sinew cable (mover, idle stroke), molten channels (sunken levels 128 wide at '
      '-832, hh_ichor) round it, half-grown Lancer carapaces on racks. 1 Bulwark (HH Bulwark C, placed, group 52) and '
      '1 Lancer pack (slot 1). War Coffer (treasure 6). Lights: the channels (3 × 600, [255, 110, 40]) and the anvil\'s '
      'glow (800).', features=[('liquid', rect(1888, 640, 3296, 768)), ('liquid', rect(1888, 1760, 3296, 1888)),
                               ('level', rect(2304, 1056, 2880, 1472))]),
    R(36, 'room:gland_ne', 'Digestion Sac', NE_BLOCK, D2, -128, 'vat',
      'An acid sac where the ship breaks down ore and meat: bile pool (sunken level rect(3712, 1248, 4448, 2112) at '
      '-832, hh_bile, 10 Body every 2 s), a flesh ledge round it. 2 Bile Bloats, 1 crawler pack. Light: the bile '
      '(2 × 600, [200, 230, 60]).', features=[('acid', rect(3712, 1248, 4448, 2112))]),
    R(37, 'room:pumps_e', 'East Ichor Pumps', PUMPS_E, D2, -128, 'organ',
      'As the West Pumps. 1 Brood pack (slot 2). 2 Bile Bloats (placed). Lights as the west pumps.',
      features=[('pillar', ngon((2250, 0), 192, 8)), ('pillar', ngon((2900, 0), 192, 8))]),
    R(38, 'room:gal_e2', 'East Pump Gallery', GE, D2, -128, 'gallery',
      'Balcony over the atrium at -768. 1 glow sac.'),
    R(39, 'room:arming', 'Arming Bay', STERN, D2, -128, 'forge',
      'Where Lancers are fitted: chitin cradles (dressing) and a lance rack. 2 Lancer packs (HH Lancer C, placed, '
      'group 53), 1 Noble (HH Noble B). Ichor cask (Accuracy, cold blue). Breach Cache (treasure 6). 4 fire bowls '
      '(500).'),
    R(40, 'room:press', 'Bile Press', SE_BLOCK, D2, -128, 'vat',
      'Horn press-plates squeezing bile out of flesh (dressing). 1 crawler pack, 1 Brood pack (slot 2). Hoard Gizzard '
      '(treasure 6). Light: bile troughs (2 × 450, [200, 230, 60]).'),
    R(41, 'room:ballast_cache', 'Ballast Cache', rect(4736, -2112, 5440, -1408), D2, -384, 'vault',
      'Secret (soft leaf in the Press\'s east wall). Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items).',
      kind='secret'),
    R(42, 'room:artery_se', 'South Artery, east', WALK_SE, D2, -128, 'corridor',
      'As the north arteries. 1 Brood pack (slot 2). 2 glow sacs.'),
    R(43, 'room:conduit_s', 'Conduit Root II', SOUTH_HOLD, D2, -128, 'organ',
      'Throne Conduit II (HH Throne Conduit B, group 92) at (0, -3000), its cable trunk into the floor; nerve cords '
      'over the walls. Guard: 1 Court Noble (HH Noble C) and 1 Pit Lord (HH Pit Lord C), group 47. Three doors (the '
      'two south arteries, the South Pump Gallery). Reactor-green light (700, [120, 255, 90], pulse 0.8), off when it '
      'dies.', features=[('prop', ngon((0, -3000), 160, 8))]),
    R(44, 'room:gal_s2', 'South Pump Gallery', GS, D2, -128, 'gallery',
      'Balcony over the atrium at -768. 1 Brood pack (slot 2). 1 glow sac.'),
    R(45, 'room:artery_sw', 'South Artery, west', WALK_SW, D2, -128, 'corridor',
      'As the others; the Keel Stair goes down from its north wall. 1 crawler pack. 2 glow sacs.'),
    R(46, 'room:spawning', 'Spawning Vats', SW_BLOCK, D2, -128, 'vat',
      'Ichor vats as the Nursery; a sphincter in the floor (8-gon r 160 at (-4080, -1680)) opens when the party steps '
      'on its rim and drops it to the Brood Pit (one way, 768, no damage). 3 egg clusters (group 54), 1 Brood pack. '
      'Light: the vats (3 × 400).', features=[('level', ngon((-4080, -1680), 160, 8))]),
    R(47, 'room:keel_stair', 'Keel Stair', rect(-2976, -2016, -2592, -480), D2, -384, 'corridor',
      '24 steps of 32 down to the north (-768 → -1536). Ribs every 256, a girder at each landing. 1 Brood pack.',
      slope='n', to=D3),

    # ---- Deck 3, the Keel Deck (-1536): the reactor and its throne ----
    R(48, 'room:keel_mid', 'West Keel', PUMPS_W, D3, -832, 'keel',
      'The keel girders in section: chitin ribs 256 apart from floor to ceiling. 1 Pit Lord (HH Pit Lord C, placed, '
      'group 55) and 2 Lancers C guard the throne iris. 2 fire bowls (500).'),
    R(49, 'room:approach_w', 'West Throne Iris', GW, D3, -832, 'gallery',
      'The way into the atrium: the great iris (hh_iris, 512 wide) in its east wall, shut until all four Throne '
      'Conduits are dead. Painting d13_a\'s camera stands in its doorway. 2 horn fire bowls (600).'),
    R(50, 'room:atrium', 'The Reactor Heart', ATRIUM, D3, 1280, 'reactor',
      'Painting d13_a (the concept painting). The ship\'s core, three decks tall: tiered chitin arcades up its walls '
      'with the six balconies (0 and -768 on W, N, E, S), a ragged tear in the shell over its north-east roof (sky '
      'face, ngon r 384 at (420, 420) at 1280). Floor: ichor pits (sunken, -1600, hh_ichor, 10 Fire every 2 s) inside '
      'a perimeter walk 256 wide; four causeways (W, E, S, N, 320 wide, spiked chitin parapets 96) to the central '
      'dais (8-gon r 640, rise 64, hh_obsflr). On the dais: the reactor (destructible, a molten orb 768 across in a '
      'cage of horn ribs, hh_horn; light 2000, [255, 140, 50], pulse 0.25) at (192, 0); the Hierarch\'s throne at '
      '(-352, 0) facing west; no conduit is left in the room (H-74): the throne\'s '
      'four cable sockets glow green while their conduits live and go dark one by one. The Hierarch (HH Hierarch, group 90, leash 640 to the dais). 4 horn fire bowls '
      'on the perimeter walk (700).', kind='boss',
      features=[('liquid', PITS), ('level', DAIS)] + [('catwalk', c) for c in CAUSEWAYS] +
               [('prop', ngon((192, 0), 384, 8)), ('sky', ngon((420, 420), 384, 8))]),
    R(51, 'room:regalia', 'Regalia Vault', GN, D3, -832, 'vault',
      'Sealed until the Hierarch dies (the iris in the atrium\'s north wall). The Hierarch\'s court plunder on bone '
      'stands. Ichor cask (Personality, sulphur yellow). War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage '
      '(treasure 6). 2 fire bowls (500).'),
    R(52, 'room:hierarch_cache', "Hierarch's Cache", rect(512, 1504, 1216, 2112), D3, -1024, 'vault',
      'Secret (a chitin leaf in the Regalia Vault\'s east wall). Hoard Gizzard (treasure 6, 4 items). 1 glow sac.',
      kind='secret'),
    R(53, 'room:reactor_root', 'Reactor Root', GE, D3, -832, 'keel',
      'Sealed until the reactor is destroyed: the iris in the atrium\'s east wall tears open with it. Burst cable '
      'trunks (dressing), ichor dripping (light 450).'),
    R(54, 'room:descent', 'The Descent', rect(1728, -320, 3424, 320), D3, -832, 'shell',
      'Ramp down to the east (-1536 → -2304) through the split keel into the planet\'s crust: the ship\'s floor gives '
      'way to raw basalt. Lava cracks in the floor (hh_lavacrt, glows).', slope='e', to=-2304),
    R(55, 'room:descent_mouth', 'Descent Mouth', rect(3456, -576, 4448, 576), -2304, -1600, 'shell',
      'Raw rock under the ship. The transition to D14 The Brood Throne (`hh_d14.blv`) in its east wall: a root-'
      'choked shaft mouth ("The Descent. The roots go down to the core."). Light: lava cracks (2 × 500).'),
    R(56, 'room:approach_s', 'South Throne Iris', GS, D3, -832, 'gallery',
      'The second iris into the atrium (north wall), shut until all four conduits are dead. 2 horn fire bowls '
      '(600).'),
    R(57, 'room:keel_w', 'South Keel, west', WALK_SW, D3, -832, 'keel',
      'Keel corridor. 1 Brood pack (slot 2). 2 glow sacs.'),
    R(58, 'room:keel_e', 'South Keel, east', WALK_SE, D3, -832, 'keel',
      'Keel corridor. 1 Harrower pack (slot 3). 2 glow sacs.'),
    R(59, 'room:incubator', 'Incubator Hold (Conduit Root IV)', SE_BLOCK, D3, -832, 'vat',
      'Warm dark hold of sealed pods (dressing). Throne Conduit IV (HH Throne Conduit B, group 94) at (4080, -1680), '
      'its cable trunk into the keel wall towards the atrium (conduit 512 high under the 704 ceiling). Guard: 3 egg '
      'clusters (group 56) and 1 Brood Mother (HH Brood D). Hoard Gizzard (treasure 6). Light: the conduit\'s green '
      '(600, [120, 255, 90], pulse 0.8, off when it dies) and the pods\' glow (2 × 400, [190, 210, 70]).',
      features=[('prop', ngon((4080, -1680), 160, 8))]),
    R(60, 'room:brood_pit', 'Brood Pit', SW_BLOCK, D3, -832, 'vat',
      'Where the Spawning Vats\' sphincter drops: a flesh floor littered with shells. 2 Brood packs (placed, group 57). '
      'The Sinew Lift\'s lower door in the west wall and its lever (switch beside it). 1 glow sac.'),
    R(61, 'room:ballast', 'Ballast Gut', BOW, D3, -832, 'vat',
      'The ship\'s bottom gut, half full of tar-black sludge (sunken level rect(-4448, -704, -3712, 704) at -1600, '
      'hh_tar, 12 Body every 2 s), a flesh ledge round it. 2 Bile Bloats, 1 crawler pack. 2 glow sacs.',
      features=[('tar', rect(-4448, -704, -3712, 704))]),
    R(62, 'room:spore_hold', 'Spore Hold (Conduit Root III)', NW_BLOCK, D3, -832, 'vat',
      'Spore pods on the ceiling (dressing), a membrane floor. Throne Conduit III (HH Throne Conduit B, group 93) at '
      '(-4080, 1680), its trunk into the floor. Guard: 1 Court Noble (HH Noble C) and 2 crawler packs (group 58). '
      'Light: the conduit\'s green (600, pulse 0.8, off when it dies) and 1 glow sac.',
      features=[('prop', ngon((-4080, 1680), 160, 8))]),
    R(63, 'room:shed_store', 'Shed Skin Store', rect(-5440, 1248, -4736, 1952), D3, -1024, 'vault',
      'Secret (a skin leaf in the Spore Hold\'s west wall). Ichor cask (Endurance, sickly green). Hoard Gizzard '
      '(treasure 6, 3 items).', kind='secret'),
    R(64, 'room:keel_n', 'Nerve Keel', WALK_NW, D3, -832, 'keel',
      'Dead-end keel corridor of exposed nerve cords; the Hierarch\'s spine cables pass here into the Regalia Vault\'s '
      'wall. 1 Harrower pack (slot 3). Hoard Gizzard (treasure 6). 2 glow sacs.'),
    R(65, 'room:lift', 'Sinew Lift', rect(-5440, -2208, -4736, -1312), D3, 256, 'organ',
      'A muscle-driven platform (mover rect(-5376, -2144, -4800, -1376), travel 1536 up) in a flesh shaft from the '
      'Keel Deck to the Hull Deck. Doors: the Brood Pit (deck 3, open) and the Lancer Barracks (deck 1, iris gate). '
      'The lever in the Brood Pit sends it up and opens the barracks iris: the way back to the entrance from the '
      'reactor deck. Light: 2 glow sacs.'),
]

L = Link
links = [
    # deck 1
    L('room:breach', 'room:bow', 'open', 384, True),
    L('room:bow', 'room:spine_w', 'iris', 256),
    L('room:spine_w', 'room:gal_w1', 'iris', 256),
    L('room:gal_w1', 'room:atrium', 'open', 512, note='Balcony, sill 0 + parapet 128 (atrium floor 1536 below).'),
    L('room:bow', 'room:warrens_n', 'iris', 256, True),
    L('room:warrens_n', 'room:cells', 'secret', 192, note='Chitin leaf; perception 20.'),
    L('room:warrens_n', 'room:walk_nw', 'iris', 256, True),
    L('room:walk_nw', 'room:gal_n1', 'open', 256, True),
    L('room:gal_n1', 'room:atrium', 'open', 512, note='Balcony at 0.'),
    L('room:gal_n1', 'room:crack', 'open', 384, True),
    L('room:crack', 'room:nav', 'iris', 256),
    L('room:crack', 'room:conduit_n', 'iris', 256, True),
    L('room:walk_ne', 'room:conduit_n', 'iris', 256, True),
    L('room:gal_n1', 'room:walk_ne', 'open', 256),
    L('room:walk_ne', 'room:vent_n', 'iris', 256, True),
    L('room:vent_n', 'room:stern', 'open', 384, True),
    L('room:stern', 'room:spine_e', 'iris', 256),
    L('room:spine_e', 'room:gal_e1', 'iris', 256),
    L('room:gal_e1', 'room:atrium', 'open', 512, note='Balcony at 0.'),
    L('room:stern', 'room:vent_s', 'open', 384, True),
    L('room:vent_s', 'room:walk_se', 'iris', 256, True),
    L('room:walk_se', 'room:gal_s1', 'open', 256),
    L('room:gal_s1', 'room:atrium', 'open', 512, note='Balcony at 0.'),
    L('room:gal_s1', 'room:trophy', 'iris', 384),
    L('room:trophy', 'room:trophy_vault', 'secret', 192, note='Behind a hanging Ancient hull plate; perception 20.'),
    L('room:gal_s1', 'room:walk_sw', 'open', 256),
    L('room:walk_sw', 'room:warrens_s', 'iris', 256),
    L('room:warrens_s', 'room:bow', 'iris', 256),
    L('room:walk_nw', 'room:gut_stair', 'open', 256, note='Top of the stair (0).'),
    L('room:walk_se', 'room:sinew_stair', 'open', 256, True, note='Top of the stair (0).'),
    # deck 2
    L('room:gut_stair', 'room:pumps_w', 'open', 256, note='Foot of the stair (-768).'),
    L('room:sinew_stair', 'room:pumps_e', 'open', 256, True, note='Foot of the stair (-768).'),
    L('room:pumps_w', 'room:gal_w2', 'iris', 256),
    L('room:gal_w2', 'room:atrium', 'open', 512, note='Balcony at -768.'),
    L('room:pumps_w', 'room:bladder', 'iris', 256),
    L('room:bladder', 'room:nursery', 'iris', 256),
    L('room:bladder', 'room:spawning', 'iris', 256),
    L('room:nursery', 'room:artery_nw', 'iris', 256),
    L('room:artery_nw', 'room:gal_n2', 'open', 256),
    L('room:gal_n2', 'room:atrium', 'open', 512, note='Balcony at -768.'),
    L('room:gal_n2', 'room:font', 'iris', 384),
    L('room:font', 'room:marrow_sac', 'secret', 192, note='Soft flesh leaf; perception 20.'),
    L('room:gal_n2', 'room:artery_ne', 'open', 256),
    L('room:artery_ne', 'room:forge', 'iris', 320),
    L('room:artery_ne', 'room:gland_ne', 'iris', 256),
    L('room:forge', 'room:gland_ne', 'open', 384),
    L('room:forge', 'room:pumps_e', 'iris', 320),
    L('room:pumps_e', 'room:gal_e2', 'iris', 256),
    L('room:gal_e2', 'room:atrium', 'open', 512, note='Balcony at -768.'),
    L('room:pumps_e', 'room:arming', 'iris', 256, True),
    L('room:gland_ne', 'room:arming', 'iris', 256),
    L('room:arming', 'room:press', 'iris', 256, True),
    L('room:press', 'room:ballast_cache', 'secret', 192, note='Soft leaf; perception 20.'),
    L('room:press', 'room:artery_se', 'iris', 256, True),
    L('room:artery_se', 'room:conduit_s', 'iris', 256, True),
    L('room:artery_se', 'room:gal_s2', 'open', 256),
    L('room:gal_s2', 'room:atrium', 'open', 512, note='Balcony at -768.'),
    L('room:gal_s2', 'room:conduit_s', 'iris', 256),
    L('room:conduit_s', 'room:artery_sw', 'iris', 256, True),
    L('room:gal_s2', 'room:artery_sw', 'open', 256),
    L('room:artery_sw', 'room:spawning', 'iris', 256),
    L('room:artery_sw', 'room:keel_stair', 'open', 256, True, note='Top of the stair (-768).'),
    L('room:spawning', 'room:brood_pit', 'drop', 0, note='Sphincter 8-gon r 160 at (-4080, -1680); one way down.'),
    # deck 3
    L('room:keel_stair', 'room:keel_mid', 'open', 256, True, note='Foot of the stair (-1536).'),
    L('room:keel_mid', 'room:approach_w', 'iris', 256),
    L('room:approach_w', 'room:atrium', 'gate', 512,
      note='The West Throne Iris: opens on the fourth conduit\'s death (groups 91-94), with the south one.'),
    L('room:approach_s', 'room:atrium', 'gate', 512, True,
      note='The South Throne Iris: opens on the fourth conduit\'s death.'),
    L('room:atrium', 'room:regalia', 'sealed', 384, note='Opens when the Hierarch (group 90) dies.'),
    L('room:regalia', 'room:hierarch_cache', 'secret', 192, note='Chitin leaf; perception 25.'),
    L('room:atrium', 'room:reactor_root', 'sealed', 512, True, note='Torn open when the reactor is destroyed.'),
    L('room:reactor_root', 'room:descent', 'open', 512, True),
    L('room:descent', 'room:descent_mouth', 'open', 512, True, note='Foot of the ramp (-2304).'),
    L('room:keel_mid', 'room:ballast', 'iris', 256, True),
    L('room:ballast', 'room:brood_pit', 'iris', 256, True),
    L('room:ballast', 'room:spore_hold', 'iris', 256, True),
    L('room:spore_hold', 'room:shed_store', 'secret', 192, note='Skin leaf; perception 20.'),
    L('room:spore_hold', 'room:keel_n', 'iris', 256),
    L('room:brood_pit', 'room:keel_w', 'iris', 256, True),
    L('room:keel_w', 'room:approach_s', 'open', 256, True),
    L('room:approach_s', 'room:keel_e', 'open', 256, True),
    L('room:keel_e', 'room:incubator', 'iris', 256, True),
    L('room:brood_pit', 'room:lift', 'open', 384, note='Lift foot (-1536).'),
    L('room:lift', 'room:warrens_s', 'gate', 384, note='Lift head (0): the barracks iris opens with the lever in the '
                                                        'Brood Pit.'),
]

CRIT = ['room:breach', 'room:bow', 'room:warrens_n', 'room:walk_nw', 'room:gal_n1', 'room:crack', 'room:conduit_n',
        'room:walk_ne', 'room:vent_n', 'room:stern', 'room:vent_s', 'room:walk_se', 'room:sinew_stair',
        'room:pumps_e', 'room:arming', 'room:press', 'room:artery_se', 'room:conduit_s', 'room:artery_sw',
        'room:keel_stair', 'room:keel_mid', 'room:ballast', 'room:spore_hold', 'room:ballast', 'room:brood_pit',
        'room:keel_w', 'room:approach_s', 'room:keel_e', 'room:incubator', 'room:keel_e', 'room:approach_s',
        'room:atrium', 'room:reactor_root', 'room:descent', 'room:descent_mouth']

plan = {
    'title': 'D13 The Hive-Ship (L) · hh_d13.blv',
    'subtitle': 'The crashed meteor-ship in the Crown\'s crater: three decks round the reactor atrium. Boss: the '
                'Hierarch, shielded by four throne conduits hunted across the decks. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:breach', 'critical': CRIT,
    'exit': ('room:breach', (-5696, 0)),
    'panels': [('Deck 1, the Hull Deck (0)', -100, 1600), ('Deck 2, the Organ Deck (-768)', -900, -500),
               ('Deck 3, the Keel Deck (-1536) and the Descent', -2400, -1400),
               ('All decks (each deck drawn over the one below)', -2400, 1600)],
    'panel_columns': 2,
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
