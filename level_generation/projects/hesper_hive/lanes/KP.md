# Lane KP: Kreegan armour on the paperdoll

Owner: a Claude agent of the Hesper program, orchestrated by the main session (2026-11-27). The user: "the armours - use
https://oyeditor.jasicek.net/paperdoll/ to fit it correctly the variants to all the dolls we have, and mind the sleeves
- if you make like the sleeve "around" with like the black area inside, it will come out wrong, as like the hand would
then come out of the "black" inside, it shouldnt, it should just overlap the arm."

Scope: doll files for lane KL's seven worn pieces (11300 Chitin Plate, 11301 Chitin Mail, 11302 Hellhound Hide, 11304
Horned Helm, 11305 Sinew Girdle, 11306 Ashwing Cloak, 11308 Clawed Greaves) through the existing pipeline
`level_generation/ui/hesper_paperdoll/` (pieces.yml, scripts/paperdoll.py), checked on the bench, wired into
`world/source/items.yml` + `build_world.py`, installed by `build.py` (tables and package only) under
`flock output/hesper_hive/world_install.lock` (shared with lane KI3).

## References (the fitted MM files that own outline, pose and placement)

| Piece | Reference | Why |
| --- | --- | --- |
| Chitin Plate 11300 | 880 Noble Plate Armor (its `like`) | layered pauldrons, upper-arm plates, tassets: the icon's shape |
| Chitin Mail 11301 | 877 Golden Chain Mail (its `like`) | short-sleeved hauberk to the thighs, as the icon |
| Hellhound Hide 11302 | 88 Alvarian Leather (its `like`) | big pauldrons and a skirt, as the icon |
| Horned Helm 11304 | 1694 Defender Helm (MM6), not its `like` 113 | a closed helm with horns curving up from the sides; 113's wings are not horns |
| Sinew Girdle 11305 | 120 Steel Belt (its `like`) | wide belt with a centre clasp |
| Ashwing Cloak 11306 | 126 Vampire Cloak (its `like`) | ragged pointed hem: the wing's trailing edge |
| Clawed Greaves 11308 | 136 Dragonning Boots (its `like`) | knee guards, greaves and sabatons |

Talon Gauntlets 11307 and Carapace Shield 11303: no doll files (MM has none for gauntlets or shields; the engine draws
the shield's icon in the hand and the gauntlets' icon in the jewellery panel). See the log.

## Log

- 2026-11-27: read README, CODEX_BRIEF, paperdoll.py, KL.md, KI3.md; downloaded the bench (`ssh server
  /var/www/oyeditor/paperdoll`) to `output/hesper_hive/KP/bench/`.
- Pipeline (level_generation/ui/hesper_paperdoll): `pieces.yml` `sources` (`hesper_hive`: icon masters in
  art/ui/finished, x2 icons and delivery art/ui/install/icons_x2, items from world/) and the seven pieces;
  `paperdoll.py`: sleeve rule in the armour and boots prompts (`LIMB_EDGES`), `fill_holes` (the helm's face opening
  closed by a chin line), shared masters refitted into an edge-different outline (girdle troll/dwarf), `recut_limbs`
  (armour: target parts the generation left unpainted that reach the doll's forearm/hand layers are cut, not filled
  with stretched rows and blocks), `repaint_raised` (Noble Plate keeps a vambrace on the raised forearm in the weapon
  pose: MM's pixels there recoloured from the master's forearm by luminance quantile), islands under 48 px dropped
  after a cut, `bench` (scripts/bench.mjs drives the bench in headless Chrome on a 127.0.0.1 copy), `install` into
  the hive delivery with a check that items.yml places the item at the reference's row. New scripts: bench.mjs,
  bench_sheets.py, cuffs.py (sleeve ends and boot tops on every bench portrait, near-black blobs + close-ups),
  review_page.py, check_page.mjs; capture.py `--root` (hive asset root, build-hesper, heavy.sh 6). README and
  CODEX_BRIEF (sleeve section, a dark open cuff is a retry; slight magenta variation and canvas size are not).
- `world/tools/build_world.py` (build_items, 4 lines): an item's `doll` engine id places its paper-doll row (else
  `like`); `world/source/items.yml`: header note, `horned_helm` `doll: 1694`. KI3's build_world changes untouched.
- Codex: 29 jobs (armour 5 x 3, helm 4, girdle 3, cloak 3, greaves 4), 58 generations (every job took its one retry;
  18 retries were for the magenta shade or canvas size alone, 2 for dark hollow plate cuffs, the rest flat front
  views). Picks in `generation_runs_paperdoll.json` after install.
- Sleeves: Codex caught and redrew open dark cuffs on Chitin Plate t1 and t4. No picked master has an open cuff (read
  in the cuffs.py close-ups on every body, both poses). The real defect was the fitter's fill where MM's sleeve runs
  further down the arm than the generation painted (Hellhound Hide's sleeves, the plate's elbows): recut, 212-1677
  px per file. Chitin Mail's weapon pose cuts the sleeve where Golden Chain Mail does; the cut edge shows scales.
