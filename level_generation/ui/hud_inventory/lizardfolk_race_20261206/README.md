# Lizardfolk as a playable race: feasibility, 2026-12-06

Input: four art packs from the user (`~/Downloads/lizman 1.zip`, `lizman 2.zip`, `lizwoman 1.zip`, `lizwoman 2.zip`).
Each holds `PoseA`–`PoseD` and `Tail` (2048×1559 RGBA, all layers on one shared canvas) and 56 face frames
(2048×2090 RGBA busts). This folder holds the scripts, briefs and review pages; what is installed in the game is listed
under "Implemented" below.

Since 2026-12-17 four more lizardfolk portraits from the artist's own pack sit beside these four (rows 85-88): see
"Artist doll pack 0.3.3" at the end. The sections below record the first four.

## What the poses are

`diff.py` compares the poses pixel by pixel (`review/diff.png`):

- A: both arms hanging, hands open (unarmed).
- B: right arm raised forward with a fist (weapon held); the whole right arm changes from the shoulder down, and the
  left fingers relax.
- C: B with the left forearm turned into a fist (shield).
- D: C plus the tail. `Tail.png` is the same tail on its own.

These are exactly the states the engine's doll layers need. The figures were rendered in MM8's doll pose (raised
right knee, same arm angles).

## Doll fit

`fit.py` scales and moves PoseA onto the composited MM8 doll (body plus open hands, x2) to get the best silhouette
IoU (`review/fit_overview.png`; red = lizard outside the MM8 outline, blue = MM8 only):

| Set | on pc01 (male, type 0) | on pc02 (female, type 1) |
|---|---|---|
| lizman 1 | **0.81** | 0.54 |
| lizman 2 | **0.81** |  |
| lizwoman 1 | 0.56 | **0.79** |
| lizwoman 2 |  | **0.78** |

So the lizardman uses doll type 0 and the lizardwoman doll type 1. All their `v1` / `v2` armour, helm, belt, boots
and cloak art and the weapon anchors then apply unchanged. One scale serves all sets (source px × 0.636 → x2 doll px).
About 9–11 % of the lizard lies outside the MM8 outline: the tail, a 2–4 px sliver along the torso and thigh, and on
lizwoman 2 the head frill. The MM8 feet are larger, because they wear boots.

## Cutting the arms

`cut.py` makes every doll layer from the poses (body = the pixels that never change, with the tail baked in; each
arm layer = the pose's pixels inside the region that changes, cropped so its top-left sits on the doll type's
anchor from `doll_types.txt`):

| Layer (`character_data.txt` column) | Source |
|---|---|
| `bod` | PoseD minus both changing arm regions |
| `RHd` right hand open | PoseA, right arm region, at Right Hand Open |
| `RHu` right hand hold | PoseB, right arm region, at Right Hand Hold |
| `RHb` fingers over the grip | PoseB fist through MM8's own `pc01rhb`/`pc02rhb` alpha shape (keeps the weapon X anchor, which comes from this layer's width) |
| left open | PoseA, left forearm region, at Left Hand Open |
| left closed (shield) | PoseC, left forearm region, at Left Hand Closed |
| left hold (two-hander / grip) | PoseB, left forearm region, at Left Hand Hold |

The test renders (`review/*_states.png`: MM8 doll | lizard, unarmed, sword and shield, two-hander, leather,
plate with cloak and belt) follow the engine's layer order (cloak 52, body 60, hands 65, armour and helm 66,
boots and belt 67, weapons 70, fingers 75) and placement rules. Sword grips, shields, armour sleeves and boots
land where they do on the MM8 doll.

Hand finishing left:

- 360–720 changing pixels per set lie above or left of the arm anchors, mostly the right shoulder. They stay in the
  body as PoseD (the weapon pose), so the unarmed arm joins a slightly different shoulder. Armour hides it;
  the naked doll needs a touch-up.
- On the lizardwoman, the bikini strap edge near the right-arm cut is jagged (`review/hands_zoom.png`).
- The torso and thigh sliver can show beside narrow armour (red trousers beside leather armour on lizwoman 2).
  Fix it by painting the edge in or narrowing the body by a few pixels.
