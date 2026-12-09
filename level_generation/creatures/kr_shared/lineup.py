#!/usr/bin/env python3
"""In-game line-up of Kore bodies (lane C, C.md section 7), from Hesper's hesper_hive/tools/kc_capture.py.

    kr_shared/lineup.py run <group> [<group> ...]     one game run per map, in a Kore heavy slot (cap 6)
    kr_shared/lineup.py sheet <group> [<group> ...]   the painting's crop left, the game's poses right

A screenshot tour pauses the world (Hesper K7b), so this drives a real-time menu input tour
(game/debug/MenuInputTour.cpp): the HUD off, the party put where it looks at the line (`tp`, falling to the ground),
the family's rows summoned side by side (immobile, `peaceful = true`, three-quarter to the camera) or a placed actor
taken as it is, then every pose: evt.PlayActorClip(actor, clip, 'hold', true) for a living clip (held over the body's own
gait, fliers and swimmers too), evt.KillMapActor for the death
(the engine's own dying and dead clips). Captures land in output/kore/C/lineup/<group>/, the sheet in
output/kore/review/C/lineup_<group>.png.
"""
import argparse
import math
import os
from pathlib import Path
import re
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont
import yaml

REPO = Path(__file__).resolve().parents[3]
ROOT = REPO / 'output/kore/root'
OUT = REPO / 'output/kore/C/lineup'
REVIEW = REPO / 'output/kore/review/C'
SLOT = REPO / 'level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh'
CREATURES = REPO / 'level_generation/creatures'
# Summons join a group of their own: in group 0 they turned hostile despite `peaceful = true` once the console's
# `actor kill` (blamed on the party) had provoked the map's group 0 (stint 8, kr_rind: IsMapActorHostile true).
SUMMON_GROUP = 7701

