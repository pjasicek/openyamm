# Xeen ground items in 3D (2026-11-20)

The Xeen world's own item icons (`xeen_item_*`, the [Xeen icon project](../../ui/xeen_item_icons/)) as 3D models
lying on the ground, so no Xeen item draws the missing-model placeholder
([behaviour](../../../devdocs/GROUND_ITEMS_3D_BEHAVIOUR.md) §2). Owner: lane A2 (data and balance). The route is
MM9's ([items_mm9_claude](../items_mm9_claude/README.md)): Blender components, Codex paint + material mask over grey
guides, registration and a mask-driven PBR bake; no Meshy.

## Status

**Done (2026-11-20): 39 designs built, textured and installed, 41 icons bound** in
`assets_dev/worlds/xeen/world_items/items.yml` (39 models in `assets_source/worlds/xeen/world_items/models/`, every
one 0 inverted closed parts, `ledger.json`; 2 icons reuse engine models; 7 of the models are lane S's Meshy statuettes
and dolls, below). Every Codex painting registered (six with one view left out by the bake's tolerance: the widget's
top mask, the bridles' front and back, the top view of the Might, Endurance and Lord Xeen Dolls).

**Scope change (the user, 2026-11-20): ground models only for quest items.** The new weapon bases (katana, scimitar,
flamberge, naginata, glaive, great axe, flail) and the artifacts (12500-12506, 12510, 12511, 12522, 12524-12528,
12530) are dropped or reskinned onto MM6-MM8 items with engine models: route `dropped`, not bound (the katana, already
installed, was removed again). Their builds and paintings stay in `work/` and `codex_tex/` (23 designs, all painted),
should one come back. Barok's Pendant (x12523) stays: it is now quest item 12152.

In game (X1 Vertigo Meadows, `scripts/ingame_check.py`, 60 quest items, one per icon the quest items use, on the
meadow east of the town; `review/ingame/0*.png`, `review/ingame/game.log`): no load error; placeholders only for the 7
Meshy items below and for 12524-12527 (Holy Book, Chalice, Songbird, Jewel of Ages), which items.txt still flags Quest
with their own icons until A2's reskin lands. Rerun after the Meshy installs (`review/ingame_meshy7/0*.png`, close
shots of the seven, HUD off; `review/ingame_meshy7/game.log`): no placeholder at all, the seven stand on their feet or
plinths beside the bell, the chalice and the raven.

**Armour ladder, sets 1-10 (2026-12-01, DECISIONS U-20): 30 designs built, installed and bound** (x12600-x12629,
one per item; `classify.py` reads `tools/xeen/armour_art.yml` read only, `source: armour_contrib`). The
contributor's HD originals (`assets_source/worlds/xeen/armour_contrib/`) are the design paintings and masters; the
x2 icons are only the paint brief's colour reference. Every model 0 inverted closed parts and no open parts.
- **Body armour (10), route `relief`:** the engine's accepted icon relief (`items_claude/scripts/build_icon_relief.py`,
  template `armour`: plate, concave back, dome 0.22, rolled 3 degrees) by `scripts/build_relief.py`: outline from the
  original resampled to the x2 icon's 206 px, base colour the original at 4x (1024 canvas, colours pushed outward),
  808-1,157 triangles, length 120.5 (the icon rule x 1.3, as the engine and MM9 armour). Review
  `review/final_armour_relief.png`.