- Check the fingers overlay against a dagger, an axe and a staff as well as the sword.
- The final body is cropped, with Body X/Y set in `character_data.txt` (the test placed full x2 canvases at 0,0).

## Faces

The 56 frames follow MM8's slot order for head turns and the dodge and death poses (`review/*_faces_vs_*.png`,
MM8 row above each lizard row). `facecrop.py` crops one fixed window per family from the bust to the 118×158 oval
(`review/facecrop_both2.png`), at about 4 source pixels per native pixel. Gaps:

- No condition looks: 08 poisoned, 09 diseased, 12 stone, 11, 37–39 hurt, dead and eradicated (MM8 bruises and
  blood), 54 insane (red). The renders only change the pose there.
- Byte-identical frames: 34 = 35 = 36 in both lizmen, 34 = 36 in lizwoman 1. The MM8 dodge frames 35 and 36 duck
  the head down out of the oval.
- Expressions are faint (small mouth and eye range). MediaPipe verification (`../mm9_pc03_pilot_20261105/measure.py`)
  does not detect lizard heads.

The MM9 PC03 pilot (`../mm9_pc03_pilot_20261105/`) is the generated-portrait recipe: Codex image generation with an
accepted `pc07` x2 frame as the template for framing and state treatment, an identity master, then `extract.py`
registration at one scale for all frames.

## Decisions (user, 2026-12-06)

- Ship all four sets (lizman 1 and 2 on doll type 0, lizwoman 1 and 2 on doll type 1).
- Condition and dodge faces come from the artist: `ARTIST_BRIEF.md`.
- The race should be "similar to the Minotaur", toned down because it keeps helm and boots (doll types 0/1, not 2).

## Race spec draft (Lizardfolk, race id 11), mirroring the Minotaur

| | Minotaur (3) | Lizardfolk (11) |
|---|---|---|
| Doll | type 2: no helm, no boots | types 0/1: every slot |
| Stats (Standard and MAW) | Might 14/30 (+2), Intellect 7/20 (½) | Endurance and Speed 14/30 (+2), Intellect and Personality 7/20 (½) |
| Standard skills | Axe min E +1 (not class kind 2), Throwing min E, Plate min E +1, Bodybuilding +1 | Spear min E +1 for every class (no Throwing: not implemented yet; the user, 2026-12-06) |
| Classes | Cleric, Druid, Knight, Minotaur, Monk, Paladin, Ranger, Sorcerer | Cleric, Druid, Knight, Monk, Paladin, Ranger, Sorcerer (no own class) |
| MAW skill rules | Dagger forbidden, Axe min E | Spear min E |
| MAW flat +3 | Axe | Spear |
| MAW passive | dual-wield axes | none |
| MAW resistances | none | none |

## Implemented (2026-12-06)

The user: "implement it into the game both mmmerge and maw, make maw passive that it can dual wield spears".

