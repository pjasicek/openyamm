# MM9 PC paperdolls: head graft — pilot 2026-11-06

MM6–MM8 give every playable character its own doll body (`character_data.txt`: 77 rows, 77 `pcNNbod` bitmaps with
the head painted in, 71 distinct hand-layer sets), but only a handful of poses: the **doll type** (0 male, 1 female,
2 minotaur, 3 troll, 4 dwarf, 5 dragon). Equipment art is one variant per doll type (`item…v1`–`v5`, chosen in
`GameplayScreenRuntime::resolveEquippedItemHudTextureName`, placed by per-type offsets), and bodies of one type
differ by build and costume (75–95 % silhouette overlap below the neck). So an MM9 character does not need a new
body: it borrows an existing body of its doll type and skin, and only the head is replaced.

## Method

`dolls.py` with `dolls.json` (per character: donor body and row, head box, neck seam, new body name):

1. `prepare`: crops the donor's head-and-shoulders box, enlarges it 4×, builds an identity strip from the
   character's new portrait family (`../mm9_pc_portraits/`, frames 01, 19, 26, 28) and writes a Codex brief that
   repaints only the head and neck above the collar.
2. Codex image generation (`run.sh`, retries transient errors).
3. `extract`: registers the result to the donor on the body below the seam (scale and shift search), blends the
   new head in over a 6 px band at the neck and copies the donor rows below that band unchanged, so the body,
   hand layers, offsets and doll type are the donor's to the pixel (`report.json`: `body_below_seam_identical`).
   Before blending, the new head's skin is moved onto the donor head's skin colour (Lab mean and spread of
   skin-coloured pixels; the donor head was rendered under the same light as the body), and non-skin pixels (hair,
   eyes) get `skin_match_other` (default 0.15) of that shift. Without it the generated neck was a cooler, browner
   tan than the native body's warm salmon skin and the seam showed (user review, 2026-11-06).
   Writes `<body_asset>.png`, `head_compare.png`, `neck_compare.png` (donor | new | portrait) and, through
   `tools/mm9_import_discovery/render_paperdoll_equipment_preview.py` with the new body under the donor's name,
   `equipment_donor.png` / `equipment_new.png` (full helm, citizen hat, cloak, chainmail).

## Pilot PC03

Donor `pc07bod` (row 7, type 0), seam at y 92 of the 272×272 head box. One Codex run, which regenerated once by
itself (`raw_rejected.png`).
- **Registration:** error 6.4, scale 0.985, offset (−1, −1). The body below the seam is identical to the donor's.
- **Head:** matches the portrait family (wavy brown hair, blue eyes). The first composite's skin was cooler and
  browner than the body (head RGB 118, 82, 67 against the donor's 136, 79, 64); the skin transfer fixed the seam.
  It is a little more frontal than the donor's head, and crisper than the soft native body.
- **Equipment:** the full helm hides the new head completely, and the hat sits as on the donor with a little hair
  under the brim. The cloak and chainmail fit exactly as on the donor (`pc03/equipment_compare.png`).

## Batch and install (2026-11-06)

All 20 MM9 PCs, donors in `dolls.json` (overview `dolls_overview.png`, helm and chainmail on every doll
`equipment_overview.png`). Changes after the pilot:
- **Registration:** Codex returns a square image and recomposes tall crops (the 166 px female and 226 px dwarf
  bodies), so `register` searches the scale widely and template-matches the donor's body below the seam (OpenCV:
  run `dolls.py` with a Python that has `cv2`, e.g. the scratch venv of the portrait verification).
- **Head mask:** above the seam, generated pixels replace the donor's only where the new head differs from the donor
  (filled, feathered difference mask); shoulders, arms and clothes Codex copied keep the donor's pixels. This removed
  hard cuts through long hair and tone steps on the shoulders. Seams sit below the donor's hair, beard or hood
  (`seams.png`), band 24 px.
- **Skin target:** the donor's skin just below the seam, or its head skin where there is little skin there.
- **Donors:** PC11 moved from the red dark-elf body pc19 to pc03. PC23 moved from pc29 to pc27: row 29 is an unused
  original row whose female-shaped lich body has male equipment offsets (helms float beside the head).