- **Helms and boots (20), route `meshy`:** no Codex master (the originals are already HD three-quarter paintings on
  transparent backgrounds): `meshy_masters.py armour` centres each on a square canvas as `00_three_quarter.png`, then
  Meshy Smart Topology untextured, 20 x 5 = **100 credits, no retry** (approved cap 150; receipts in
  `meshy/creature_3d_progress.json`, lease limit 185 with lane S's 35). Every shape right first time (clay
  `review/plain_armour_meshy.png`). `stand_meshy.py` with `settle` (new) rests each on its stable convex-hull face
  nearest to facing down instead of Meshy's lowest point: the tricorn (x12625, 34 degrees) lies on brim and ribbon
  instead of floating on the ribbon, the turban 28, the Wanderer's hood 18, others 0-8; the Frostbound fur hat
  (x12628, 41, `settle_limit: 45`) lies back on its fur rather than standing on the veil's point and tassels. Lengths:
  the icon width x 0.9 (48-65). 2,412-3,087 triangles. Paint + mask bake with the family's classes (helm, boots), 20
  Codex paintings first try; one corrective repaint each (v2 briefs `CODEX_BRIEF_paint_v2.md`) for x12613 (Codex
  painted the gaps between the glass shards black), x12628 (front view off its guide, lapis band faint), x12610 and
  x12616 (front off its guide; v1 kept winning registration, so their fronts come from the side views). Review
  `review/final_armour_meshy_a.png`, `_b.png`, `review/final_armour_meshy_fix.png`.
- In game (X1 Vertigo Meadows, `scripts/ingame_check.py --armour`, all 30 dropped; `review/ingame_armour/0*.png`,
  `review/ingame_armour/game.log`): no placeholder, no load error; helms and boots stand, body armour lies flat.
- Cycles review renders of x12613 (and slightly x12628) show black facets on Meshy's thin overlapping shard and fur
  slabs; the baked base colour has none, the normals agree with the winding, and in game the hat shows none: a
  render-only artefact.
- Writes into `assets_dev/worlds/xeen/world_items/items.yml` and `ledger.json` now go through a temporary file and a
  rename (`install_xeen.py`, `tools/item_model_shapes.py`): the files are hard-linked into output snapshots, and the
  first install of this pass wrote through to 109 snapshot copies (restored to HEAD).

**Second delivery, D-247 Q8 (2026-12-08, DECISIONS U-21): 70 designs built, installed and bound** (one per item:
armour sets 11-15 x12630-x12644, the accessories x12700-x12783 and the artifacts and relics x12800-x12813;
`classify.py` reads `tools/xeen/armour_art.yml` sets 11-15 and its `accessories` list read only, sources
`armour_contrib` and `accessories_contrib`). 141 bindings in `assets_dev/worlds/xeen/world_items/items.yml`, every
model 0 inverted closed parts. Binding length: the icon rule (x 0.9), body armour x 1.3.
- **Relief (22):** body armour x12630/33/36/39/42 (template `armour`, 120.5), small shields x12710-x12714 (67.5) and
  large shields x12720-x12724, x12806, x12807 (113-124; template `shields`), amulets x12760-x12763, x12800 (39.6,
  template `amulets`). `build_relief.py` now takes the template from the design (`relief_template`, designs.py) and
  the icon's longest opaque side; textures capped at 1024 (`TEXTURE_MAX`; the large shields came out at 2048 first).
  Review `review/final_d247_relief_a.png` (its belt row is superseded, below), `_b.png`, `_c.png`.
- **Meshy (33), Smart Topology untextured, 38 jobs = 190 credits, all SUCCEEDED** (receipts in
  `meshy/creature_3d_progress.json`; 325 credits over all passes; lease limit 450, history in
  `credit_limit_history`; the user lifted the cap for this pass, "U-21, the user 2026-12-08: no cap, best result").
  - Helms and boots of sets 11-15 (10): the originals centred as masters, as sets 1-10. Settled 0-28 degrees; the
    Prismatic Helmet (x12643) stands upright (its settle, 86.6 degrees onto the plume, is over the limit).
  - Gauntlets (7, x12700-x12704, x12804, x12805): `lay` (new): laid down painted side up, fingers to +Y, then
    settled (5-31 degrees).
  - Cloaks (8, x12730-x12735, x12802, x12803): `meshy_masters.py cloak` (new) has Codex paint a master of the cloak
    folded into a solid stack seen 35 degrees from above (the originals are worn capes, which Meshy cannot lay
    down). Five of the eight first came as hollow turban rings; a second master from higher up and a v2 job each
    (`meshy_masters.py request --v2 <d>`, `design_overrides.yml` `meshy_job: <d>_st_v2`; 25 credits) made them solid
    stacks. Clay `review/plain_d247_cloaks_v2.png`.
  - **Moved to Meshy (quality first, allowed by the budget change):** the artifact rings Aether, Panacea and Marrow
    (x12811-x12813, from the Blender ring builder): their paintings are sculpted settings (claws, a rose, a cage of
    bone) that components cannot carry. `lay: flat` (new: the thinnest principal axis turned up, then settled,
    `settle_limit` 60). The belts x12740-x12743 and Equinox x12801 (from relief): their originals are oblique loops
    with pouches and charms, which read as flat pictures on a relief; Meshy gives a lying loop with the pouches
    modelled (settled 6-24 degrees). Clay `review/plain_d247_belts.png`.
  - Panacea (x12812): Meshy left one orange stone lying loose in the finger hole; `stand_meshy.py` `drop_inside`
    (new, spheres in the stood frame, applied after the settle) removes it.
  - Review `review/final_d247_helms_boots.png`, `_gauntlets.png`, `_cloaks.png`, `_belts.png`, `_rings.png`; clay
    `review/plain_d247_meshy_a.png`, `_b.png`, `_c.png`.
