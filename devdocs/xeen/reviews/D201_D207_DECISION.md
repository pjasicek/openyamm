# D-201, D-202, D-204 to D-207: the fifth pin round's narrow questions (one decider, 2026-11-27)

Brief: [DECIDER_BRIEF_20261127.md](DECIDER_BRIEF_20261127.md). Pins: [PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md).
D-203 (Darkside door bays) is the panel's, not here.

Captures on the current `assets_dev` build (released `build-xeen/game/openyamm`, headless, 2026-11-27 01:19), at each
pin's pose: `output/xeen_fb/p7_decider/{dd19,d2,d4,d3}.png` (script `caps.sh` there). All four faults still show:
DD-19's floor is still the pale grid; D2's west fort gate now shows D-189's plank pair, but both gaps beside it remain
and an ogre stands in the left one; D4's statue is still the horned dwarf, and it faces away from the lake; D3's mirror
is unchanged. Working sheets: `statue_sprites.png`, `orair32*.png`, `floor_candidates.png` in the same folder.

---

## D-201: D4 p10, Mirabeth's mermaid statue is a dwarf

**DECISION:** A new, free mermaid statue (no Meshy), made by lane S from its own dec94 recipe. The text stays.

- **What happened.** `level_generation/projects/xeen/d4/gen.py:1248` places `deco('thing:mirabeth', '7dec54', (95.0, 76.0))`
  with no `facing`. `7dec54` is MM7's horned dwarf with a double axe (`engine/models/mm7_deco_7dec54.glb`,
  `mm7_3d/dressing/REPORT_statues.md`). Its `decoration_data` hint is just "statue", the same as `7dec55`, so the row
  name does not say what the figure is. The generator took a generic "statue" and wrote mermaid text over it. With
  no facing (0, front to +X) the figure also looks inland, with its back to the lake, against "looking at the water".