- Art: `build_race_assets.py <folder with the four packs> <out>` cuts every layer and installs nothing itself; its
  output (256 PNGs, 0644) went into `assets_dev/engine/icons_x2/`: `lzm1 lzm2 lzf1 lzf2` + `bod rhd rhu rhb lho lhd
  lhu`, faces `<prefix>-01..56`, NPC portraits `npc8043..8046` (Adventurer's Inn roster).
- Portraits: `character_data.txt` rows 79 lzm1, 80 lzf1, 81 lzm2, 82 lzf2 (male doll type 0, female doll type 1,
  race 11, world tag mm8 like the other base portraits).
- Standard (MMMerge): `class_starting_stats.txt` "Lizardfolk (11)" (the first unused race column): Intellect and
  Personality 7/20 at step 1/2, Endurance and Speed 14/30 at step 2, the rest human (MAW reads the same table);
  `race_skills.yml` Spear +1 and Expert from the start for every class line (the user, 2026-12-06: "at least expert
  every line, do not exclude any line"), no Throwing until throwing weapons exist;
  `character_selection.yml` race 11 with Cleric, Druid, Knight, Monk, Paladin, Ranger, Sorcerer, offered on every
  continent that offers the Minotaur.
- MAW: `rulesets/maw/content/character_selection.yml` (the Zombie's sixteen classes) and `race_skills.yml`;
  `MawClassRules.cpp` race 11 with Spear +3 (+1 per 10 levels) and a race note; the passive in
  `MawItemRules::wield`: a spear in each hand from Expert in Spear, a halberd one-handed from Master;
  `GameMechanics::resolveCharacterEquipPlan` lets a second spear into the off hand when the rules allow it (a shield or
  sword beside a spear still needs Spear Master). `tools/maw_site/classes.py` and `devdocs/maw/data/race_bonuses.yml`
  know the race.
- Co-op: `CoopBodies.cpp` gives race 11 MM8's lizardman models (a lizardwoman too).
- Tests: `MawClassTests` (wield rules), `InventoryEquipRegressionTests` (two spears, shield refused below Master),
  `MergedBaseTablesTests` (race count 12, the stats row, race skill rules, voice set 97). Full unit suite passed.
- In game: `testparty mid lizardfolk` (MAW debug console; `rulesets/maw/debug/test_parties.yml`) gives five
  lizardfolk in mid-game gear; the dolls render with helmets, boots, belts, cloaks, shields and weapons.

Faces (rebuilt 2026-12-06, the user: "the portrait cant have a body, just the face, cut an oval like the others";
"generate the missing conditions yourself, needs to fit the overall art"):

- Face-only crop like MM6-MM8's: each set's head is measured once on frame 01 (`SETS[...]['head']`: centre, skull
  width, eye, mouth and chin rows on the 2048x2090 bust); the window puts the eye line on row 77 of 158 and the chin
  on row 146, where MM8's faces have them (pupils on rows 73-84: pc01 75, pc02 77, pc05 74, pc10 84, pc23 80, pc15
  73; the user: "the head should be higher, base it on the eye-line of other portraits"), centred left to right on the
  face's own axis (`axis`: eye corners and mirror symmetry, within 0.5 px of the frame's centre; MM8's own faces are
  within -1.5..+2); below the nose an ellipse round the jaw and a neck tapering to the frame's bottom stay; above it
  the head keeps its own silhouette (crest, frill, spikes). Size: three independent reviews (2026-12-06, the user:
  "too big, too wide, too zoomed in compared to others?") all found the head fitted eye-to-chin over rows 77-146 too
  wide (bare skin edge to edge, pupils 56-64 px apart against MM8's 35-48, cheeks clipped by the oval) and proposed
  0.87-0.88 of it with the eye line on row 75-82 and a neck like MM8's; built as `HEAD_SCALE` 0.88, `EYE_ROW` 80. The same cut for every frame (tracking the head per frame by phase correlation was tried and
  cut turned heads worse). Roster portraits (npc8043-8046) are close-ups cut just under the chin, as MM8's.
- Condition frames 08, 09, 11, 12, 37, 38, 39, 54 are Codex image generations (`CODEX_BRIEF.md`,
  `run_codex.sh <set>`): the artist's frame of the slot (`build_race_assets.py --gen-inputs <src> gen_inputs`)
  repainted on the surface only; the build keeps the artist's silhouette and takes the colours
  (`generated/<set>/face_NN.png`, run records beside them). All 32 kept their pose (alignment shift 0). Dodge 35/36
  stay shifted copies of 34.
- An artist re-render of any slot replaces the generated one: delete its `generated/<set>/face_NN.png`, put the new
  frame in the source folder, rebuild and copy the faces over the installed PNGs.

"Lizardfolk" and the MAW note are new texts for the next `tools/l10n.py extract`.

## Voices (2026-12-06)

The user: "we can generate lizardman/lizardwoman from elevenlabs if it will work ... doesnt make sense to reuse other
races". Workspace `level_generation/sounds/lizardfolk_voices_20261206/`: `script.py` (four voice descriptions, 84
lines over the MM6-MM8 sound types), `gen_jobs.py` -> `jobs.yml`, `install.py`, `review/index.html` (every take).