# group: map, the painting's crop, the camera (x, y, yaw radians, pitch degrees), then either `rows` (monster ids
# summoned in a line `distance` ahead) or `actors` (placed actor indices), and the poses in order. A pose is
# (name, clip or 'kill', seconds to wait before the capture, pitch degrees or None to keep the camera).
GROUPS = {
    # kr_p1.odm (lane O's proof field, Firstleaf's sky and held snow): station B at the west end of the Russetwood's
    # ride (built.json `sites.station_b`), looking east along the ride, a grass corridor 3 cells wide between maples.
    # Summoned rows vanish when killed (no loot), so a walker's death is its Death clip held at its end. Summons are
    # `peaceful = true` (lane E, 17:30): `hostile=false` kept an aggressive row's hostility (the spiders paralysed the
    # party into the defeat screen). The old `turn` keys are no longer read.
    'pruner': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_shared/gardeners/pruner_crop.png',
        label='Pruner A, B, C (12010-12012; 12070-12072 wear B, C, C)',
        camera=(-7168, 19968, 0.0, -9.0), rows=[12010, 12011, 12012], distance=520, gap=120, facing=235,
        poses=[('standing', None, 2.0, None), ('dead', 'kill', 1.0, None), ('fight', 'fight', 1.2, None)],
        fight_distance=520, ground_z=1024, burst=10, picks={'flying (live AI)': 2, 'striking (live AI)': 8},
        # evt.KillMapActor is indoor-only (IndoorWorldRuntime), so outdoors the console's `actor kill` kills them.
        kill_radius=900),
    'hive': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_hung_hive_actor_claude/source/concept_crop.png',
        label='Hung Hive (12560), summoned 512 over the ride (the placed P12 hive stands on the ground until '
              'lane O lifts it with W-10)',
        camera=(-7168, 19968, 0.0, 26.0), rows=[12560], distance=640, gap=0, lift=512, facing=200,
        poses=[('standing', None, 2.0, None), ('hit', 'Hit', 0.25, None), ('falling', 'Death', 0.3, 12.0),
               ('dead', None, 1.6, -12.0)]),
    'rime': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_rime_walker_claude/review/shots/stand_a.png',
        painting_crop=(250, 50, 720, 690), painting_label='no painting: the viewer, skin A',
        label='Rime Walker, Rime Sentry, Rime Colossus (12320-12322; B x 1.15, C x 1.3)',
        camera=(-7168, 19968, 0.0, 2.0), rows=[12320, 12321, 12322], distance=820, gap=240, facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walk2', 0.4, None), ('attack', 'Attack', 0.95, None),
               ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.6, None)]),
    'yeti': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_rind_v5_drift_thaw.webp',
        painting_crop=(735, 285, 1125, 610), painting_label='v_rind_v5 (the Drift thaw)',
        label='Yeti Yearling, Yeti, Silverback Yeti (12330-12332; A x 0.85, C x 1.15)',
        camera=(-7168, 19968, 0.0, 3.0), rows=[12330, 12331, 12332], distance=900, gap=260, facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.4, None),
               ('attack', 'AttackMelee', 0.7, None), ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.8, None)]),
    'weaver': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_weaver_claude/review/shots/stand_a.png',
        painting_crop=(120, 180, 1000, 700), painting_label='no painting: the viewer, skin A',
        label='Frost Weaver, Rime Weaver, Glass Widow (12340-12342; C x 1.15)',
        camera=(-7168, 19968, 0.0, -4.0), rows=[12340, 12341, 12342], distance=640, gap=230, facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walk2', 0.25, None), ('attack', 'Attack', 0.5, None),
               ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.6, None)]),
    # kr_p0.blv (lane D's proof map, places the Pruners for P4): the Glass court's solid south walkway, looking east
    # along it (the court's middle is look-down glass, which a corpse falls through). Summoned rows vanish when
    # killed (as summons do), so the death is the Death clip held at its end, not a kill.
    'pruner_p0': dict(
        map='kr_p0.blv', painting=CREATURES / 'kr_shared/gardeners/pruner_crop.png',
        label='Pruner A, B, C (12010-12012; 12070-12072 wear B, C, C)',
        camera=(-900, 1800, 0.0, -9.0), camera_z=0, rows=[12010, 12011, 12012], distance=360, gap=95,
        facing=235,
        # A body with no loot vanishes when its death ends (no satchel): the corpse is caught 1.0 s after the blow
        # (the Pruner lies on the floor from 0.85 s of its 1.29 s Death).
        poses=[('standing', None, 2.0, None), ('dead', 'kill', 1.0, None), ('fight', 'fight', 0.3, None)],
        fight_distance=700, burst=10, picks={'flying (tier C, live AI)': 1, 'striking (live AI)': 2}),
    'hive_p0': dict(
        map='kr_p0.blv', painting=CREATURES / 'kr_hung_hive_actor_claude/source/concept_crop.png',
        label='Hung Hive (12560), summoned 512 over the Glass court walkway (kr_p1 does not load yet)',
        camera=(-900, 1800, 0.0, 30.0), camera_z=0, rows=[12560], distance=620, gap=0, lift=512, facing=200,
        poses=[('standing', None, 2.0, None), ('hit', 'Hit', 0.25, None), ('falling', 'Death', 0.3, 12.0),
               ('dead', None, 1.6, -12.0)]),
    # kr_rind.blv (lane D, wave 1): the families at the cameras of the Rind's intended views (built.json `views`),
    # summoned in a line ahead; indoors under the Rind's own light. The death is the Death clip held at its end
    # (summons vanish when killed).
    'rind_yeti': dict(
        map='kr_rind.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_rind_v5_drift_thaw.webp',
        painting_crop=(735, 285, 1125, 610), painting_label='v_rind_v5 (the Drift thaw)',
        label='Yeti Yearling, Yeti, Silverback Yeti (12330-12332) in the Drift (kr_rind, view rind_v5)',
        camera=(8192, -1536, 0.1745, 3.0), camera_z=-80, rows=[12330, 12331, 12332], distance=900, gap=260,
        facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.4, None),
               ('attack', 'AttackMelee', 0.7, None), ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.8, None)]),
    'rind_weaver': dict(
        map='kr_rind.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_rind_v4_antenna_field.webp',
        painting_crop=None, painting_label='v_rind_v4 (the Antenna Field)',
        label='Frost Weaver, Rime Weaver, Glass Widow (12340-12342) in the Antenna Field (kr_rind, view rind_v4)',
        # The party invisible, nothing killed: with clear_radius 4000 the party was still paralysed into the defeat
        # screen a few seconds in (debug.immortal stops damage, not conditions; the Glass Widow's web is Paralyze),
        # and killing the whole map (40000) ended in the defeat screen at once. `report` logs each summon's hostility
        # (true even with `peaceful = true` and a group of their own, stint 8).
        camera=(-7424, 0, 3.1416, -4.0), camera_z=176, rows=[12340, 12341, 12342], distance=1000, gap=300,
        facing=210, invisible=True, report=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walk2', 0.25, None), ('attack', 'Attack', 0.5, None),
               ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.6, None)]),
    'rind_rime': dict(
        map='kr_rind.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_rind_v6_rimeworks_foot.webp',
        painting_crop=None, painting_label='v_rind_v6 (the Rimeworks foot)',
        label='Rime Walker, Rime Sentry, Rime Colossus (12320-12322) at the Rimeworks foot (kr_rind, view rind_v6)',
        camera=(-3584, 7296, 0.6981, 2.0), camera_z=176, rows=[12320, 12321, 12322], distance=820, gap=240,
        facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walk2', 0.4, None), ('attack', 'Attack', 0.95, None),
               ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.6, None)]),
    'rind_thawed': dict(
        map='kr_rind.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_rind_v7_thaweds_pocket.webp',
        painting_crop=None, painting_label="v_rind_v7 (the Thawed's pocket)",
        label="The Thawed (12289) and the Koi Serpent A, B, C (12280-12282) in the Thawed's pocket (kr_rind, view rind_v7)",
        # The pool (built.json `pools`: centre (-11264, 8704), radius 1280, top -304, bottom -1024): the koi are
        # summoned with their backs at the surface (stint 7's run summoned them on the pool's floor, unseen).
        camera=(-9856, 8704, 3.1416, -5.0), camera_z=-80, rows=[12280, 12289, 12281, 12282], distance=640, gap=260,
        facing=210, invisible=True, summon_z=-430,
        poses=[('standing', None, 2.0, None), ('swimming', 'Walking', 0.4, None), ('attack', 'Attack', 0.7, None),
               ('hit', 'Hit', 0.3, None), ('dead', 'Death', 1.6, None), ('boss dead', 'Death_Boss', 1.5, None)]),
    # kr_d01.blv (lane D): the two placed Hatch Wardens under the rail's ends (scene actors 9 and 10), seen from the
    # Pressure hall's intended view (d01_v2); killed by evt.KillMapActor (indoors), the corpse stays (a relic drop).
    'warden': dict(
        map='kr_d01.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_d01_v2_pressure_hall.webp',
        painting_crop=None, painting_label='v_d01_v2 (the Pressure hall)',
        label='The Hatch Warden (12109) x 2 under the rail (kr_d01, view d01_v2)',
        camera=(3712, -1280, 0.9076, 12.0), camera_z=0, actors=[9, 10],
        # The body with its relic drop turns into the loot satchel when its 1.3 s Death ends: caught on the way down.
        poses=[('standing', None, 2.0, None), ('charge', 'Charge', 0.9, None), ('hit', 'Hit', 0.2, None),
               ('dying', 'kill', 0.45, None), ('down', None, 0.5, None)]),
    'warden_near': dict(
        map='kr_d01.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_d01_v2_pressure_hall.webp',
        painting_crop=(40, 380, 560, 853), painting_label='v_d01_v2 (the Hatch Warden)',
        label='The Hatch Warden (12109), actor 9 from the side (kr_d01)',
        camera=(3968, -900, 1.5708, 6.0), camera_z=0, actors=[9],
        poses=[('standing', None, 2.0, None), ('charge', 'Charge', 0.9, None), ('hit', 'Hit', 0.2, None),
               ('dying', 'kill', 0.45, None), ('down', None, 0.5, None)]),
    # Wave 1's new and copied bodies on kr_p1 at station B (the pruner's camera), until their own maps are built.
    'arborist': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_shared/gardeners/arborist_crop.png',
        label='Arborist, Senior Arborist, Head Arborist (12020-12022; 12080-12082 wear B, C, C)',
        camera=(-7168, 19968, 0.0, 6.0), rows=[12020, 12021, 12022], distance=1150, gap=330, facing=210, turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.5, None), ('attack', 'Attack', 0.77, None),
               ('throw', 'Throw', 0.3, None), ('hit', 'Hit', 0.25, None), ('dead', 'Death', 1.9, None)]),
    'mister': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_shared/gardeners/mister_crop.png',
        painting_label='b01 (the Mister)',
        label='Mister, Fogger, Rainmaker (12040-12042; C x 1.1), summoned 100 over the ride',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12040, 12041, 12042], distance=700, gap=200, facing=210, lift=100,
        poses=[('flying', None, 2.0, None), ('attack', 'Attack', 0.29, None), ('hit', 'Hit', 0.2, None),
               ('dead', 'Death', 1.5, None)]),
    'sower': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_shared/gardeners/sower_crop.png', painting_label='b01 (the Sower)',
        label='Sower, Broadcast Sower, Drill Sower (12030-12032; C x 1.1; 12090-12092 wear B, C, C)',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12030, 12031, 12032], distance=800, gap=240, facing=210,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.25, None), ('fling', 'Attack', 0.6, None),
               ('hit', 'Hit', 0.12, None), ('dead', 'Death', 1.4, None)]),
    'bloomstag': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_bloomstag_claude/references_hd/concept_crop.png',
        painting_label='b02 (the Bloomstag)',
        label='Bloomstag Hind, Bloomstag, Royal Bloomstag, Fawn (12200-12203) and the White Hart (12209)',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12200, 12201, 12202, 12203, 12209], distance=650, gap=200,
        facing=210,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.3, None), ('attack', 'Attack', 0.42, None),
               ('charge', 'RunAttack', 0.1, None), ('hit', 'Hit', 0.2, None), ('dead', 'Death', 1.4, None)]),
    'mantis': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp', painting_crop=(800, 40, 1130, 440),
        painting_label='b02 (the Orchid Mantis)',
        label='Orchid Mantis, Petal Mantis, Ghost Mantis (12230-12232) and the Pale Lady (12239)',
        camera=(-7168, 19968, 0.0, 3.0), rows=[12230, 12231, 12232, 12239], distance=1000, gap=280, facing=210,
        turn=True,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.3, None), ('attack', 'Attack', 0.5, None),
               ('hit', 'Hit', 0.25, None), ('dead', 'Death', 1.6, None), ('boss dead', 'Death_Boss', 1.6, None)]),
    'griffin': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp', painting_crop=(620, 470, 1180, 940),
        painting_label='b02 (the Pheasant Griffin)',
        label='Pheasant, Hunting, Royal Pheasant Griffin (12260-12262) and the First Griffin (12269)',
        camera=(-7168, 19968, 0.0, 8.0), rows=[12260, 12261, 12262, 12269], distance=1300, gap=380, facing=210,
        turn=True,
        poses=[('flying', None, 2.0, None), ('attack', 'Attack', 0.5, None), ('hit', 'Hit', 0.3, None),
               ('dead', 'Death', 1.5, None), ('boss dead', 'Death_Boss', 1.6, None)]),
    'flowers': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp', painting_crop=(420, 20, 800, 440),
        painting_label='b02 (the Snapdragon)',
        label='Snapdragon A, B, C (12210-12212) and the Snap Pod (12033)',
        camera=(-7168, 19968, 0.0, 3.0), rows=[12210, 12211, 12212, 12033], distance=900, gap=260, facing=210,
        turn=True,
        poses=[('standing', None, 2.0, None), ('spit', 'AttackRanged', 0.33, None), ('hit', 'Hit', 0.3, None),
               ('dead', 'Death', 2.2, None)]),
    'insects': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp', painting_crop=(1130, 40, 1536, 440),
        painting_label='b02 (the Pollinator)',
        label='Pollinator A, B, C, D (12220-12223) and Damselfly A, B, C (12270-12272)',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12220, 12221, 12222, 12223, 12270, 12271, 12272], distance=900,
        gap=170, facing=210, turn=True, lift=120,
        poses=[('flying', None, 2.0, None), ('attack', 'Attack', 0.5, None), ('hit', 'Hit', 0.3, None),
               ('dead', 'Death', 1.4, None)]),
    # Stint 8: the placed bosses and banks at their maps' intended views (built.json `views`, the scene's actor index).
    'archivist': dict(
        map='kr_d02.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_d02_v4_archivists_stack.webp',
        painting_crop=None, painting_label="v_d02_v4 (the Archivist's stack)",
        label='The Archivist (12121), placed actor 0 under the rail (kr_d02, view d02_v4)',
        camera=(11392, -1792, 5.4454, 8.0), camera_z=0, actors=[0],
        poses=[('standing', None, 2.0, None), ('attack', 'Attack', 0.71, None), ('cast', 'Cast', 0.75, None),
               ('hit', 'Hit', 0.2, None), ('dying', 'kill', 0.6, None), ('down', None, 0.6, None)]),
    'bank': dict(
        map='kr_firstleaf.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/p04_decanting_bank.webp',
        painting_crop=None, painting_label='p04 (the Decanting Bank)',
        label='Decanting Bank 1 (12350), placed actor 8 in the West Lawns (kr_firstleaf)',
        camera=(-23500, 12700, 2.50, 2.0), camera_z=1400, actors=[8],
        poses=[('standing', None, 2.0, None), ('decant', 'Decant', 0.75, None), ('hit', 'Hit', 0.2, None),
               ('dying', 'kill', 0.6, None), ('down', None, 0.8, None)],
        kill_radius=1300),
    'islandback': dict(
        map='kr_firstleaf.odm', painting=CREATURES / 'kr_islandback_claude/source/concept_crop.png',
        painting_label='first_v9 (the Islandback)',
        label='The Islandback (12299), summoned at the Lilymere view (kr_firstleaf; not placed yet)',
        camera=(9472, -17920, 0.0349, 2.0), camera_z=1200, rows=[12299], distance=2600, gap=0, facing=90,
        invisible=True,
        poses=[('standing', None, 2.0, None), ('wading', 'Swim', 0.4, None), ('bite', 'Bite', 0.55, None),
               ('hit', 'Hit', 0.25, None), ('dead', 'Death_Boss', 1.5, None)]),
    'queen': dict(
        map='kr_d05.blv', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/v_d05_v4_royal_cell.webp',
        painting_crop=None, painting_label='v_d05_v4 (the Royal cell)',
        label='The Comb Queen (12229), placed actor 7 (kr_d05, view d05_v4)',
        camera=(13056, 0, 0.0, 12.0), camera_z=0, actors=[7],
        poses=[('flying', None, 2.0, None), ('attack', 'Attack', 0.875, None), ('hit', 'Hit', 0.2, None),
               ('dying', 'kill', 0.7, None), ('down', None, 0.6, None)]),
    # Wave 2's copies (C-23 to C-26, helper C2, stint 7) on kr_p1 at station B.
    'treant': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp',
        painting_crop=(0, 450, 380, 950), painting_label='b02 (the Blossom Treant)',
        label='Blossom Treant A, B, C (12240-12242) and Russet Treant A, B, C (12410-12412)',
        camera=(-7168, 19968, 0.0, 8.0), rows=[12240, 12241, 12242, 12410, 12411, 12412], distance=1700, gap=360,
        facing=200,
        poses=[('standing', None, 2.0, None), ('attack', 'Attack', 0.55, None), ('hit', 'Hit', 0.25, None),
               ('dead', 'Death', 1.3, None)]),
    'unicorn': dict(
        map='kr_p1.odm', painting=REPO / 'level_generation/projects/web_world2/kore/site/art/b02_spring_stock.webp',
        painting_crop=(330, 470, 690, 930), painting_label='b02 (the Ribbon Unicorn)',
        label='Ribbon Unicorn, Banded Unicorn, Herd Sire (12250-12252; C x 1.12)',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12250, 12251, 12252], distance=900, gap=280, facing=210,
        poses=[('standing', None, 2.0, None), ('walking', 'Walking', 0.3, None), ('attack', 'Attack', 0.4, None),
               ('cast', 'Cast', 0.5, None), ('hit', 'Hit', 0.25, None), ('dead', 'Death', 1.4, None)]),
    'couatl': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_couatl_claude/review/shots/stand_couatl_a.png',
        painting_crop=(150, 60, 800, 600), painting_label='no painting: the viewer, skin A',
        label='Plumed Couatl, Sun Couatl, Feathered Elder (12300-12302; C x 1.15)',
        camera=(-7168, 19968, 0.0, 4.0), rows=[12300, 12301, 12302], distance=900, gap=300, facing=210,
        poses=[('standing', None, 2.0, None), ('walking', 'Walk', 0.3, None), ('attack', 'Attack', 0.5, None),
               ('cast', 'Cast', 0.5, None), ('hit', 'Hit', 0.25, None), ('dead', 'Death', 1.4, None)]),
    'seedlight': dict(
        map='kr_p1.odm', painting=CREATURES / 'kr_seedlight_claude/review/shots/stand_seedlight_a.png',
        painting_crop=(150, 60, 800, 600), painting_label='no painting: the viewer, skin A (no additive glow)',
        label='Seedlight, Pollen Light, Corona Seedlight (12310-12312) and the amber Ember Seedlight (12490)',
        camera=(-7168, 19968, 0.0, 8.0), rows=[12310, 12311, 12312, 12490], distance=330, gap=110, facing=210,
        lift=120,
        poses=[('flying', None, 2.0, None), ('attack', 'Attack', 0.3, None), ('hit', 'Hit', 0.2, None),
               ('dead', 'Death', 0.5, None)]),
}