- **Blender (15):** rings x12750-x12753 (`ring_xeen`, new: a copper band; a pearl held by four claws with swept
  shoulders; an oval ruby bezel with two emeralds; a signet box), Wakazashi x12770-x12773, Whisper x12809, Malice
  x12810 (`auto_weapon`, family sword, 116.1; the Veteran's openwork guard read as a lathed 21-unit disc, so
  `guard_span: [148, 168]` in `design_overrides.yml`), Nunchakas x12780-x12783 and Harmony x12808 (`nunchakas`, new:
  two sticks lying side by side, joined by a rope sweep or a chain arc, bands, knobs and a medallion per design).
  Review `review/final_d247_rings.png`, `review/final_d247_weapons.png`; clay `review/plain_d247_blender_a.png`, `_b.png`.
- **Codex paint:** 48 paintings. The image filter refused the four Wakazashi ("violence") and the Reinforced
  Nunchakas ("illicit"); `xitem.py` neutral briefs (new words: wakazashi -> decorative, nunchakas -> pair of wooden
  rods) painted x12770, x12771 and x12781. The Veteran Wakazashi (x12772) was refused twice, the neutral brief too,
  and the Master Wakazashi's (x12773) neutral painting came with no usable mask half: both are painted by
  `icon_paint.py` from the x2 icon (`cord_grip_below`, new: metal above the split, cloth below except gold;
  split 0.66 and 0.62 so the guards stay metal). The Leatherbound Gloves' (x12700) painting came on an 887x1774
  canvas, resampled to 1536x2048 as `paint_mask_raw_v2.png` (raw in `superseded/`). One view left out by
  registration (bake tolerance) on x12634 (left, right), x12643 (front), x12700, x12702, x12704, x12805 (top),
  x12703 and x12742 (front), x12735 and x12813 (left); the final renders show no gap.
- In game (X1 Vertigo Meadows, `scripts/ingame_check.py --d247`, all 70 dropped; `review/ingame_d247/0*.png`): no
  placeholder, no load error, no "has no 3D model" line. Shields, belts, amulets, rings, Wakazashi and Nunchakas lie
  flat; helms, boots and gauntlets rest on the ground; the cloaks lie as folded stacks. Part of the long rows lies in
  a patch of tall grass, so `13-`..`16-` show some of them only partly.

**Armour sets 16-20 (2026-12-10, DECISIONS U-22): 15 designs built, installed and bound** (x12645-x12659: Sunforged,
Argent Vanguard, Crimson, Verdant Sovereign, Celestial Aegis; `classify.py` ARMOUR sets 16-20 from
`tools/xeen/armour_art.yml`, read only). 156 bindings, every model 0 inverted closed parts.
- **Relief (5):** body armour x12645/48/51/54/57 (template `armour`, 766-842 triangles, 119.9-120.5). Review
  `review/final_u22_relief.png`.