- Bench: every piece passes on every body type, every portrait and both poses (178 screens per piece, 170 for helm
  and greaves; 1230 in all), no "fix" check; the bench's table row equals the built complex_item_pictures row for
  all seven. "check" lines only compare with the bench's own sample item (MM9 Full Plate, a cap helm: the horns make
  the Horned Helm 185-200 % of its height). Screens and sheets: output/hesper_hive/KP/review/bench/<piece>/.
- Private root output/hesper_hive/KP/proot (hard-link copy of root, the new table and 46 doll files written as new
  files): headless party scenario on Kreegfall passes; desktop captures of all five doll types.
- In game on the private root: six captures (Chitin Plate, Chitin Mail, Hellhound Hide sets, each with helm, girdle,
  cloak and greaves; empty hand and holding the Ember Blade), all five doll types (the minotaur without helm and
  boots): every file drawn at its place, no icon fallback.
- **Installed 2026-11-27 13:47** (shared root output/hesper_hive/root): `paperdoll.py install` for the seven pieces
  (46 files into art/ui/install/icons_x2, records in generation_runs_paperdoll.json), then
  `flock output/hesper_hive/world_install.lock python3 build.py` (tables and package only; the 46 files and
  complex_item_pictures.txt went in). `build.py --check` afterwards: 0 differ. Load check on the shared root: the plate
  set with a sword, all five doll types, same as the private root.
- Review page: output/hesper_hive/KP/review/index.html (review_page.py; check_page.mjs in headless Chrome: 7 piece
  sections, 140 images, none broken, no script errors, no horizontal overflow). Bench screens per piece x doll x pose
  and sheets in review/bench/, sleeve close-ups in review/cuffs/, in-game sheets in review/ingame/.
- Gauntlets and shield confirmed: `GameplayScreenRuntime::resolveEquippedItemHudTextureName` returns the plain icon
  for any slot that is not body equipment; no MM gauntlet has doll files (MM8's stray item105v3 is never read). Talon
  Gauntlets' icon is already one upright glove, 32 x 71 logical, inside the jewellery panel's 40 x 72 slot.

## Open

- Talon Gauntlets has no complex_item_pictures row (build_world.py writes rows only for worn slots), so the jewellery
  panel draws it from the slot's corner, about 4 logical px left of centre. A gauntlets row (centring point (4, 0))
  would fix it; the old Hesper stage did that with pieces.yml `gauntlets`.
- The private root output/hesper_hive/KP/proot (hard links, no extra space) can be deleted.

## Weapons (2026-11-27, the user: "can you also do equipment images with the hesper weapons?")

- Scope, every holdable Hesper item in items.yml (15): KL's 11201-11209, the boss weapons 11104 Forgemaster's Maul,
  11108 Ssekh's Fang, 11109 Mraal's Cleaver, 11110 Xith's Storm Rifle, 11113 Vreth's Hookblade (MM icons with MM's own
  grips), 11303 Carapace Shield. KL's icons are drawn at their like-items' exact sizes and inherit the like-item's
  Equip X/Y (build_world copies columns 0-16 of the like row).
- The bench has no weapon slot, so `scripts/held_bench.py` ports the game's stacking (character.yml z: bow 51, cloak
  52, body 60, hands 65, armour/helm 66, boots/belt 67, held 70, fingers 75) and the engine's placement
  (GameplayScreenRuntime::resolveCharacterEquipmentRenderRect; off-hand weapons a quarter turn counter-clockwise; the
  left hand's hold layer over two-handed and off-hand grips) on every bench portrait from the engine's
  character_data, in every hand the rules allow (ItemRules::wield: off hand for one-handed daggers and swords; MAW:
  axes on minotaur and dwarf). Each grip is on an opaque pixel of its icon; the fist moves at most 2 logical px
  between portraits of a body (each fingers layer's width). Sheets: output/hesper_hive/KP/review/held/<id>/.
- Grips changed (items.yml `grip: [x, y]`, a new build_world field writing Equip X/Y; icons unchanged): Harrower
  Warglaive 11204 (17,171) -> (17,148), its like's grip fell on this icon's pommel; Crucible Maul 11208 (31,107) ->
  (30,120), mid-handle above the spike. Kept, on their handles: Shotgun (30,74) fore-grip as MM's Blaster Shotgun;
  Cannon (28,117) on the barrel housing (its stock grip at 163 would push the muzzle 36 px above the doll); Ember
  Blade, Ion Pike, Hive Sting, Pit Cleaver (under the head, MM's height for long axes), Shield (Phynaxian's outline);
  Spinebow has no grip (the engine centres bows on the back).
- In game on the private root: 13 captures (kpw_*), every weapon on all five doll types in the three armour sets,
  the shield and both off-hand daggers and the Ember Blade in the off hand, the Spinebow on the back.
- **Installed 2026-11-27 14:24**: `flock world_install.lock python3 build.py` (data_tables/items.txt only);
  `--check` 0 differ. Shared-root load check (Warglaive): the five doll panels pixel-identical to the private root's.
- Review page: Weapons section in output/hesper_hive/KP/review/index.html (new files in review/weapons/: per item an
  icon, a sheet per hand, the in-game capture; 49 files). check_page: 22 sections, 189 images, none broken.