def summon_line(group):
    x0, y0, yaw, _ = group['camera']
    forward = (math.cos(yaw), math.sin(yaw))
    side = (-math.sin(yaw), math.cos(yaw))
    rows = group['rows']
    width = group['gap'] * (len(rows) - 1)
    facing = round((math.degrees(yaw) + group.get('facing', 200)) % 360)
    lines = []
    for slot, monster in enumerate(rows):
        lateral = -width / 2 + slot * group['gap']
        x = round(x0 + forward[0] * group['distance'] - side[0] * lateral)
        y = round(y0 + forward[1] * group['distance'] - side[1] * lateral)
        lift = group.get('lift', 0)
        # `summon_z`: an absolute height instead of the floor's (swimmers at the water's surface: the pool's floor
        # is 720 under it, where nothing shows from the bank).
        ground = (str(group['summon_z']) if 'summon_z' in group
                  else f'(evt.FloorHeight({x},{y},{group.get("camera_z", 6000) + 200}) or 0)')
        lines.append(f'lua local z={ground}+{lift} '
                     f'local n,ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z=z,'
                     f'yawDegrees={facing},peaceful=true,group={SUMMON_GROUP}}} assert(n==1) evt.SetActorImmobile(ids[1],true) '
                     + f'evt.SetMapVar(\'krl_{slot + 1}\',ids[1]+1)')
    return lines