- Four Voice Designs (852 credits): previews read by two Whisper models (all clean) and the set furthest apart picked
  with `voices.py designs` (Male A p3, Male B p2, Female A p2, Female B p1).
- All four sets are installed, one per portrait. The account holds at most 30 custom voices and was full, so the
  slot was recycled (the user, 2026-12-06): `tools/run_elevenlabs.sh delete-voice <jobs.yml> vd_<set>` once a set's
  lines were rendered, then `create-voice` for the next. Male A, Male B and Female A are deleted from the account
  (picks.yml `voice_deleted`), Female B stays saved. To re-render a line of a deleted voice, run `create-voice` for
  its design first (a slot must be free), then `gen_jobs.py` (the new `voice_id` changes its jobs), `run`, `process`.
- Lines: 84 per set, about 684 credits each (3 663 charged in all). Whisper rule passes: Male A 72, Male B 68, Female
  A 74, Female B 73 of 81 spoken lines after retakes (`TAKES` in `gen_jobs.py`, the passing take chosen in picks.yml).
  The rest are homophones (prey/pray, Whoa/Woah), hisses and the laughs and coughs of the audio tags; Female B's
  "The spell waits" is heard as "This bell waits" in all three takes (the same sounds run together). Loudness
  matched to the MM8 voices.
- Installed: `engine/audio/voices/lizardfolk/v<set>_<slot>.wav` (IMA ADPCM 22 kHz mono), sounds 9400-9783 in
  `engine/data_tables/sounds.txt`, voice sets 97 (Male A, row 79 lzm1), 98 (Male B, row 81 lzm2), 99 (Female A, row
  80 lzf1) and 100 (Female B, row 82 lzf2) in `character_voices.txt`, each the default voice of its portrait.

## Artist doll pack 0.3.3 (2026-12-17)

The artist sent `lizardmen_dolls-0.3.3.zip`, a named mod (`mod.yml`, a `character_data.txt` override) with four new
lizardfolk: clothed bodies (tunic, wrap, belts, bracers), new heads (an orange-crested green pair, a blue-finned pair)
and all 56 face frames painted by the artist, the condition frames included. The mod overrode rows 79-82; the user
(2026-12-17): "restore the old four, these ones are another ones". So they are four more portraits in the base:

| Row | Prefix | Pack files | Body X, Y | Background | Roster | Voice set |
|---|---|---|---|---|---|---|
| 85 | `lzm3` | `lzm1*`, `ydm1-` | 26, -32 | `backdolm` | 8049 | 97 |
| 86 | `lzf3` | `lzf1*`, `ydf1-` | 58, -47 | `backdolm` | 8051 | 99 |
| 87 | `lzm4` | `lzm2*`, `ydm2-` | 25, -36 | `backdoll` | 8050 | 98 |
| 88 | `lzf4` | `lzf2*`, `ydf2-` | 58, -52 | `backdoll` | 8052 | 100 |

- Doll layers and faces copied under the new prefixes into `assets_dev/engine/icons_x2`; Body Y and Background are
  the pack's values (each colour pair shares a backdrop), Body X as rows 79-82. `tools/cook_ui_textures.py` (desktop
  and `--profile android`) cooked `faces_lz{m3,f3,m4,f4}`. The voices are the first four's sets, shared until these
  get their own.
- The pack had no roster portraits of the new heads (it kept the old `npc8043`-`npc8046`). `npc8049`-`npc8052` were
  cut from each set's frame 01 (90 px wide window centred, bottom on row 128, Lanczos to 126x146 on the old painted
  backdrop): about 1.4x upscaled, so slightly soft. Sharper ones from the artist would replace them.
- Checked in game (MAW `testparty mid lizardfolk`, character screen, fully geared and with most gear taken off; the
  art was first tried in rows 79-82, and the fifth member is row 85 after the move): weapons sit in the fists,
  shields, helms, boots and belts fit, bare feet stand on the floor line, arms join the bodies cleanly.