- **Meshy (10), Smart Topology untextured, 10 jobs = 50 credits, all SUCCEEDED first time, no retry** (receipts in
  `meshy/creature_3d_progress.json`; 375 credits over all passes, lease limit 450 unchanged). Helms and boots from the
  originals centred as masters; settled 0-30 degrees (the Argent Vanguard Helmet x12649 30, rests on its gorget),
  2,607-3,260 triangles. Clay `review/plain_u22_meshy.png`.
- **Codex paint:** 10 paintings, two fixed. x12655 (Verdant Sovereign Helmet) left the top cell empty: a v2 repaint
  (`CODEX_BRIEF_paint_v2.md`); its mask drew eye slits and plate seams white, which the mask classes refuse, so the
  near-white mask pixels became metal red (original in `superseded/paint_mask_raw_v2_original.png`). x12656 (Verdant
  Sovereign Boots) came on an 887x1774 canvas whose masks did not register and masked the emerald plates as leather:
  the resampled v1 and v1 are in `superseded/`, and a v3 repaint (`CODEX_BRIEF_paint_v3.md`, emerald plates metal)
  is the only raw. One view left out by registration on x12649 (front, right masks), x12652 (left mask), x12653
  (top mask) and x12658 (left and right); the final renders show no gap. Review `review/final_u22_meshy_a.png`,
  `_b.png`, `review/final_u22_meshy_fix.png` (x12655, x12656).
- In game (X1 Vertigo Meadows, `scripts/ingame_check.py --u22`, all 15 dropped; `review/ingame_u22/0*.png`,
  `review/ingame_u22/game.log`): no placeholder, no load error, no "has no 3D model" line; helms and boots stand, body
  armour lies flat (the Sunforged and Crimson plates partly in tall grass).
- Open boot shafts (x12650 left boot, x12653) are painted dark inside, as Codex painted the openings.

**Third delivery (2026-12-11, D-249 Q8): 35 designs built, installed and bound** (bardiches x12830-33, flamberges
x12840-42, glaives x12850-53, katanas x12860-64, naginatas x12870-73, staves x12880-83, artifacts and relics
x12814-23, and the Xeen Slayer Sword x12500 from its own new picture; the slings are not part of it). `classify.py`
adds the kinds to `ACCESSORY_KINDS`, `ACCESSORY_BUILDERS` (x12881) and `MESHY_ACCESSORIES`; a contributed design now
wins over the icon project's manifest entry of the same name, so x12500 moved from dropped to blender with its new
source. 191 bindings, every model 0 inverted closed parts.
- **Blender `auto_weapon` (29):** every id but the five Meshy ones and x12881, x12500 included. Three ornate guards
  were lathed into a round disc by the guard search: `design_overrides.yml` `guard_span` rows for x12500, x12816 Axiom
  and x12820 Destiny build them as slabs. Clay `review/plain_u22w_a.png`, `_b.png`, `_c.png`,
  `review/plain_u22w_guards.png`.
- **`nunchakas` three rods in a line (1):** x12881 Three-Section Staff (`build_xeen.py` `three_section`, spec
  `line: True`: three banded rods along +Y joined by eye rings and short straight chains).
- **Meshy (5), Smart Topology untextured, 5 jobs = 25 credits, all SUCCEEDED first time, no retry:** x12818
  Tidebreaker, x12819 Silverbough, x12823 Cataclysm, x12882 Amberbark Staff, x12883 Astral Conduit Staff (400 credits
  over all passes, limit 450). Long Meshy shapes take `lay: long` (`designs.py` for the spear, staff, sword, sword2h
  and axe2h families; `stand_meshy.py` puts the principal axis on +Y and the thinnest on +Z, then settles). Clay
  `review/plain_u22w_meshy.png`.