- **Statues Xeen may use (D-44: engine, mm6, mm7, mm8; never mm9):** `7dec54`, the horned dwarf with an axe (MM7);
  `7dec55`, the dwarf with a club (MM7); `dec94`, a winged nude woman with hands on hips on a plinth (MM7, 125 high);
  `dec95`, a small knight with a sword (MM7); `dec01`, MM8's elf swordsman (`mm8_deco_elfstatue.glb`); `sta1a`,
  MM6's fountain figure (water only, D-181); `ped01`–`ped05`, animal statuettes (bear, tiger, eagle, wolf, dragon);
  `dec96`, a golden eagle. Xeen's own: `xeen_statue_teal` (MM8's elf, cast in teal, DD-17),
  `xeen_statue_fire/air/earth/water` (the planes' 480–670-high elemental set pieces) and `xeen_idol_demon/devil`.
  No mermaid, no female dwarf, and no woman without wings. `xeen_statue_water` is the nearest shape (fish tail, jar),
  but it has a fish's head, it is in the planes' green stone, it is 542 high, and it is P4's set piece.
- **The model (S, free).** `xeen_deco_statue_mermaid.glb` comes from the dec94 recipe
  (`mm7_3d/dressing/scripts/statue_angel.py`: an MPFB2 CC0 female, Mixamo rig refit, `rock_surface` grain, the
  statue_compose stone ramp):
  - **Figure:** no wings. Below the hips a procedural fish tail, curled round the rock with its fluke over the edge.
    She sits on a rough rock, one hand on the rock and her head turned toward the water. The hair is long and
    falls down her back (a cap plus a few swept strands, no bun).
  - **Plinth and plaque:** the rock stands on a low plinth (about 160 × 160, 40 high) with a plain plaque on the
    side opposite her face, so the party reads the plaque while she looks out.
  - **Stone and size:** grey stone at dec94's outdoor gain, about 230 high in all.
  - **LODs:** dec94's set.
  - **Install:** `tools/install_model.py --world xeen`, after the winding check.
- **Binding and row.** Add the outdoor binding `xeen_statue_mermaid` to `assets_dev/worlds/xeen/models/decorations.yml`
  (`yaw: facing`, `yaw_offset: -1.570796327`, height from the LOD0 bounds). Add Xeen row 4070 for it, hint "statue",
  radius 64, with its sprite-frame line like the other world decorations.
- **D4 (A6).** In `gen.py:1248`, use `deco('thing:mirabeth', 'xeen_statue_mermaid', (95.0, 76.0), facing=<toward the
  lake>, ...)`. The facing points from the spot to the nearest lake water, computed as `d7/gen_objects.py` does
  (`toward_deg`); the capture puts it near 180. The title and text stay word for word: "A mermaid of grey stone,
  looking at the water. The plaque: 'Mirabeth, who waited.'". This is a decoration change only: regenerate, build,
  install, take a capture from the shore and one from the lake side, and resolve the pin. Decorations need no
  re-bake.
- **Until S delivers:** no interim swap. The dwarf stays and the pin stays open. No other existing statue is a
  mermaid; `dec94` would only trade a dwarf for a winged woman.
- **The check (other sites).** A new `tools/xeen/deco_figures.py`, with its table in `deco_figures.yml`:
  - **The table:** for each figure decoration (the list above plus the new mermaid), the words its figure supports.
    For example, `7dec54`/`7dec55` support dwarf, man, king, knight, warrior, hero, adventurer, guard and figure;
    `dec94` supports woman, winged, angel and figure; the mermaid supports mermaid, woman, Mirabeth and figure.
  - **The scan:** every installed Xeen map's placements of those decorations. It reads the player-visible title and
    the text of its click (the L4 wiring event, or the ODM thing's effects).
  - **The error:** `figure.mismatch`, for any word of a fixed lexicon (mermaid, woman, lady, queen, goddess, maiden,
    she, her, elf, angel, dragon, yak, sphinx, serpent, bull, horse, hand) that the model's list does not support.
    Notes are not read.
  - **Expected result:** today only D4's Mirabeth. King Burlock (X4), the Alamar verses (DD-12) and the plain
    "Statue" titles pass. A site it finds gets an existing statue that fits, or its text rewritten to fit; a new
    model only as here.
  - **When it gates:** it joins `tools/xeen/regressions.sh` once it reports 0.

**WHY:**
- The plaque's line points back to Cloudside's Mirabeth the Mermaid (X3, Q-C12). It is the only reason the statue
  is there, so changing the text to fit a dwarf would throw away the one thing it says.
- Precedent for a free model: lane S already makes statues this way (dec94 was built from MPFB2, and DD-17's teal
  statue is a recolour). That costs no credits, and the user's spending rule is met without asking.
- Rejected:
  - `xeen_statue_water` recoloured grey: a fish-headed elemental reads as a sea monster, and it would copy P4's set
    piece onto a shore.
  - `dec94`: wings.
  - A Meshy model: new spending for one memorial.
  - A "female dwarf" (the player's joke): it does not fit the text either.
- The figure check is the user's "every site of its kind, with a check" rule. The fault was a generic row name,
  which will happen again.

**WHO ACTS:** S builds and installs the mermaid statue, row 4070 and its binding (about half a day, no credits). A6
changes the D4 deco line, rebuilds and installs D4, and takes the captures (about 1 h). A6, as art direction, adds
`deco_figures.py` and its yml (about 1–2 h). The orchestrator adds the check to regressions.sh at 0.

**REVERSIBLE:** yes (a binding and one generator line); 75 %.

**SUMMARY ROW:** `| D-201 | 2026-11-27 | D4 p10: Mirabeth's mermaid statue drawn as MM7's horned dwarf (decider) | 7dec54 was a generic "statue" row, facing inland. S builds xeen_statue_mermaid free from the dec94 recipe (MPFB2 woman, no wings, fish tail curled on a rock, head turned to the water, grey stone, plinth with a plaque on the land side, ~230 high), row 4070 and an outdoor binding; D4 gen.py uses it with its facing toward the lake; text unchanged; no Meshy, no interim swap. New tools/xeen/deco_figures.py (+ .yml): a figure decoration whose title or click text names a figure the model does not show is figure.mismatch (today only Mirabeth); joins regressions.sh at 0. 75 % | S, A6, orchestrator |`

---

## D-202: DD-12 p2, the Gorgons look like Minotaurs

**DECISION:** Keep the Minotaur body. Give the Gorgon its own Xeen colour tier, bronze, as the source plan asked
(`monsters.yml` `minotaurs.model: "reuse MM8 minotaur (gorgon a bronze tier)"`, never done).

- **What it is now.** `Xeen Minotaur B` (11091 Gorgon) binds `worlds/mm8/models/mm8_m484.glb` with MM8's skin
  `m484_b`. That skin differs from `m484_a` only in its silver mail kilt (see `mm8_m484_claude/native/standing_tiers.png`),
  so in DD-12 a Gorgon is a Minotaur in a grey skirt.
- **The original.** In Darkside's `dark.mon` the Minotaur (offset 2220) and the Gorgon (2280) carry the same picture
  number, 37 (`sprites/dark/037.*`: the bull-headed brute). The source drew its Gorgon as the Minotaur, as the
  bronze bull of the Gorgon legend in the D&D bestiaries.
- **The tier (S, free; `xeen_tiers_claude` and the region-mask recolour route, as `xgol_k`, `mummy_d` and `xsor_h`):**
  - **Model copy:** copy MM8's model to the Xeen package as `worlds/xeen/models/xeen_m484.glb` (D-44: copied once
    a family needs Xeen tiers; 3.8 MB), with its axe attachment reference unchanged.
  - **New skin `xmin_gorgon`:** the hide and fur regions become dark bronze (about sRGB 120, 86, 44, metallic 0.6,
    roughness 0.45), with verdigris (about 70, 112, 92) in the cavity and occlusion bake. The horns become
    blackened iron, the eyes a dull green glow (the cast glow colour already in the descriptor, 75/147/116). The
    mail kilt stays `m484_b`'s silver, and the axe is unchanged. Use the approved region mask
    (`mm8_m484_texpass_claude/work/approved_region_mask.png`), shared texture plus ramp per the creature texture
    rule.
  - **Rebinding:** Xeen Minotaur A, B and C all move to the copy. A and C keep `m484_a` and `m484_c`; B takes
    `xmin_gorgon`. DD-12 then loads one model.
- **Unchanged:** the name, the stats, the Stone bonus and the placements (DD-12: 30 Minotaurs, 12 Gorgons, 3
  Minotaur Lords). Model check: `model_dependencies.py` still resolves.
- **Proof:** a review-viewer sheet with A, B and C side by side, and an in-game capture at the pin's pose
  (`[884.2, -2870.4, -1280.0]` yaw 2.544).

**WHY:**
- It reads right: the source itself drew the Gorgon with the Minotaur picture, and the bull is the gorgon of the
  fantasy bestiaries. What the player missed is any visible difference.
- A bronze, verdigrised hide on the same body says "a different, harder beast", and fits its Stone touch. It also
  matches the plan the family was written with.
- Rejected:
  - "Keep as is": the pin is fair; the kilt colour is not seen.
  - Another existing model: no MM6–MM8 body is a gorgon, and Medusa is the D2 sprites' name, not a serpent-woman
    body.
  - A new model: credits for a look the source never had.

**WHO ACTS:** S does the Xeen copy, the skin, the three rebinds and the viewer sheet (about 2 h, no credits). The
dungeon agent of this round (A8) takes the DD-12 capture and resolves p2.

**REVERSIBLE:** yes (bindings); 80 %.

**SUMMARY ROW:** `| D-202 | 2026-11-27 | DD-12 p2: Gorgons drawn as Minotaurs (decider) | Keep the body: Darkside's dark.mon gives the Minotaur and the Gorgon the same picture (37), and the gorgon of legend is a bronze bull; MM8's m484_b differed only in the kilt. S copies mm8_m484 to worlds/xeen/models/xeen_m484.glb (D-44) with a new tier skin xmin_gorgon (dark bronze hide, verdigris in the cavities, blackened horns, dull green eyes; kilt and axe kept; approved region mask); Xeen Minotaur A/B/C bind the copy (a, xmin_gorgon, c). No stat or placement change, no credits. 80 % | S; A8 (capture, pin) |`

---

## D-204: DD-19 p2, a glowing white floor with a cyan grid

**DECISION:** It is not a fallback but a deliberate choice that reads as a missing texture: replace it in DD-19, and
add a world check on pale floors.

- **What it is.** The floor is `orair32`, a shipped MM6 texture: Icewind Keep (6d15) uses it on 556 faces, and
  6t1 and the Oracle use it too. It is not in `source/textures.yml`, since it is not a new texture. The native is
  32 × 32 pale sky-blue mist inside a darker blue frame (luma 187; the x4 master was painted to "pale sky-blue
  and white wispy cloud mist").
  - **Where DD-19 uses it:** `dd19/geo.py:49` `SHIMMER = S_('orair32', 32, 32, scale=4)` is the Hall of Mirages'
    floor ("shimmering like water", by the brief's choice) and the font of spell points' top (`geo.py:418`).
  - **Why it glows:** at that scale every 32-texel tile, with its frame, covers 128 units, so the frame becomes a
    bold cyan grid. Under the bake the pale mist sits near white. Its mean blue channel (0.87 for the native, 0.90
    for the x4 master) is over D-100's 0.85 ceiling, and the map mean is not over 90, so D-100's map scaling never
    touched it.
- **Other Xeen BLVs that use it:** XD-10 (`ICE`, the mirror maze's ice pillars) and XD-11 (`FROST`, the frost-sealed
  door), both `S_('orair32', 128, 128)`, the same 128 grid.
- **DD-19 (A8):**
  - **Hall of Mirages floor:** `theme:mirage_hall` `'floor'` becomes `ICEFLOOR` (`d2flor3`, Icewind Keep's own main
    floor: framed stone panels). It already serves the Mirage Guild's other rooms, so the map adds no texture.
  - **Font:** its top becomes `{'texture': '7wtrtyl', 'liquid': 'water'}` (MM7 water, as DD-09's Crystal Water and
    DD-26 use it). The font is then really "a marble basin of shimmering water". `SHIMMER` is deleted.
  - **Budget:** the map's count stays at or under 45 (one texture out, one in).
  - **Finish:** regenerate, build, install and bake, then capture the pin's pose and the font, and resolve p2.
- **XD-10 and XD-11 (A7):** keep `orair32` as ice, which is Icewind Keep's own use, at the density 6d15 draws it.
  Measure 6d15's texel-per-unit on its `orair32` faces (`oymap export`) and set the `S_` size to match; if 6d15
  draws it 1:1, that is 32 × 32, so the frame becomes a fine craze, not a 128 grid. Rebuild and bake both, and
  capture the rooms. If they still read as glowing white, they take DD-19's treatment: `d2flor3` or the map's own
  stone floor, with the ice kept on walls and pillars.
- **The check (A8 writes it; Python only, no engine change).** A new `tools/xeen/check_pale_floors.py`:
  - **The scan:** every installed Xeen BLV's floor faces, via the `check_faces.py` export cache.
  - **The error:** `floor.pale`, for a floor face whose texture's x4 master mean luma is 175 or more (the masters
    in `assets_source/worlds/{mm6,mm7,mm8,xeen}/textures_x4`), unless the map and texture are listed in
    `check_pale_floors.yml` with a reason (D-100's "rendered" numbers, a capture path).
  - **Today's list to settle:** `orair32` (DD-19, XD-10, XD-11), `snow` (DD-10C, DD-23, XD-10), `egyflorc` (DD-15,
    XD-15), `crflr3` (XD-03), `t1trima` (DD-02), `xccloud`/`xcwisp`/`xwcloudst` (the planes, X8, X9, XD-04, XD-11,
    XD-12: sky and cloud floors meant to be pale), `hhr1bwall` (XD-25) and `warnsign` (XD-07). Only floor faces
    count, so many of these drop out.
  - **Settling a listing:** each one is kept with a reason (snow, cloud planes, sandstone that captures fine) or
    fixed by its map lane.
  - **When it gates:** it joins regressions.sh at 0.

**WHY:**
- The player's question ("intended?") shows the look fails, whatever the brief meant. A tiled mist panel at 4×
  scale is neither water nor marble.
- `d2flor3` is the shipped floor of the very dungeon DD-19's Mirage Guild copies (Icewind Keep: grey-blue brick,
  framed panels). Real indoor water already exists for a basin.
- The player says it is "not the only place": the only other `orair32` floors are XD-10 and XD-11's ice. A
  brightness gate finds any other glare the same way, instead of trusting one pin.
- Rejected:
  - Darkening `orair32` (a new texture, against the budget, and the grid stays).
  - A bake-only fix (the grid is in the texture).
  - Leaving it (it reads as missing).

**WHO ACTS:** A8 handles DD-19's two lines, the rebuild and bake (about 1–2 h), and the check plus its yml (about
2 h). A7 handles XD-10 and XD-11's density, rebuilds and bakes (about 1–2 h). The map lanes settle any other
`floor.pale` listing. The orchestrator adds the gate to regressions.sh.

**REVERSIBLE:** yes; 80 %.

**SUMMARY ROW:** `| D-204 | 2026-11-27 | DD-19 p2: a glowing white floor with a cyan grid (decider) | Not a fallback: dd19/geo.py's SHIMMER = MM6 Icewind Keep's orair32 (pale mist in a dark frame, luma 187) at 4x scale on the Hall of Mirages' floor and the font's top, so the frame became a 128 grid and the mist near white (blue 0.87-0.90, over D-100's 0.85 ceiling). Hall floor -> ICEFLOOR (d2flor3, already in the map); font top -> 7wtrtyl liquid water; rebuild, bake. XD-10/XD-11 keep orair32 as ice at 6d15's own density (else DD-19's treatment). New tools/xeen/check_pale_floors.py: floor.pale for floor faces with x4 luma >= 175 unless kept with a reason; regressions.sh at 0. 80 % | A8, A7, orchestrator |`

---

## D-205: D2 p5, a palisade enclosure with monsters inside

**DECISION:** It is Graalg's west fort on Ogre Pass (D-23): the palisade, the blockhouse, the beacon fire and DD-13's
gate. The ogres stay but move out in front of the gates; the gaps close; the doorway is already fixed.

- **What it is.** `d2/gen.py` 1210–1250. Each fort's palisade (`kind: wall`, 416 high, 64 thick) runs round a
  4.8-cell square and leaves an opening of 1.1 cells (563 units: `fx ± 0.55`) for the `kind: doorway` gate, which
  is only 320 wide.
  - **The gaps:** that leaves two slits of about 120 beside the gate's frame, on both forts. The capture shows them,
    with an ogre in the left one.
  - **The ogres:** groups 1 and 2 (`G_WEST` and `G_EAST`: 5 Ogres, 2 Brutes and 1 Chief each, `gen.py` 1341–1347)
    are placed in the yards, 1 cell inside the gate line. D-136 kept them as "guarding the gates from outside", but
    they stand inside a wall with no way in except the slits. They can only throw rocks through them, and the party
    cannot reach them or their loot.
- **The monsters stay, out of the yard.** Move each fort group in front of its gate:
  - **West:** to the apron south of the gate, between the gate and the caravan road.
  - **East:** to the apron north of its gate.
  - **Distance:** 900–1,700 from the gate's arrival (D-136's kept band: 927–1,691 today), spread no wider than now.
  - **Unchanged:** the same rows and counts (16), the group numbers, `--kept-group 1 --kept-group 2`, hostility
    (D-23 / D-12.3) and the road groups 3 and 4 (D-142's 4,096 holds).
  - **The yards:** they hold only the blockhouse and the beacon, both dressing.
- **The gaps close.** The palisade's two line ends meet the doorway's frame. The lane takes the built doorway's outer
  half-width (frame plus jambs, from the built model) and ends each line 16 inside the frame, never short of it,
  for both forts. The palisade still hides when the fort burns (the doorway stays, D-23).
- **The black doorway: already fixed** by D-189 in 3.5 (a barred pair of `xvdoorw`, seen in today's capture). Resolve
  that part of p5 with this capture.
- **Other palisades:** none. The two forts are the world's only palisades (`kind: wall` titled palisade or
  stockade; fences are posts and rails, and XD-05's palisade is indoor). The rule is general, though.
  `tools/xeen/door_check.py` gains `doors.wall_gap` (error): on outdoor maps, a `kind: doorway` within 64 of the end
  of a `kind: wall` line must leave no opening wider than 16 between the wall's end face and the doorway's frame,
  measured on the built model. That covers town-wall gates too, and it joins door_check's existing gate.

**WHY:**
- The monsters are the point of the place: Graalg's garrison, which Q-D11 makes peaceful and a burned fort makes
  hostile again. Removing them would strip Act III's ogre budget and the quest's threat.
- Leaving them in a closed yard would make 16 placed, hostile, unreachable monsters: the map's "Cleared" count
  could never be finished and their loot never taken. Opening a second way into the yard would invent a fort
  interior that DD-13 already is.
- Outside the gate is where D-136 already says they are. The move makes the build match the ruling.
- Closing the gaps is the player's request and is what a palisade is. The check stops a doorway set in a wider
  opening anywhere, not just here.

**WHO ACTS:** A6 does D2's `gen.py` (the group centres and the two palisade line ends), the rebuild, install and bake,
the playtests (`check_d85.py --kept-group 1 --kept-group 2`, `check_arrivals`) and the captures of both gates (about
2 h). A5 adds `doors.wall_gap` to door_check.py (about 1 h). The outdoor agent of this round resolves D2 p5.

**REVERSIBLE:** yes; 75 %.

**SUMMARY ROW:** `| D-205 | 2026-11-27 | D2 p5: the palisade enclosure with monsters inside and gaps (decider) | Graalg's west fort (D-23): the palisade leaves a 563-wide opening for a 320 doorway (two ~120 slits, both forts), and groups 1/2 (5 Ogres, 2 Brutes, 1 Chief each) stood in the closed yards, unreachable. Ogres stay but move onto each gate's apron outside (900-1,700 from the arrival, counts, groups and D-136 kept status unchanged); the palisade line ends meet the doorway frame (16 inside it). The black doorway is already D-189's plank pair. No other palisades; door_check.py doors.wall_gap (doorway within 64 of a wall end leaves no opening over 16). 75 % | A6 (D2), A5 (door_check) |`

---

## D-206: DD-01 p1/p2, "Rubble" piles give nothing

**DECISION:** Make the two heaps searchable as MM's trash heaps: one random item each, once.

- **What it is.** `dd01/dress.py` 168–169 places `rubble_1` (`7dec10`) and `rubble_2` (`7dec01`), both titled
  "Rubble" (MM7's trash heaps: barrels, crates, bones, a jug). `dress.py` 393–395 gives each a `preset: text` event,
  "Nothing here.", taken from the source (dark/aaze0030). Neither has a find.
- **The find.** Each Rubble event becomes `preset: script`, `once: true`, `title: Rubble`, with an `else_effects`
  text of "Nothing here." (the original line kept for every later click). Its Lua comes from a shared constant
  `HEAP_LUA` in a new `level_generation/projects/xeen/common/heaps.py`, as campfires use `CAMPFIRE_LUA`:
  `local kinds = {ItemType.Armor_, ItemType.Weapon_, ItemType.Misc} evt.GiveItem(<level>, kinds[math.random(1, 3)])
  evt.StatusText("You dig through the rubble and find something the rats missed.")`.
  - **The level:** `<level>` is the map's `treasure` from `source/maps.yml` (DD-01: 2).
  - **Source:** this is MM8 Global 281–283 and MM7 396–398 ("Trash Heap": one item of armour, weapon or misc,
    then "Nothing Here"), without their disease roll.
  - **Rebuild:** regenerate DD-01 and install it. Lua and events only; no bake is needed.
- **Scope: every "Rubble" on Xeen maps.**
  - **DD-01's two:** the only junk heaps titled Rubble. Both change.
  - **XD-13 (`evt:rubble_ne/se`, `stair_rubble`) and DD-10C (`rubble`):** heaps of fallen roof stone whose text
    says so ("Rubble: fallen roof stone.", "Nothing under it but more rock."). They stay: rock is not a cache, and
    the text answers the click.
  - **D3's `vespar_rubble`:** a quest hook, unchanged.
- **The 69 untitled heap decorations elsewhere** (`trasheap`, `7dec01`, `7dec10` as straw, middens, meat and bones on
  17 BLVs) stay dressing with no click. The engine shows their `decoration_data` hint ("trash heap") on hover, as
  MM6–MM8 do.
- **The rule and its check** go in `heaps.py --check`, which joins regressions.sh:
  - `heap.empty` (error): a junk-heap decoration (`trasheap`, `7dec01`, `7dec10`, `dec23`) with a title and a
    click whose effects never give an item or gold.
  - `heap.not_installed` (error): the installed map Lua carries fewer heap finds than the L4s list.
  - Any later titled heap gets `HEAP_LUA` through `heaps.py apply <key>`, as campfires do.

**WHY:**
- A click that names a junk heap promises a search. MM6–MM8's named trash heaps always hold one item, and that is
  the convention the world follows ("MM6–MM8 conventions, simple but fun"; D-104 did the same for campfires).
- The original's "Rubble / Nothing here." belongs to the source's search mechanic, where one of several spots
  holds the find. Here no spot did, so the player was right.
- Without the disease: Xeen keeps no disease traps on searches (D-104 kept only the good half of MM's campfire),
  and a punishment for following the player's own suggestion would sour the fix.
- Two items at level 2 cost nothing in balance.
- Rejected: purely decorative with the title removed (it loses the original's line and the search), or a full loot
  table per heap (more than MM does).
- Out of scope (F82, dungeon lane): DD-05 p3's beds and the other "Nothing here." spots (beds, alcoves, drains on
  DD-02 to FD-04). They are the source's one-of-several search pattern. The dungeon lane checks that each such set
  holds at least one find; that is its call, not this ruling.

**WHO ACTS:** A8 writes `heaps.py` (constant, apply, check), changes DD-01's two events, rebuilds and installs DD-01
and resolves p1's loot half and p2 (about 1–2 h). The orchestrator adds the check to regressions.sh. p1's clipping
half stays with the dungeon agent (F83).

**REVERSIBLE:** yes; 80 %.

**SUMMARY ROW:** `| D-206 | 2026-11-27 | DD-01 p1/p2: "Rubble" heaps give nothing (decider) | dd01/dress.py's two "Rubble" heaps (7dec10, 7dec01) had only the source's "Nothing here.". They become MM trash heaps (MM8 Global 281-283 / MM7 396-398 without the disease): once, one random armour/weapon/misc item at the map's treasure level (DD-01: 2), "You dig through the rubble and find something the rats missed.", then "Nothing here." Shared HEAP_LUA in common/heaps.py (apply, --check: heap.empty for a titled junk heap with no find, heap.not_installed); XD-13/DD-10C's fallen-roof "Rubble" and D3's quest hook unchanged; the 69 untitled heaps stay dressing. 80 % | A8, orchestrator |`

---

## D-207: D3 p10, Sandcaster's Magic Mirror

**DECISION:** The mirror keeps working as built. Every state says what is going on, in a sentence, with the list of
towns and where to learn more. This covers every Magic Mirror in Xeen, through the one helper.

- **What it does today.** `d3/places.py:507`: `thing:sc_mirror` (house 4612, qbit 119009) calls
  `Xeen.useMirror(4612, eventId, continueStep)` (`assets_dev/worlds/xeen/events/common/xeen_common.lua` 523–605,
  hand-written, A3's). A touch sets the mirror's qbit, which also unlocks Town Portal to the town. The four states
  look like this:
  1. **Closed by `opens`:** the town file's `closed_text` (Lakeside until q-d22.done, Castle Kalindra until
     m26.stage4, Winterkill's D-188 line).
  2. **Darkside before Kalindra's stage 4** (20 Energy Disks to Ellinger): `mirrorDestinations` returns nothing, so
     every click says "The mirror shows the square, and you in it."
  3. **Awake, with no other mirror of the face touched:** the same sentence.
  4. **Awake, with others touched:** "Where to?" and a button per touched town.

  So a player on Darkside sees the same flat line for "asleep", "awake but alone" and "nothing", and the mirror
  "sometimes works". The touch that mattered is silent. The source's mirrors took a spoken town name (xeen/aaze0030:68);
  ours take a touch, and on Darkside no one says so.
- **Lua changes in `Xeen.useMirror`** (all player text through `tr()`, whole sentences, `{towns}` a list joined
  "A, B and C"):
  - **First touch, any face, any open state** (the qbit was clear before): the status line "The mirror knows you now.
    Town Portal can bring you here."
  - **Closed by `opens`:** unchanged (`closedText`, no touch).
  - **Darkside, stage below 4:** a message window, "The glass is dark and cold, but it takes the print of your hand.
    When the Darkside's mirrors wake, this one will know you. They sleep until Castle Kalindra stands whole again.
    Ellinger, in his tower in Castleview, gathers the Energy Disks that bring it back."
  - **Awake, no other touched mirror:** "The mirror knows you. Touch the mirror of another town, and each will carry
    you to the other. Mirrors stand in {towns}." Here `{towns}` lists every other mirror of the same face from
    `Xeen.Mirrors`, by town name. For Sandcaster that is Castle Kalindra, Castleview, Lakeside, Necropolis and Olympus.
  - **Awake, with destinations:** the prompt is "Where to?" when every other mirror of the face is touched; otherwise
    "Where to? The mirrors of {towns} do not know you yet." The buttons are unchanged (touched, open towns) and
    travel is unchanged.
  - The old fallback "The mirror shows the square, and you in it." is removed.
- **Every mirror.** It all lives in the shared helper, so Cloudside's mirrors (X1–X5) and Darkside's (D1 Castleview
  4467, D3 4612, D4 Lakeside 4656, D6 Necropolis 4756, D7 Olympus 4807, DD-03 Castle Kalindra 4512) all follow it.
  No town file changes. `gen_quests.py` already writes `town` and `face` into `Xeen.Mirrors`.
  - **The click check:** each mirror's glass and frame both run the event (D7 already lists `also_doors:
    [platform:mirror_frame]`). A3 checks the D1, D3, D4 and D6 portals' frames in a capture or with the audit, and
    adds `also_doors` where a frame does not answer.
- **Proof:** a new `tests/scenarios/xeen/mirror_states.yml` on D3's square.
  1. Click with m26.stage4 clear: the text contains "Castle Kalindra stands whole again", and qbit 119009 is set.
  2. Set m26.stage4 and click: the text contains "Mirrors stand in".
  3. Set 119007 (Castleview) and click: the choice offers Castleview, and the not-yet list names Lakeside.
  4. Pick Castleview: the party is on D1 at `castleview_square`.

  Then the X2 mirror test, and `quests.py` 0 errors. Add it to regressions.sh with the other Xeen quest scenarios.

**WHY:**
- "No riddles the game does not answer" (AGENT_GUIDE, the user's content rule): the Darkside's mirror rule (asleep
  until Kalindra) was told only in M26's journal, after the fact. The fix says it at the mirror, names who to see,
  and shows where mirrors stand, which is the list the brief asked for. That needs no NPC and no new topic.
- D-188 set the pattern: hint at the quest from the closed mirror. This extends it to the asleep state.
- Rejected:
  - A spoken-name prompt as in the source: a typed riddle, and the touch system already works.
  - Waking the Darkside mirrors earlier: it changes the source's progression and WORLD_DESIGN §3.3.
  - Per-town text in the town files: six copies of one rule.
- Every message comes from one helper, so every mirror is fixed in one place.

**WHO ACTS:** A3 changes `xeen_common.lua`'s `useMirror` and its text, writes the scenario and checks the frame clicks
(about 2–3 h). The engine-and-data agent of this round resolves D3 p10 with a capture after A3. If a frame needs
`also_doors`, A4 adds it in the town files.

**REVERSIBLE:** yes (one Lua helper); 85 %.

**SUMMARY ROW:** `| D-207 | 2026-11-27 | D3 p10: what Sandcaster's Magic Mirror does and says (decider) | Behaviour kept (touch = qbit + Town Portal; Darkside asleep until m26.stage4; travel between touched mirrors of a face), but Xeen.useMirror says each state: first touch "The mirror knows you now. Town Portal can bring you here."; Darkside asleep: "...They sleep until Castle Kalindra stands whole again. Ellinger, in his tower in Castleview, gathers the Energy Disks that bring it back."; awake and alone: "...Touch the mirror of another town... Mirrors stand in {towns}."; with destinations "Where to? The mirrors of {towns} do not know you yet." (all through tr()); the flat "shows the square, and you in it" is removed. One helper covers every Xeen mirror; frames answer clicks (also_doors where not); scenario mirror_states.yml. 85 % | A3 (A4 if a frame needs also_doors) |`