def actor_refs(group):
    """Lua expressions of the group's actor indices."""
    if 'actors' in group:
        return [str(index) for index in group['actors']]
    return [f"(evt.GetMapVar('krl_{slot + 1}')-1)" for slot in range(len(group['rows']))]


def tour(name):
    group = GROUPS[name]
    directory = OUT / name
    directory.mkdir(parents=True, exist_ok=True)
    x, y, yaw, pitch = group['camera']
    z = group.get('camera_z', 4000)
    steps = [{'console': 'render hud off'}, {'console': f'tp {x} {y} {z} {yaw} {pitch}'}, {'wait': 4.0}]
    if group.get('invisible'):
        # The party's Invisibility buff: no monster notices it (debug.immortal stops damage, not paralysis; on kr_rind
        # the console's `actor kill` itself ended in the defeat screen, stint 8).
        steps.insert(1, {'console': 'config set invisible true'})
    if 'clear_radius' in group:
        # The map's own monsters near the camera die first: placed Frost Weavers paralysed the party into the
        # defeat screen, which every capture then showed (stint 7's Rind rerun).
        steps += [{'console': f'actor kill {group["clear_radius"]}'}, {'wait': 2.0}]
    if 'rows' in group:
        steps += [{'console': line} for line in summon_line(group)]
    refs = actor_refs(group)
    for pose, clip, wait, new_pitch in group['poses']:
        if new_pitch is not None:
            steps.append({'console': f'tp {x} {y} {z} {yaw} {new_pitch}'})
        if clip == 'fight':
            # Hostile copies close in and strike the (immortal) party: the real AI's flight and attack clips. A
            # held scripted clip does not reach a flier with an active AI (2026-12-05), so attacks are caught live.
            fight = group.get('fight_distance', 260)
            fx, fy = x + math.cos(yaw) * fight, y + math.sin(yaw) * fight
            side = (-math.sin(yaw), math.cos(yaw))
            for slot, monster in enumerate(group['rows']):
                lateral = (slot - (len(group['rows']) - 1) / 2) * group['gap']
                steps.append({'console': f'actor spawn {monster} 1 {round(fx - side[0] * lateral)} '
                                         f'{round(fy - side[1] * lateral)} {group.get("ground_z", z) + 40}'})
            steps.append({'wait': wait})
            for burst in range(group.get('burst', 8)):
                steps += [{'capture': f'{name}_{pose}_{burst + 1}'}, {'wait': 0.15}]
            continue
        if clip == 'kill' and 'kill_radius' in group:
            steps.append({'console': f'actor kill {group["kill_radius"]}'})
        elif clip == 'kill':
            steps.append({'console': 'lua ' + ' '.join(f'evt.ClearActorPresentation({r}) evt.KillMapActor({r})'
                                                       for r in refs)})
        elif clip:
            # overMotion true (lane E, 17:30): the held clip shows over a flier's or swimmer's own gait too.
            steps.append({'console': 'lua ' + ' '.join(f'evt.PlayActorClip({r},[[{clip}]],[[hold]],true)'
                                                       for r in refs)})
        steps += [{'wait': wait}, {'capture': f'{name}_{pose}'}]
        if group.get('report'):
            steps.append({'console': 'lua ' + ' '.join(f"print('KRL {pose}', {r}, evt.IsMapActorHostile({r}))"
                                                       for r in refs)})
        if clip and clip not in ('kill', 'Death'):   # a held death stays down for the next capture
            steps += [{'console': 'lua ' + ' '.join(f'evt.ClearActorPresentation({r})' for r in refs)},
                      {'wait': 0.6}]
    path = directory / 'tour.yml'
    path.write_text(yaml.safe_dump({'output_dir': str(directory), 'exit': True, 'steps': steps}, sort_keys=False))
    return path, sum(s.get('wait', 0) for s in steps)