- **Codex paint:** 35 paintings, three fixed with one corrective repaint each (`CODEX_BRIEF_paint_v2.md`, v1 in
  `superseded/`): x12840 Flamberge came on an opaque white background (a flat pale blade), x12863 Master Katana on an
  887x1774 canvas, x12819 Silverbough with a dark shaft. Both Silverbough paintings drew the shaft far thicker than
  the model's, so its top view (the face that lies upward) never registered: its raw is now `scripts/icon_paint.py`
  (rule `vine_leaves_gems`: pale shaft and green vine matte, violet and teal gems), the Codex v2 in `superseded/`.
  Views left out by registration: top on x12821, x12822, x12823, x12872, x12873 (the sides carry it; the above renders
  show no gap), several on x12882 and x12883, back mask on x12880. Masks: the x12833 and x12852 hafts are masked gem
  (dark lacquer), accepted. Review `review/final_u22w_a.png` (bardiches, flamberges, axes and swords), `_b.png`
  (katanas, staves), `_c.png` (glaives, naginatas, polearm artifacts), `review/final_u22w_fix.png` (x12840, x12819,
  x12863 after the fixes).
- In game (X1 Vertigo Meadows, `scripts/ingame_check.py --u22w`, all 35 dropped as long items;
  `review/ingame_u22w/0*.png`, `review/ingame_u22w/game.log`): no placeholder, no load error, no "has no 3D model"
  line; all lie flat, part of them in a patch of tall grass.