`install.py` installed the 20 families (1120 frames), the 20 bodies `9pcNNbod`, NPC pictures `npc91NN` (Adventurer's
Guild faces) into `assets_dev/engine/icons_x2/` and `character_data.txt` rows **9001–9024** (9000 + PC number; MMerge
rulesets append their own rows from 78, MAW's Lich Troll 2 is 78). Each row is its donor row with the new body, face
prefix, NPC picture, race (half-orcs Goblin 8, liches 6) and a note; liches are not available at start.
`install_receipt.json` lists every file in that batch.

In game (`--isolated` run, `doll 1 portrait <id>` / `doll 1 equip`): portraits on the basebar and the dolls in the
inventory screen with helm and chainmail for PC03, PC04, PC06, PC09, PC14, PC19, PC24; the MAW ruleset scenario
`tests/scenarios/rulesets/combat_log.yml` passes after the renumbering.

## Additional characters (2026-12-15)

`9PC dolls.zip` supplied PC41 and PC52–59 with their own bodies and hands. PC56 was already installed.
PC55 shares PC56's four arm layers as supplied. PC53's finger layer was a lossless WebP named PNG and was
converted to PNG. The unrelated `pc19rhu.png` and duplicate of `pc07lwp1.png` were left out.
Use `install.py`'s `npc_picture` on frame 01 for guild pictures. The cooker now includes both `9pc` and `7pc`.
Run `tools/cook_ui_textures.py` for desktop and again with `--profile android`, then `--verify` to check both.
See [HUD art](../../../../docs/ASSET_COOKING_PLAN.md#10-hud-art-obsidian-illustrations-and-portrait-face-sets-implemented-2026-10-11)
for the release PNG selection.

## Contributed dolls (2026-12-16)

`PC dolls 2.zip` supersedes the pilot bodies and hands for MM9 PC05–09 and PC11. PC09 and PC11 now use
the 262×648 pc01 layout (30, −33). PC11 shares PC56's arms and has its own finger layer. The same delivery
replaces MM7 pc31–34, MM9 PC41's open arms and the bodies of PC52–59. All 448 supplied face frames matched
the installed PNGs. The two extras excluded on 2026-12-15 are unchanged.

`minotaur_woman.zip` v1.2.2 is part of the base table (MM8 rows 83–84, guild pictures 8047–8048).
Keep the supplied `mnf1-` and `mnf2-` prefixes. The cooker accepts single-digit family numbers, which also
covers the four Lizardfolk families. Enabling the standalone mod alongside the base would duplicate the rows.

## Contributed dolls (2026-12-20)

Gundulka's `PC Paperdolls MM7 T0.zip` covers seven MM7 men. `PC Paperdolls Female Char T1.zip` covers 32 women
across MM7–MM9 and includes all 70 files from `PC Paperdolls 1st batch.zip` unchanged. MM9 PC02, PC04, PC10,
PC12, PC20 and PC24 now have their own hand layers. PC41's 56 portrait frames matched the existing files.

PC60 and PC61 use the human defaults from PC02 and PC04. PC62 uses the elf defaults from PC06. The artwork
determined these assignments. Rows 9060–9062 use guild pictures 9160–9162 made with `install.py`'s `npc_picture`.
The three new face sets need both desktop and Android cooks.

## Contributed dolls (2026-12-23)

`PC Paperdolls Male Char T0.zip` and `PC Paperdolls Char T3 T4.zip` replace 41 dolls: the MM8 men, minotaurs, trolls
and male lich, MM7 elf men and dwarves, and the MM9 men, dwarves and male liches. All men use the pc01 layout
(30, −33), except PC55 at 29 (its shoulder showed past plate pauldrons at 30); pc24 moved to pc23's troll layout
(43, −43). MM9 PC01, 03, 11, 13–16, 19, 23 and 55 now have their own hand layers. No helm needs a portrait offset.

- **PC63 and PC64** (rows 9063–9064, guild pictures 9163–9164) are the ZIP's `9pc60` and `9pc61` folders, renumbered
  because 60 and 61 are the women of 2026-12-20. Their faces are the hirelings Alvar the Clumsy (`9npc09`) and Edina
  A'Mor (`9npc07`), copied from `worlds/mm9/icons_x2`. The artist drew both on dwarf bodies, so they are dwarves with
  the defaults of PC13 and PC14. PC41 and PC52–62 use hireling faces in the same way; only `9npc01` has no doll.
- **Made here:** `pc17lhu` was not supplied. It is `pc19lhu` recoloured row by row to pc17's own resting arm.
- **Changed layers:** `pc21lhd`, `pc21lhu`, `pc22lhd` and `pc22lhu` got their top 3 rows filled, because a see-through
  line crossed the upper arm. Repeat this if new versions of these files arrive.
- The `9pc22` folder holds PC52's files.

## Contributed trolls and lizardfolk (2026-12-28)

- **`OpenYAMM-3.28-troll-remaster-23-24-images.zip`**: replaces MM8's two trolls, rows 23 and 24: the dolls of
  2026-12-23, all 112 faces and the guild pictures `npc1042` and `npc1041`. Its faces are named `trm23-` and `trm24-`;
  they are installed as `pc23-` and `pc24-`. Row 24's body moves back to 41, −51, the layout its doll was drawn on.
- **`OpenYAMM-3.30-lizardfolk-dolls-85-88.zip`**: new layers for rows 85–88 (`lzm3`, `lzf3`, `lzm4`, `lzf4`) with the
  same body positions, and the backgrounds of its patch: `xeenbghf` for row 85 and `6backdol` for row 87.
- **`OpenYAMM-3.27-portraits-v2.zip`**: already installed (e4803f7efc); all 336 frames are identical.