def run(names):
    by_map = {}
    for name in names:
        by_map.setdefault(GROUPS[name]['map'], []).append(name)
    for map_name, group_names in by_map.items():
        for name in group_names:
            path, seconds = tour(name)
            directory = path.parent
            x, y, yaw, _ = GROUPS[name]['camera']
            record = directory / 'run.log'
            start = time.time_ns()
            with record.open('w') as stream:
                subprocess.run([SLOT, '6', REPO / 'tools/run_game.sh', '--isolated', f'kore_c_lineup_{name}_{int(time.time())}',
                                '--binary', REPO / 'output/kore/bin/openyamm', '--assets', ROOT, '--world', 'kore',
                                '--map', map_name, '--position', str(x), str(y), str(GROUPS[name].get('camera_z', 4000)),
                                '--yaw-radians', str(yaw),
                                '--pitch-degrees', '0',
                                '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={path}',
                                '--warmup', '3', '--seconds', str(int(seconds + 30))],
                               cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream, stderr=stream)
            found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
            if found and (Path(found[1]) / 'game.log').exists():
                (directory / 'game.log').write_bytes((Path(found[1]) / 'game.log').read_bytes())
            shots = [directory / (f'{name}_{pose[0]}_1.png' if pose[1] == 'fight' else f'{name}_{pose[0]}.png')
                     for pose in GROUPS[name]['poses']]
            missing = [s.name for s in shots if not s.exists() or s.stat().st_mtime_ns < start]
            print(name, 'captured', len(shots) - len(missing), 'missing', missing, flush=True)