**Fourth delivery, U-24 / D-255 (2026-12-17): 12 of 23 designs built, installed and bound; the 11 Meshy designs
wait for the Meshy plan** (armour sets 21-22 x12660-x12665, the great maces x12790-x12793, the artifacts and relics
x12550-x12561 and Concordia x12521; `classify.py` reads `tools/xeen/armour_art.yml` sets 21-22 and its D-255
`accessories` rows read only: new kinds `great_mace` (family mace, auto_weapon; the two artifact maces in
`MESHY_ACCESSORIES`) and `armor`, `helm`, `boots`, which take the ladder's lengths). 203 bindings, every installed
model 0 inverted closed parts, `item_model_shapes.py --check` current; cooked for desktop (install) and Android
(`tools/cook_models.py --profile android --only 'worlds/xeen/world_items/models/*'`, 20 textures); `cook_models.py
--verify` reports nothing under `worlds/xeen` (its 270 problems are missing Android textures of engine models).
- **Relief (8):** x12660 Adamantine Paragon Plate, x12663 Volcanin Plate and the artifact body armour x12554 Shogun,
  x12555 Dominion, x12556 Silent Lotus Garb, x12557 Midnight, x12558 Warbound, x12559 Galvanus (template `armour`,
  747-1,204 triangles, 120.5). Review `review/final_u24_relief.png`.
- **Blender `auto_weapon` (4):** x12790 Great Mace, x12791 Heavy Morningstar, x12792 Dwarven Pulverizer, x12793
  Sovereign Greatmace (1,896-4,148 triangles, 191.7-234.0 long). auto_weapon read every head's shape, so no Meshy;
  but its default head (a slab of the icon's outline 0.7 shafts thick) read as a flat cut-out, so `build_xeen.py` has
  three new design options (`design_overrides.yml`): `head_flanges: 3` (the head's outline as three thin slabs turned
  60 degrees apart about the shaft, six flanges round a lathed core at 60 % width; x12790, x12793), `head_ball` (a
  ball where the spikes erode away, 25 cone spikes out to the outline's reach; x12791) and `settle_long` (turned
  about X so the lower hull's edge under the vertex mean is level: the mace lies on its head and butt instead of
  floating at the butt; 1.3-10.2 degrees); x12792 is `family: hammer2h` (a block head as thick as the hammer
  family's). Codex paint 4/4 first try, every view registered. Clay `review/plain_u24_maces.png`, review
  `review/final_u24_maces.png`.
- **Meshy (11), not built: 0 credits spent.** Masters (the originals centred, `meshy_masters.py armour`; sheet
  `review/master_u24_meshy.png`) and the requests `meshy/requests/<d>_st_v1.json` are ready for x12661, x12662,
  x12664, x12665, x12552, x12521, x12553, x12560, x12561 (helms and boots) and x12550, x12551 (`lay: long`; `mace`
  is now in `designs.py` LONG_FAMILIES). The lease was claimed with limit 500 (`credit_limit_history`), but Meshy
  refused the first four submissions with HTTP 402 "Task creation on the free plan is no longer supported" (the
  primary account still holds 5,102 credits; the last successful jobs in the repository are of 2026-12-12). No task
  was created and nothing was charged; the four refused receipts were removed so the same job names can be
  submitted. To resume once the plan is renewed: claim (`--budget 500`), submit and download the eleven jobs as in
  "How to rerun" step 3, `stand_meshy.py`, `pipeline.py`, `install_xeen.py`, the Android cook and `--u24` again.
- The paint briefs of the four maces saw the original on a black box (`xitem.py reference` keys a magenta
  background; `meshy_masters.py armour <d>`, which D-249 ran first, centres the transparent original): the paintings
  match the originals' colours and registered, so they stay; `design_painting.png` was rewritten afterwards.
- In game (X1 Vertigo Meadows, `scripts/ingame_check.py --u24`, all 23 dropped, `build/game/openyamm` of
  2026-12-17; `review/ingame_u24/0*.png`, `review/ingame_u24/game.log`): no load error; "has no 3D model" and the
  placeholder only for the 11 Meshy designs. The reliefs lie flat; the maces lie on head and butt. The long rows are
  150 apart, so the Pulverizer lies under the Sovereign Greatmace's head there; close and top shots in
  `review/ingame_u24/close/`, `top/`, and the Pulverizer and Great Mace dropped alone in `single/` (tours
  `tour_close.yml`, `tour_top.yml`, `tour_single*.yml`). The Pulverizer's gold head reads darker brown in game than
  in Cycles, under the meadow's grass.

## Routes (routes.tsv, classification.json)

236 designs (`x<file suffix>`): the 64 icons of the first pass, the armour ladder's 30, D-247 Q8's 70, U-22's 15,
D-249's 35 (x12500 was already counted, dropped, before its new picture) and D-255's 23;
the seven base icons (katana, scimitar, flamberge, naginata, glaive, great axe, flail) serve every tier of their weapon.

| Route | Designs | What |
|---|---:|---|
| blender | 81 | `build_xeen.py`: `auto_weapon` from the icon silhouette (wand, whistle, emerald handle, the six Wakazashi, D-249's 29 weapons, artifacts and the Xeen Slayer Sword, D-255's four great maces), `rock` (10: stones, rocks, melon, tribble, scarab), `outline_slab` (3: sigil, golem stone, root), sphere, disc, book, amulet, upright vessels (jar, bell), custom builders (coin, crystals, widget, magnifying glass, two soul boxes, cube, two bridles, scepter, four `ring_xeen` rings, five `nunchakas`, the Three-Section Staff) |
| reuse | 2 | Ligono's Skull -> `engine/world_items/models/item_skull.glb`, Golden Dragon Statuette -> `item_statuet5.glb` (the engine bindings' lengths) |
| meshy | 86 | Sculptural, lane S's 7 (below), the armour ladder's 30 helms and boots (sets 1-10 and 16-20), D-247's 33 (helms, boots, gauntlets, cloaks, belts, three artifact rings), D-249's 5 polearms and staves and D-255's 11 (not built yet: Meshy's plan): Meshy Smart Topology shapes stood up by `stand_meshy.py`, then the same paint + mask bake |
| dropped | 22 | Not quest items (scope change above): built and painted, not installed or bound |
| relief | 45 | Body armour (28), shields (12), amulets (5): engine icon relief from the HD original (`build_relief.py`, template per design) |

Binding length: the icon's longest opaque side in logical pixels x 0.9 (MM9's rule); the standing items (jar, bell,
the Meshy statuettes and dolls) take the icon's width, so they stand about as tall as the icon shows them.

### Meshy designs (lane S), installed and bound

x12349 Golden Pegasus Statuette, x12351 Golden Griffin Statuette, x12367 Might Doll, x12368 Speed Doll, x12369
Endurance Doll, x12370 Accuracy Doll, x12371 Lord Xeen Doll: installed 2026-11-20 like the Blender designs (ledger
route `meshy`, builder `stand_meshy`).

