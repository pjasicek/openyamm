# Player characters and paperdolls

Back to the [modding root](README.md).

**What a mod carries.** A content mod adds a player character on an existing body: a portrait (`character_data`)
that reuses a doll of the game with a face of its own, an adventurer (`roster`) who wears it, and a hand-in that
recruits the adventurer ([A PC in a content mod](#a-pc-in-a-content-mod), below). Each doll slot (body and hand
layers) draws a layer of the game or an icon of the mod's own (`<mod>_...` in its `assets/icons_x2/`), so a mod may
paint its own layers for an existing doll type. Equipment art fitted to such layers and new doll shapes are not mod
content yet: `ItemTable.cpp` accepts doll types 0–5 only, and
`complex_item_pictures.txt` is on the planned list ([table inventory](../plans/MOD_TABLES.md), "Item art"). Reuse an
existing doll type (body layout); do not plan a new shape. The bench (below) checks portraits and doll layers either
way.

## What a PC is made of

- **Portrait set**: 56 frames, 118 × 158, transparent, in `assets_dev/engine/icons_x2/`: `<prefix>01.png` …
  `<prefix>56.png` (MM6 sets, `girla01`) or `<prefix>-01.png` … (MM7/MM8, `pc01-01`). Table:
  `character_data.txt` column `Face pics prefix`.
- **Face atlas**: `faces_<set>.oytex` and `faces_<set>.yml` beside the frames, written by
  `tools/cook_ui_textures.py`.
- **Doll layers**: body `bod`, left hand `LHd` `LHu` `LHo`, right hand `RHb` `RHd` `RHu` (some rows also name a head
  and two extra pieces), in `icons_x2`. Table: `character_data.txt` columns `bod` … `RHu`, `Body X`, `Body Y`,
  `Paperdoll type`.
- **Doll type**: 0 human male, 1 human female, 2 minotaur (no helm, no boots), 3 troll, 4 dwarf, 5 dragon (wears
  nothing). Table: `doll_types.txt` (slots worn, hand points).
- **Equipment art**: `<item Pic File><suffix>.png` per doll type (below). Tables: `complex_item_pictures.txt` (X/Y
  per type t0–t5), `complex_item_picture_offsets.txt` (exceptions per portrait).
- **Expressions**: which frame each event shows, for how long and which face fits: [portrait frames](PORTRAIT_FRAMES.md)
  (tables `face_animations.txt`, `portrait_frame_data.txt`).
- **Voice**: a voice set id in `character_data.txt` `Def voice`; sound ids per event and set in
  `character_voices.txt`.
- **Creation and recruits**: race and class choices in `character_selection.yml`; recruitable adventurers in
  `roster.txt`.
- **Layer order**: the character screen's draw order and positions, `assets_dev/engine/ui/gameplay/character.yml`.

All tables are in `assets_dev/engine/data_tables/`. Example row: `character_data.txt` row 39 (MM6 `girla`): type 1,
body at 60 / −47, layers `grlabod`, `grlalhd`, `grlalhu`, `grlalho`, `grlarhb`, `grlarhd`, `grlarhu`, faces `girla`.
The doll canvas is 175 × 378 logical pixels, drawn at 2× (350 × 756) from the `icons_x2` art. A layout measured in
physical pixels right and down becomes table X = physical X / 2 and table Y = −physical Y / 2.

## The bench

The paperdoll bench is a static page built from this repository by
[tools/paperdoll_bench](../../tools/paperdoll_bench/README.md): its art (doll layers per body and portrait, reference
items, the modder pack) is generated from `assets_dev`, so a local build shows your checkout's tables and icons,
including rows you have added in a development checkout. Build, check and serve it from the repository root (Python
with Pillow, NumPy, SciPy and PyYAML, the `assets_source` submodule; the check needs Playwright and installed Google
Chrome):

```sh
python3 -B tools/paperdoll_bench/build_site.py --out output/paperdoll_bench/site    # base, layers, ZIP, PC tabs
uv run --with playwright python tools/pc_art/test_site.py output/paperdoll_bench/site --captures output/paperdoll_bench/shots
python3 -m http.server 8899 --bind 127.0.0.1 --directory output/paperdoll_bench/site
# open http://127.0.0.1:8899/ (#portraits, #paperdolls)
```

The hosted copy, <https://oyeditor.jasicek.net/paperdoll/>, is the same page built from this repository and uploaded
by `tools/paperdoll_bench/deploy.sh`; it shows the shipped tables. Either way the page runs entirely in the browser;
nothing is uploaded. It has three tabs:

- **Equipment fitting** (the default page): drop one PNG or a set named with a body suffix (`myarmor_v1.png`,
  `myarmor_v1a.png` … `myarmor_v5a.png`), at 2× (350 × 756) or 1× (175 × 378). Move it, snap it to the reference
  shape, compare against a reference item ghost, the feet zone and the armour length lines. "This item on every
  body" lists the files and X/Y per body. "Copy row" gives a tab-separated `complex_item_pictures.txt` row; "Save
  cleaned PNG" saves the art.
- **PC portraits** (`#portraits`): download an example's starter ZIP, paint 56 frames (118 × 158) or one sheet of
  7 × 8 cells without gaps (826 × 1264), drop them back ("Choose PNGs"; a drop on a tile sets that slot), play the
  idle and speech loops, filter missing slots. "Export my ZIP" holds only your art and a checklist of what is missing.
  Slot meanings: [portrait frames](PORTRAIT_FRAMES.md); the tool's own tips are in `tools/pc_art/frames.txt`.
- **Paperdolls** (`#paperdolls`): download `openyamm_paperdolls.zip` (about 18 MB: bodies, masks, a fitted example
  per body), paint each layer at the example's own size, drop them. Views: Inspect, Assembly, Mask, Differences,
  Joins; "Try on game items" and "Show all on my doll" dress your doll in every fitted armour, helm, belt, boots
  and cloak of its type. The match score is the intersection of visible pixels over their union against the
  published mask. Each doll shape keeps its own draft in the tab: export before you reload.

The bench assigns no character identity, filename or table row and installs nothing.

**Automating it.** `tools/pc_art/test_site.py` (the check above) takes the local site folder or the hosted URL
(`https://oyeditor.jasicek.net/paperdoll/` in place of the folder); it checks the page itself. To push your own
layers and portraits through the workshop and read the match per hand pose, adapt
`level_generation/ui/mm6_heather_pc_20261217/bench_check.py`
(`uv run --with playwright python bench_check.py [site folder or https URL]`, default `output/paperdoll_bench/site`):
its `serve()` comes from `test_site.py`. It closes Chrome on every exit path; keep that.

`tools/paperdoll_review/`, the older internal reviewer, is for maintainers only (it needs the private HUD authoring
bank).

## A new PC on an existing doll: the worked example

[level_generation/ui/mm6_heather_pc_20261217/README.md](../../level_generation/ui/mm6_heather_pc_20261217/README.md)
turns an MM6 NPC portrait into a full PC (prefix `girle`, `character_data.txt` row 89, doll of `girla`, type 1).
Its scripts and Codex briefs are in git; its images (masters, sheets, layers, review shots) are not. Its doll builder
`girle_dolls.py` descends from the MM9 PC doll builder in
[level_generation/ui/hud_inventory/mm9_pc_dolls/](../../level_generation/ui/hud_inventory/mm9_pc_dolls/README.md)
(`dolls.py`, `install.py`) by way of the Kreegan race's builder (`../kreegan_race_20261216/`), a recipe that is not
published. Steps:

1. **HD masters** with Codex image generation (`run_codex.sh`, briefs `masters/BRIEF_FACE.md`,
   `doll/girle/brief_pose_a.md`, `brief_arms.md`, `brief_head.md`): one face master from a clean, large source of
   the face, with three frames 01 of a shipped family as framing and style; one doll pose painted over the donor
   doll's pose, then the arm poses.
2. **Portraits**: two Codex sheets of 28 slots (A = 01–28, B = 29–56, 7 × 4) from a template family of the same sex
   and head, then extraction into 56 frames with one head scale for all. The method is the
   [PC portrait playbook](../../level_generation/ui/hud_inventory/mm9_pc_portraits/PLAYBOOK.md) and its
   `portraits.py` (`survey`, `prepare`, `extract`, `measure`, `verify`, `repair`, `sheet`); `girle_portraits.py`
   (in git) is its MM6 wrapper (template frames named without a hyphen, `girla01.png`, and its own family
   measurements) with the same commands plus `measure-template`. Neither command line runs on a clean checkout: both
   read `characters.json` and `mappings/*.json` beside them, which are not in git, and `portraits.py` reads MM9
   portraits from our private `mm9/` extraction. What does run is `portraits.py`'s `slot_usage()` (tracked tables
   and engine sources only; `tools/pc_art/build.py` uses it for the bench's slot notes). Use the playbook's rules
   and briefs (`girle/brief_A.md`, `brief_B.md`), paint on the bench's starter ZIP, and check every state slot
   (02–12, 37–39, 54) against frame 01 by eye. The expression gate
   `level_generation/ui/mm6_heather_pc_20261217/delta_gate.py` compares MediaPipe blendshape measurements
   (`measure`, with MediaPipe set up as in the playbook's "Prerequisites").
3. **Doll layers** (`girle_dolls.py prepare|arms|build|sheet`): every layer keeps the donor layer's exact alpha,
   size and origin, colours from the painting, so all equipment of that doll type fits as on the donor. Then
   `check_joins.py` (see-through pixels at the arm joins; the donor's own count is the bar) and the bench's Joins
   view.
4. **Bench**: in the Paperdolls tab, Match (visible pixels of your layers against the published body mask,
   intersection over union) equal to the donor's in every hand pose, and 56 of 56 portraits load. girle scored
   99.91–99.92 % in all six poses, as girla does, with the layers as first built; the installed layers, cut to a
   smoothed outline just inside the native one (equipment covers that band), score 95.9–96.2 %.

## A PC in a content mod

The example mod's moon hunter Ysolde
([examples/mods/bloodmoon_isle](../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/mod.yml)) is the whole route:
a face of her own on the game's MM7 woman `7pc07`, an adventurer of the roster, and a hand-in in Evenmorn's tavern
that brings her into the party once the cult's pact is broken.

1. **Numbers.** Declare `idRanges` `characters` (the portrait, a `character_data` number) and `roster` (the
   adventurer). The game's portraits are 1–91, 5001–5024 and 9001–9059; its adventurers 1–52 and Xeen's 401–499.
   `oymap mod new` proposes free ranges.
2. **The face.** 56 frames of 118 × 158 (transparent) in the mod's `assets/icons_x2/`, named
   `<mod>_<name>01.png` … `<mod>_<name>56.png` (`bloodmoon_isle_hunter01.png`): the icon lookup finds them by name,
   as the mod's item icons. Paint them on the bench's PC portraits tab (its starter ZIP has the slot meanings), or
   generate them as the example does
   ([source/portraits/](../../examples/mods/bloodmoon_isle/source/portraits/README.md): one identity master and two
   Codex sheets of 28 slots over the donor family's frames, then extraction with one head scale). Frame 01 is
   required; a missing frame shows frame 01 (`oymap mod check` warns how many are missing), never a crash. Then
   `python3 tools/cook_mod.py <mod folder>` cooks the frames into one face atlas, as the game's own sets are
   (`faces_<mod>_<name>.oytex` and `.yml` beside them, BC7 for desktop and ASTC for Android in
   `cooked/android/assets/icons_x2/`): the HUD draws the face from it, and `oymap mod zip` ships frame 01 (character
   creation, menus) with the atlas and leaves the other 55 out
   ([TEXTURES_AND_PROPS.md](TEXTURES_AND_PROPS.md#cooking)). Uncooked frames still work, each its own texture.
3. **The portrait** (`tables/character_data.yml`, `{table: character_data, append: ...}`): copy the donor row of the
   body you reuse (its `doll_type`, `body_x`, `body_y`, `background`, `body` and hand layers, `voice`, `sex`, `race`)
   and give it your `face_prefix` (`bloodmoon_isle_hunter`). Every layer must be a layer some game row draws, or an
   icon of the mod's own (`<mod>_...`); a game row's prefix (`7pc07-`) is accepted too. `available_at_start: x`
   offers it at party creation, in the portrait picker's Custom list, or in a world's list when `world` names one
   (`mm6`, `mm7`, `mm8`); the default `-` keeps it for recruits only. Every field, its range and its meaning: `characterDataModTable` in
   `game/content/ContentModTableCatalog.cpp`.
4. **The adventurer** (`tables/roster.yml`, `{table: roster, append: ...}`): `name`, `class` (the game's class name:
   Ranger, Archer, Cleric, ...), `picture` = the portrait's number − 1 (7001 → 7000), `level`, stats, skills as
   `<skill>_mastery` (B, E, M, G) and `<skill>_level` (`bow_mastery: E`, `bow_level: 5`), spells per school
   (`fire_spells: 3`), `item1` … `item10` (game items below 1000, plus 1000 per enchantment level) and the `blurb` the
   Adventurer's Inn shows. With `api: "1.3"` (after v3.30) also the newer skills, `<skill>_mastery` and
   `<skill>_level` alike: `runes`, `fury`, `summoning`, `arcane`, `throwing`, `energy_guns`, `energy_blades`,
   `shield_tech`, `hacking`, `cover`, `mana_shield`, `enlightenment`, `retaliation`, `implants`, `hellfire`, `void`,
   `brood`, `dominion`. Runes, Fury and Summoning know their abilities from the mastery; the others with spells take a
   count (`arcane_spells: 4`, also `hellfire`, `void`, `brood`, `dominion`). A skill the active ruleset or world does
   not use (MAW's Cover in Standard) does nothing there. Every field, its range and its meaning: `rosterModTable` in
   `game/content/ContentModTableCatalog.cpp`.
5. **The recruit** (`tables/hand_ins.yml`): a hand-in with `recruit: <roster number>` on an NPC's topic. When its
   requirements are met (`requires_qbits`, items, gold, as any hand-in) the adventurer joins through the game's own
   recruit, the one MM8's adventurers use: into the party, with the offering NPC leaving its place; with a full party
   (or in Solo) to the Adventurer's Inn, where the NPC moves too. While the adventurer is in the party or at the inn,
   the topic says its `not_ready_text`. The recruit is the mod's own adventurer or one of a mod it requires.
6. **Check.** `openyamm-studio/build/oymap mod check <mod folder> --assets assets_dev --mods <mods folder>` checks the
   layers, the face's frames, the picture, the recruit and the
   numbers, as the game does when it starts; the game refuses the mod with the same messages. A save made with the
   mod's adventurer in the party needs the mod to continue (the save's mod record), like every save of a content mod.

For the NPC dialogue portrait use [a numbered icon](HOUSES_AND_NPCS.md) in the mod's NPC range. You can
[fit equipment and add voices](TABLES.md#choosing-a-table) for the existing doll types. A new doll shape
still needs engine support.

## Install and check in the game (development checkout)

- Frames and layers into `assets_dev/engine/icons_x2/` (lower-case names, mode 0644), a `character_data.txt` row
  copied from the donor's with your layers, prefix, voice and race, and an empty `World` (the picker's Custom list;
  a world id there is for that world's own or MMMerge's portraits), then the face atlas:
  `python3 tools/cook_ui_textures.py`, then `python3 tools/cook_ui_textures.py --verify` (0 problems).
- A tour of the character screen with the `doll` console command
  (`doll <member> portrait <character id> | equip <slot> <item id> | clear | show`; slots `mainhand`, `offhand`,
  `bow`, `armor`, `helm`, `belt`, `cloak`, `gauntlets`, `boots`, `amulet`, `ring1`…):

  ```yaml
  output_dir: /abs/path/review/ingame
  exit: true
  steps:
    - wait: 4
    - console: doll 1 portrait <row>
    - console: doll 1 clear
    - capture: hud
    - console: doll 1 show
    - wait: 1.5
    - capture: doll_unarmed
    - console: doll 1 equip armor 94
    - console: doll 1 equip helm 109
    - console: doll 1 equip cloak 122
    - console: doll 1 equip belt 117
    - console: doll 1 equip boots 132
    - console: doll 1 equip mainhand 6
    - wait: 1
    - capture: doll_plate
  ```

  ```sh
  SDL_AUDIODRIVER=dummy tools/heavy.sh 6 ./tools/run_game.sh --isolated pc_check --world mm6 --map oute3.odm \
      --seconds 60 --set video.vsync=true --set debug.console=true \
      --set debug.menu_input_tour_path=/abs/path/tour_doll.yml
  ```

  Look at the HUD portrait and every capture: elbows, the outline against a dark cloak, plate with a two-hander.

## Equipment art per doll type

A worn body piece draws `<Pic File><suffix>.png` (`Pic File` from `items.txt`) and falls back to its inventory icon.
Suffix `vN`, `N` = doll type + 1: armour `vN` with a right-hand weapon and `vNa` without (each falls back to the
other; 10 files for types 0–4), helm and boots `v1 v2 v4 v5`, belt `vN` (5), cloak `vNa` only (`v1a v2a v5a`; the
minotaur and the troll use `v1a`). Gauntlets, shields and weapons have no doll files. Each file is drawn at its
item's `complex_item_pictures.txt` point for that type. Rules and references:
[level_generation/ui/hesper_paperdoll/README.md](../../level_generation/ui/hesper_paperdoll/README.md) and
[MM9 armour paperdoll AI generation](../mm9/MM9_ARMOR_PAPERDOLL_AI_GENERATION.md).

The route we run: take a shipped reference item of the same kind and length whose fitted files set the canvas,
silhouette and position; cut its alpha to a target (no feet under armour); generate one Codex painting per doll type
on that target; fit the painting into the exact target alpha; check on every doll and pose.

```sh
python3 tools/mm9_import_discovery/fit_mm9_ai_equipment_variant.py --source <codex.png> \
    --target <reference_cut_v2.png> --output <myarmor_v2.png> --report <fit.json> --background-mode magenta \
    --strict-magenta-despill
python3 tools/mm9_import_discovery/render_paperdoll_equipment_preview.py --item-id <id> --doll-types 0,1,2,3,4 \
    --mode complete --extra-icon-root <folder with your files> --extra-icon-scale 2 --output <sheet.png> \
    --report <report.json> --fail-on-issues
```

The preview reads the engine tables (and MM9's in `assets_dev/worlds/mm9/data_tables/`). Give your item's rows in
your own files with `--extra-items-table <items.txt>` and `--extra-complex-picture-table <complex_item_pictures.txt>`
(same columns as the engine tables), or add them to a development checkout; `--character-ids <row>` checks one
portrait's own adjustments. Then the bench's Equipment
fitting tab (drop the set, "Copy row") and the `doll ... equip` tour above. The Hesper project's
`scripts/paperdoll.py prepare|codex|candidates|fit|review|bench|install|glove` automates the whole route but reads
private design and stage paths; use it as a pattern, with its `CODEX_BRIEF.md` and `pieces.yml`.