def font(size):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default()


def sheet(name):
    group = GROUPS[name]
    height = 540
    painting = Image.open(group['painting']).convert('RGB')
    if 'painting_crop' in group:
        painting = painting.crop(group['painting_crop'])
    painting = painting.resize((round(painting.width * height / painting.height), height), Image.LANCZOS)
    tiles = []
    frames = []
    for pose, clip, _, _ in group['poses']:
        # A fight burst: the frames named in the group's `picks` {label: frame} (read the burst first), else its first.
        if clip == 'fight':
            frames += [(label, f'{name}_{pose}_{k}') for label, k in group.get('picks', {'fight': 1}).items()]
        else:
            frames.append((pose, f'{name}_{pose}'))
    for pose, frame in frames:
        shot = Image.open(OUT / name / f'{frame}.png').convert('RGB')
        w, h = shot.size
        crop = (round((w - 1350 * w / 1600) / 2), round((h - 900 * h / 900) / 2), 0, 0)
        shot = shot.crop((crop[0], 0, w - crop[0], h))   # the middle 1350 by 900 (PLAN.md rule 13)
        shot = shot.resize((round(shot.width * height / shot.height), height), Image.LANCZOS)
        tiles.append((pose, shot))
    width = painting.width + sum(t.width for _, t in tiles) + 8 * len(tiles)
    image = Image.new('RGB', (width, height + 34), (14, 14, 16))
    draw = ImageDraw.Draw(image)
    draw.text((8, 7), f'{group["label"]}: painting left, game right ({group["map"]}, HUD off)',
              fill=(235, 232, 225), font=font(18))
    image.paste(painting, (0, 34))
    if 'painting_label' in group:
        draw.rectangle((0, 34, 12 + 10 * len(group['painting_label']), 60), fill=(0, 0, 0))
        draw.text((6, 37), group['painting_label'], fill=(240, 235, 225), font=font(16))
    x = painting.width + 8
    for pose, tile in tiles:
        image.paste(tile, (x, 34))
        draw.rectangle((x, 34, x + 12 + 11 * len(pose), 60), fill=(0, 0, 0))
        draw.text((x + 6, 37), pose, fill=(240, 235, 225), font=font(18))
        x += tile.width + 8
    REVIEW.mkdir(parents=True, exist_ok=True)
    out = REVIEW / f'lineup_{name}.png'
    image.save(out)
    print('SHEET', out, image.size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=('run', 'sheet', 'tour'))
    parser.add_argument('groups', nargs='+', choices=list(GROUPS))
    args = parser.parse_args()
    if args.action == 'run':
        run(args.groups)
    elif args.action == 'tour':
        for group_name in args.groups:
            print(tour(group_name))
    else:
        for group_name in args.groups:
            sheet(group_name)