**Lane S progress (session `xeen-s3`, 2026-11-20).** Route: the [3D ground item
playbook](../items_claude/GROUND_ITEM_3D_PLAYBOOK.md) (Codex master -> Meshy Smart Topology untextured 5 credits ->
this project's paint + mask bake). `scripts/meshy_masters.py` (lane S's) writes each design's keyed
`meshy/<d>/references_hd/design_painting.png` and `CODEX_BRIEF.md`; the masters were run with `xitem.py codex`.
- **Done:** the seven `00_three_quarter.png` masters (Codex, first renders, accepted: faithful to the HD paintings;
  the dolls stand with their arms clear of the body, the archer's bow clear of it).
- **Done: Meshy Smart Topology** (approved limit 45; 35 spent, 7 x 5, no retry; receipts in
  `meshy/creature_3d_progress.json`): `meshy/meshy/<d>_st_v1/model_urls_glb.glb`, 2,874-3,323 triangles each, plain
  renders `review/plain/<d>_meshy_*.png` checked: every shape right (the Speed Doll's yarn hair comes as shards; the
  paint must carry it). Lease released.
- **Done: stood, painted, baked, installed and bound (session `xeen-s3` sub-agent, 2026-11-20; no further Meshy).**
  `scripts/stand_meshy.py` stands each Smart Topology shape the jar's way (Z up, front -Y, lowest point 0, footprint
  centred, longest horizontal side = the length) and cleans it (welded, degenerate faces dissolved, closed parts with
  a negative signed volume reversed: the Speed Doll had 402 such faces). Lengths: `classify.py` treats the seven as
  standing items (icon width x 0.9: 34.2, the Speed Doll 31.5, the Endurance Doll 30.6), so they stand 43-52 units
  tall. `designs.py` now emits route `meshy` designs (`geometry: meshy_st`, `tris` 3,000, dolls `[cloth, leather,
  metal, horn]`, interior cloth); the statuettes are one material in `design_overrides.yml` (`surface_material:
  metal`). `pipeline.py` (`PREP_PARALLEL=1` from the environment), Codex paint 7/7 first try;
  `install_xeen.py` records the design's own route. Triangles as Meshy made them: 3,284 / 3,323 / 3,127 / 3,358 /
  3,199 / 3,197 / 3,127 (Pegasus ... Lord Xeen). Review: `review/final_meshy7.png`, `review/final/<d>_*.png`.
- **Speed Doll's hair:** Meshy's yarn hair was 780 faces of loose shards (slivers, some open sheets the engine would
  cull into holes). `stand_meshy.py` `hair_cap` (design_overrides.yml) removes them and caps the scalp they covered
  with one closed lumpy shell (the head's faces under the shards, subdivided once, lifted with noise, an inner copy
  under the scalp and a rim); the brief names it as the yarn, and Codex painted it as ginger yarn strands.
- **Lord Xeen Doll:** Codex returned an 887x1774 canvas (not 3:4), which the cell split rejects; the raw is kept in
  `codex_tex/x12371/superseded/`, and `paint_mask_raw_v2.png` is the same image resampled to 1536x2048 (registration's
  per-view box fit corrects the aspect; four views pass, the top view is left out).

## How to rerun (scripts/, copied from items_mm9_claude and adapted)

1. `python3 -I scripts/classify.py` (routes from the icon project's manifest.yml), `python3 -I scripts/designs.py`
   (designs.json with `design_overrides.yml`: rock and slab parameters, single-material designs, mask classes).
2. `blender --background --python scripts/build_xeen.py -- <design>...` -> `work/procedural/<d>.glb` (route meshy:
   `scripts/stand_meshy.py -- <design>...` from `meshy/meshy/<d>_st_v1/`); clay review
   `blender --background --python scripts/review_render.py -- work/procedural/<d>.glb review/plain/<d> plain`.
3. `python3 -I scripts/pipeline.py [<design>...]`: prep (guides), paint brief, Codex paint (4 sessions at once,
   `xitem.py codex`), registration, bake, `review/final/<d>_*.png`. At most two Blender processes (PREP_PARALLEL 2).
   Image-filter fallbacks: `python3 -I scripts/xitem.py neutral-brief <d>` then rerun, last `icon_paint.py`.
   Armour ladder (more sets later: add them to `classify.py` ARMOUR and rerun step 1): body armour
   `python3 -I scripts/build_relief.py [<d>...]`; helms and boots `python3 -I scripts/meshy_masters.py armour`,
   `meshy_masters.py request <d>...`, Meshy as in the playbook (project `meshy/`, identity `xeen:quest-items`),
   then `stand_meshy.py` and step 3. Accessories (D-247): `classify.py` `ACCESSORY_KINDS` picks the route per kind,
   `MESHY_ACCESSORIES` moves single items to Meshy; cloaks `meshy_masters.py cloak <d>...` (Codex master of the
   folded stack) before `request`; a retried shape `meshy_masters.py request --v2 <d>` and `meshy_job: <d>_st_v2` in
   `design_overrides.yml`. `stand_meshy.py` options (designs.py or `design_overrides.yml`): `settle`,
   `settle_limit`, `lay` (gauntlets), `lay: flat` (rings), `drop_inside` (loose pieces), `hair_cap`, `min_part`.
   `auto_weapon` `guard_span: [first, last]` (icon rows) forces the guard rows when the icon's guard is openwork;
   `head_flanges`, `head_ball`, `settle_long` for mace heads (D-255).
   A Codex canvas that is not 3:4: `codex_tex/<d>/superseded/` and the image resampled to 1536x2048 as the next raw.
4. `SHEET_CELL=220 python3 -I scripts/sheet.py <out.png> final <d>...` (icon, painting, three renders per design).
5. `python3 scripts/install_xeen.py <d>...` (winding check, `tools/install_model.py --world-items --world xeen`,
   ledger.json, then the bindings file with the reuse lines and `tools/item_model_shapes.py`);
   `--bindings` rewrites the bindings only.
6. In game: `scripts/ingame_check.py` (its docstring has the commands; `--armour` for the armour ladder, `--d247`
   for the second delivery, `--u22` for armour sets 16-20, `--u22w` for the third delivery, `--u24` for the fourth).

## Known compromises

- Sandro's Heart: the jar is opaque (MM9's compromise), the heart painted on its front and back.
- Rocks, the scarab and the tribble are noise-displaced spheres: veins, crystals, the carved yak, the scarab's gold
  edging and legs are painted, not modelled. The scarab is a smooth dome.
- Flat items (sigil, golem stone, Phirna root) are the icon outline extruded; the sigil's loop is solid.
- The bridles are three strap loops, a standing headstall loop, a bit and buckles: a simplified coil, not the icon's
  exact harness.
- Xeen's Scepter lies flat with its clock face up (a disc, a ring and eight spikes in its plane).
- The cube, chests and coin are as large as the icon rule makes them (39.6 units across).
- Meshy statuettes and dolls: the Golden Pegasus and Griffin (43-45 units tall) stand lower than the reused Golden
  Dragon (`item_statuet5`, 64 tall), as the width rule makes them. The Speed Doll's hair is a smooth lumpy cap painted
  as yarn, not the icon's loose shaggy mop. Back faces of Meshy's open pleated skirts (Speed Doll's tunic hem) are
  culled in game, so a pleat gap shows the legs; small paint smears remain on the Speed Doll's boots and one upper arm
  and in the Might Doll's stripes (fine at game distance). Three dolls lack the top view's paint (registration
  tolerance): the heads' tops take the side views' colours.
- D-247: the cloaks lie as folded stacks (the originals show them worn); the clasps and tassels are modelled on the
  stack. The Prismatic Helmet stands upright rather than tipped onto its plume. The Veteran and Master Wakazashi are
  painted from their icons' colours (`icon_paint.py`), plainer than the Codex-painted four. The Meshy rings'
  settings are Meshy's low-poly reading of the paintings (fine at 28 units). The gauntlets and belts rest tilted on
  their stable face (up to 31 degrees), as dropped things do.
