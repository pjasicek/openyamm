# Rise of Baa 3D assets: handoff for fixes and follow-up work (2026-12-12)

The [post-release handoff](handoff_20261212/RESUMED.md) tracks the 18 family repaints, the Corrupted Elf
head, the animation changes and the close-up audit. Magog King keeps the original Devil paint with its own
colours. See the [repaint plan](lanes/T2R_PLAN_20261212.md) for scope and [ledger](LEDGER.md) for installs.
Check the family's `creature_3d_progress.json` and reconcile any unknown Meshy result before paying for another job.

Every Rise of Baa family has a model available, including the Dire Wolf Yearling which uses an existing wolf.
The roster also includes the Brown Bear for the Summoner. Most of the bindings still await the H3 gameplay layer.

Read this file when the user asks for a fix, a polish or a question about any `rob_*` model, or when the Rise of Baa
layer (H3) needs the models. It holds:
- where everything is;
- one row per family with its monster ids and project;
- how to change a family and reinstall it;
- how the composite viewer works;
- what is still open.

[FINAL_REPORT.md](FINAL_REPORT.md) records the first installation, before the repaints and audit fixes.
The first orchestrator's stop handoff (lane state on 2026-12-11) is kept as
[lanes/HANDOFF_20261211_first_stop.md](lanes/HANDOFF_20261211_first_stop.md).

To start a new session, give it: "Read `level_generation/creatures/rise_of_baa/HANDOFF.md`, then fix …".

## 1. Read first

1. This file, then the family's own project README (§3 gives the folder). Each README opens with its installed state
   and handoff: files, sha256s, which scripts rebuild what and in what order, gates and accepted faults.
2. `LEDGER.md` here: the dated log of the whole job. Search it for the family name.
3. For any rebuild, the playbooks the job followed: `ORCHESTRATOR.md` §2 lists them (HD masters, humanoid and
   non-humanoid playbooks, creature textures, texture quality pass, LOD and reduction). `ORCHESTRATOR.md` §4 gives
   the route per kind:
   - **N:** new model (Meshy Smart Topology from Codex masters, own or donor rig);
   - **V:** new parts on a base's rig;
   - **R:** a new paint on a base's mesh;
   - **T:** colour tiers on a base, with a region mask and ramps, 0 credits.
4. The game side: [devdocs/hotn/RISE_OF_BAA.md](../../../devdocs/hotn/RISE_OF_BAA.md) and
   [MODELS_3D.md](../../../devdocs/hotn/MODELS_3D.md) (the family table and where models live).

## 2. Where things are

| What | Where |
|---|---|
| Installed sources (the authority) | `assets_source/engine/models/rob_*.glb` (94 files), `rob_*.cook.yml` sidecars beside them |
| Cooked runtime copies | `assets_dev/engine/models/rob_*.glb`; **never edit them**, they come from `install_model.py` |
| Projects (one per family) | `level_generation/creatures/rob_<family>_claude/` (imp and spider under `n/`); export, scripts, review sheets, viewer |
| Draft bindings | `bindings_draft.yml` here: one block per family (`# >>> L<n> <family>`, install sha in the header comment) |
| Composite viewer | `viewer/index.html` + `viewer/families.json` (§5) |
| Maestro's art (the identity authority) | `native/<set>/` here (`standing_views.png`, every frame per view, `info.json`), extracted by `scripts/extract_native.py` from `reference/hotn_mods/rise_of_baa_2.0/` (git-ignored) |
| Mod tables (reference only) | `reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0/Data/Tables/MonList.txt` (heights, radii, sounds), `DataFiles/MONSTERS.txt`; bestiary sheets `reference/hotn_mods/analysis/rob_bestiary/` |
| HD masters | each project's `references_hd/`; the master lane's record of every set is `lanes/L1_HANDOFF.md` |
| Lane briefs and rules | `lanes/L*.md`, `lanes/RESUME_20261211.md` (rules for restarted lanes), `lanes/REVIEWER.md` (three-reviewer rule) |
| Sounds (staged, not installed) | `audio/install/` (56 WAVs, ids 48000-48139), `audio/sound_bindings.yml`, `audio/SOUNDS.md`, review page `audio/review/index.html` |
| Shared job scripts | `scripts/` here (§4.3) |
| Triangle record | `../REDUCTION_LEDGER.md` (a row for each model reduced in this job) |

## 3. Families

Monster ids are those in `bindings_draft.yml`. The Summoner layer also binds some of these models: see §6. The
Archdevil Executioner, Magog King and the Archdevil are all variants of `rob_devil`, so a change to the devil's rig or
clips may need carrying over. Each project README says what it took from its base.

| Family (viewer id) | Kind | Monster ids | Project | Installed files (rob_*.glb) | Base |
|---|---|---|---|---|---|
| Imp (`imp`) | N | 679 | `rob_imp_claude/n/` | rob_imp | new model on the Legends of Might and Magic GARGOYLE skeleton and flight clips, plus its own tail |
| Pit Fiend and Pit Lord (Baa devil) (`devil`) | N | 664-666, 680 | `rob_devil_claude/` | rob_devil | new model on the MM9 STAGE1DEMON skeleton and clips |
| Archdevil (boss) (`archdevil`) | V | 672 | `rob_archdevil_claude/` | rob_archdevil | rob_devil |
| Archdevil Executioner (`executioner`) | V | 667-669, 671 | `rob_executioner_claude/` | rob_executioner, rob_executioner_scythe | rob_devil |
| Horned Demon (A, B, C) (`horned_demon`) | N | 670, 676-678 | `rob_horned_demon_claude/` | rob_horned_demon | new model on the MM9 GEZZAMPT skeleton and clips |
| Blackfang, Blood and Plague Rat (`rat`) | R | 727-729 | `rob_rat_claude/` | rob_rat | worlds/mm6/models/mm6_rat.glb |
| Infected Dead, Putrid Walker, Plague Zombie (`zombie`) | R (A, B) + V (C) | 772-774 | `rob_zombie_claude/` | rob_zombie, rob_zombie_forearm (A, B); rob_plague_zombie, rob_plague_zombie_pickaxe (C) | worlds/mm7/models/mm7_m438.glb |
| Plague, Rotting and Pestbringer Ghoul (`ghoul`) | R | 745-747 | `rob_ghoul_claude/` | rob_ghoul | worlds/mm7/models/mm7_m470.glb |
| Monk, Penitent and Flagellant of Baa (`monk`) | R | 781-783 | `rob_monk_claude/` | rob_monk | worlds/mm6/models/mm6_mnk1.glb |
| Night, Blood and Plague Bat (`bat`) | R | 760-762 | `rob_bat_claude/` | rob_bat | worlds/mm6/models/mm6_bat.glb |
| Hell Hound and Cerberus (`cerberus`) | R | 682-684 | `rob_cerberus_claude/` | rob_cerberus | worlds/hesper/models/hh_cerberus.glb |
| Soldier, Guard and Lieutenant of Baa (`soldier`) | R | 703-705 | `rob_soldier_claude/` | rob_soldier, rob_soldier_glaive, rob_soldier_spear | worlds/mm6/models/mm6_gua.glb |
| Serpentfly, Venom and Plague Serpentfly (`serpentfly`) | R (base changed) | 724-726 | `rob_serpentfly_claude/` | rob_serpentfly | worlds/mm9/models/mm9_dfly.glb |
| Whispering, Tempest and Storm Elemental (`storm_elemental`) | R (base changed) | 817-819 | `rob_storm_elemental_claude/` | rob_storm_elemental | worlds/mm6/models/mm6_djn.glb |
| Plague, Rotting and Doom Hydra (`hydra`) | R | 790-792 | `rob_hydra_claude/` | rob_hydra | worlds/mm7/models/mm7_m266.glb |
| Cracked, Blight Terra and Magma Elemental (`earth_elemental`) | R | 814-816 | `rob_earth_elemental_claude/` | rob_earth_elemental | worlds/mm8/models/mm8_m504.glb |
| Venom, Frost, Inferno, Rotting, Void and Ashen Dragon (`dragon`) | R | 748-750, 754-756 | `rob_dragon_claude/` | rob_dragon | worlds/mm7/models/mm7_m182.glb |
| Corrupted Angel (`corrupted_angel`) | R | 658-660 | `rob_corrupted_angel_claude/` | rob_corrupted_angel | worlds/mm7/models/mm7_m150.glb |
| Blight Skeleton, Bone Knight and Grave Knight (`skeleton`) | R | 799-801 | `rob_skeleton_claude/` | rob_skeleton | worlds/mm7/models/mm7_m398.glb |
| Corrupted, Fallen and Doom Titan (`titan`) | R | 757-759 | `rob_titan_claude/` | rob_titan, rob_titan_sword | worlds/mm7/models/mm7_m414.glb |
| Corrupted, Withered and Fallen Djinn (`djinn`) | R | 766-768 | `rob_djinn_claude/` | rob_djinn | worlds/mm6/models/mm6_djn.glb |
| Corrupted, Razorclaw and Fallen Griffin (`griffin`) | R | 784-786 | `rob_griffin_claude/` | rob_griffin | worlds/mm7/models/mm7_m258.glb |
| Plague, Carrion and Evil Harpy (`harpy`) | R | 787-789 | `rob_harpy_claude/` | rob_harpy | worlds/mm7/models/mm7_m262.glb |
| Carrion, Corrupted and Fallen Roc (`roc`) | R | 793-795 | `rob_roc_claude/` | rob_roc | worlds/mm7/models/mm7_m390.glb |
| Plague, Venom and Black Drake (`drake`) | R | 751-753 | `rob_drake_claude/` | rob_drake | worlds/mm8/models/mm8_m560.glb |
| Dire Wolf Yearling (`dire_wolf`) | Reuse (no model) | 910-912 | `rob_dire_wolf_claude/` | – (binds `mm8_wolf`, skin `wolf_a`) | worlds/mm8/models/mm8_wolf.glb |
| Apostle, Harbinger, Ritualist of Baa (winged priests) (`winged_priest`) | V | 689-692, 694-696 | `rob_winged_priest_claude/` | rob_winged_priest, rob_winged_priest_bc, rob_winged_priest_bc_crescent, rob_winged_priest_crescents | worlds/mm6/models/mm6_cle.glb |
| Magog King (A, B, C) (`magog`) | T | 673-675, 681 | `rob_magog_claude/` | rob_magog | engine/models/rob_devil.glb |
| Archpriest of Baa (A, B, C) (`archpriest`) | N | 657, 661-663 | `rob_archpriest_claude/` | rob_archpriest | new model on the MM9 EBORA skeleton and clips |
| Smoldering, Flame and Energy Elemental (`fire_elemental`) | N (new body in the base's flame cage) | 808-810 | `rob_fire_elemental_claude/` | rob_fire_elemental | worlds/mm6/models/mm6_fie1.glb |
| Crusader of Baa (`crusader`) | R | 722 | `rob_crusader_claude/` | rob_crusader | worlds/mm6/models/mm6_kni.glb |
| Swordsman and Templar of Baa (`swordsman`) | R | 720-721 | `rob_swordsman_claude/` | rob_swordsman | worlds/mm7/models/mm7_m406.glb |
| Veteran, Zealot and Executioner of Baa (`plate_woman_n`) | N | 718-719, 723 | `rob_plate_woman_n_claude/` | rob_plate_woman, rob_plate_woman_b, rob_plate_woman_b_sword, rob_plate_woman_c, rob_plate_woman_c_sword, rob_plate_woman_sword | new model on the MM9 EBORA skeleton and clips |
| Dwarf Brute, Raider and Warleader of Baa (`dwarf`) | R | 715-717 | `rob_dwarf_claude/` | rob_dwarf, rob_dwarf_hammer, rob_dwarf_mace | worlds/mm7/models/mm7_m190.glb |
| Corrupted, Blighted and Fallen Druid (`druid`) | R | 712-714 | `rob_druid_claude/` | rob_druid | worlds/mm7/models/mm7_m218.glb |
| Brute and Raider Goblin of Baa (`brute_goblin`) | R | 796-797 | `rob_brute_goblin_claude/` | rob_brute_goblin, rob_brute_goblin_flail | worlds/mm7/models/mm7_m246.glb |
| Brute, Berserker and Bonebreaker Troll (`troll`) | R | 742-744 | `rob_troll_claude/` | rob_troll | worlds/mm7/models/mm7_m461.glb |
| Plague Wight, Fester Wraith and Tormented Wraith (`wraith`) | R | 769-771 | `rob_wraith_claude/` | rob_wraith | worlds/mm7/models/mm7_m430.glb |
| Crimson Lord (`crimson_lord`) | R | 740 | `rob_crimson_lord_claude/` | rob_crimson_lord | worlds/mm7/models/mm7_m422.glb |
| Blight Gorgon, Gorgon Huntress and Gorgon of Baa (`gorgon`) | R | 805-807 | `rob_gorgon_claude/` | rob_gorgon | worlds/mm7/models/mm7_m282.glb |
| Fallen Angel (`fallen_angel`) | V | 656 | `rob_fallen_angel_claude/` | rob_fallen_angel | worlds/mm7/models/mm7_m150.glb |
| Ancient Vampire (`ancient_vampire`) | R | 741 | `rob_ancient_vampire_claude/` | rob_ancient_vampire | worlds/mm9/models/mm9_nosferatu.glb |
| Blooddrinker (`blooddrinker`) | V | 739 | `rob_blooddrinker_claude/` | rob_blooddrinker | worlds/mm8/models/mm8_m468.glb |
| Eye of Baa (`eye`) | V | 763-765 | `rob_eye_claude/` | rob_eye, rob_eye_a | worlds/mm9/models/mm9_eye.glb |
| Spiders: Wolf Spider, Dread Spider, Black Widow (`spider`) | N | 733-735 | `rob_spider_claude/n/` | rob_spider, rob_spider_widow | new model |
| Outlaw, Cutthroat and Master Assassin (`outlaw`) | R | 736-738 | `rob_outlaw_claude/` | rob_outlaw, rob_outlaw_dagger, rob_outlaw_dagger_left | worlds/mm6/models/mm6_thf.glb |
| Manticore (`manticore`) | V | 802-804 | `rob_manticore_claude/` | rob_manticore | worlds/mm7/models/mm7_m278.glb |
| Coven Witch, Witch of Baa (Baa witch A, B) (`witch`) | N | 775-776 | `rob_witch_claude/` | rob_witch, rob_witch_wand | new model on the MM9 EBORA skeleton and clips |
| Succubus (Baa witch C) (`succubus`) | V | 777 | `rob_succubus_claude/` | rob_succubus, rob_succubus_staff | the Witch |
| Water spirit (`water_spirit`) | V | 811-813 | `rob_water_spirit_claude/` | rob_water_spirit_a, rob_water_spirit_b, rob_water_spirit_c | worlds/mm7/models/mm7_m282.glb |
| Servant of Baa (`servant`) | R | 685 | `rob_servant_claude/` | rob_servant | worlds/mm7/models/mm7_m274.glb |
| Recruit, Footman and Militia of Baa (`recruit`) | R | 700-702 | `rob_recruit_claude/` | rob_recruit | worlds/mm7/models/mm7_m226.glb |
| Devotee and Worshipper of Baa (`devotee`) | R | 686-688 | `rob_devotee_claude/` | rob_devotee | worlds/mm6/models/mm6_sor1.glb |
| Troglodyte of Baa, Infernal Troglodyte and Plague Troglodyte (`troglodyte`) | R | 730-732 | `rob_troglodyte_claude/` | rob_troglodyte, rob_troglodyte_spear | worlds/mm9/models/mm9_troglodyte.glb |
| Prophet of Baa (`prophet`) | R | 693, 697-699 | `rob_prophet_claude/` | rob_prophet, rob_prophet_halo | worlds/mm7/models/mm7_m174.glb |
| Corrupted Elf, Corrupted Elf Marksman and Sharpshooter Elf (`corrupted_elf`) | R | 709-711 | `rob_corrupted_elf_claude/` | rob_corrupted_elf | worlds/mm7/models/mm7_m154.glb |
| Crossbowman, Veteran Crossbowman and Marksman of Baa (`crossbowman`) | R | 706-708 | `rob_crossbowman_claude/` | rob_crossbowman, rob_crossbowman_crossbow, rob_crossbowman_helm_a, rob_crossbowman_helm_b, rob_crossbowman_helm_c, rob_crossbowman_pltop_l_c, rob_crossbowman_pltop_r_c, rob_crossbowman_shield_b | worlds/mm7/models/mm7_m154.glb |
| Brown Bear (Summoner pet) (`bear`) | N | 949 | `rob_bear_claude/` | rob_bear | none |
| Wolf Raider (`wolf_raider`) | N | 798 | `rob_wolf_raider_claude/` | rob_wolf_raider, rob_wolf_raider_scimitar | new model: Meshy mount and goblin rider on the MM9 WOLF skeleton with the MM9 wolf's clips; the rider on a humanoid chain under the saddle with clips solved per frame; the scimitar a separate prop on joint Sword |

Lanes and where their build scripts live, when a family's README points at shared scripts:
- **L2** (devil, archdevil, executioner, magog), **L3** (imp, horned demon, spider, wolf raider), **L4** (archpriest,
  witch, succubus), **L5** (winged priests, fire elemental, fallen angel, blooddrinker, eye, manticore, water spirit),
  **L10** (plate woman) and **L11** (bear): everything is in the family's own `scripts/`. Its README gives the rerun
  order (`build_runtime_*.sh`, `export_*.py`, `install*.sh`).
- **L6** (cerberus, soldier, servant, recruit, devotee, prophet, crossbowman): the family's `scripts/` plus the shared
  `rise_of_baa/scripts/l6_*.{sh,py}`. `l6_install.sh <family> <lease token> [props…]` is the install. For the
  crossbowman, run `xb_binding.py` after `l6_bindings.py`, since the latter rebuilds the block with the base's bow.
- **L7** (crusader, swordsman, dwarf, druid, brute goblin, corrupted elf): the family's `scripts/`
  (`build_candidate.sh`, `finalize_maps.py`, `final_gates.sh`).
- **B1, B2, B3** replaced L8's original colour variants with repaints. Start with the family's README and
  the [repaint plan](lanes/T2R_PLAN_20261212.md). L8's `build.sh`, `round.sh` and `install_t_batch.sh`
  describe the earlier build. Running that install would overwrite a repaint.
  The soldier's emblem and the spider's polish came from the polish lane: `polish_soldier/` here and
  `rob_spider_claude/n/polish/`.
- **L9** (troll, wraith, crimson lord, gorgon, ancient vampire, outlaw, troglodyte): the family's `scripts/` plus
  `rise_of_baa/scripts/l9_*.sh` (`l9_install.sh <family> [<tier>=<prop glb> …]`).

## 4. Changing a family

### 4.1 Steps

1. **Find the owner.** List the leases with `ls output/creature_3d_locks/*.json` (the `.lock` files are only
   markers). Then claim the family: `python3 tools/creature_workspace.py claim --project <absolute project path>
   --identity engine:rob_<family> --owner <your name>`. The printed token goes to every Meshy call and the release.
2. **Read the README's installed section.** Start from the file it names as the last good source (a `.blend` in
   `work/` or the export). Check that the export's sha256 matches `assets_source/engine/models/rob_<family>.glb`
   before building on it.
3. **Change, then export** to `export/rob_<family>.glb` (and the props), with the family's own scripts. Run Blender,
   MeshLab and game runs through `rise_of_baa/scripts/heavyslot.sh <GB> <cmd…>` (at most three at once) or
   `tools/heavy.sh`.
4. **Gates** (the README lists the family's set; these are the usual ones):
   - `level_generation/decorations/mm8_3d/animated/scripts/check_winding.py`: 0 inverted;
   - `claude_shared/texture_quality.py`;
   - `claude_shared/reduction_uv_audit.py`: 0 faces off the charts on LOD0, and on the far LODs after the repair
     ladder. Some R families keep the LOD1 count their base had; their README records it.
   - `claude_shared/gates/run_gates.sh` with the project's `gates.json`;
   - floor, gait and motion audits for the clips;
   - for every held prop: `scripts/grip_audit_gate.py` and the 16-panel grip sheet, **read by eye**;
   - `vs_maestro_<tier>.png` beside Maestro's frames, and the head at full size;
   - viewer shots of every tier and clip, then `node claude_shared/check_viewer.mjs <url>` exit 0.
5. **Install:** `python3 tools/install_model.py export/rob_<family>.glb --engine` (or the family's install script,
   which wraps it). If `rob_<family>.cook.yml` is beside the source it is kept and the cook uses it. A model that
   gains normal maps needs a new sidecar: copy the keys of any `rob_*.cook.yml`, because
   `scripts/rob_normal_sidecars.py` stops at the hand-merged `rob_ancient_vampire` one. Install again after placing
   the sidecar.
6. **Validate:** `bash rise_of_baa/scripts/validate_after_build.sh <log>` waits for any build of `build/` to finish,
   then runs `--headless-validate-actor-models --all-worlds`. It must report 0 refused (last: 1382 descriptors on 420
   models). If the game data fails to load because of another session's file, report it and don't fix their file.
7. **Records:**
   - the binding block (sha in the header, `impact` and strides if clips changed);
   - the composite row (§5);
   - the project README's installed section;
   - a `LEDGER.md` line;
   - a `REDUCTION_LEDGER.md` row if triangles changed;
   - if the LOD0 texture changed, rerun the far-LOD repair (`level_generation/creatures/lod_repair_claude/`, ladder
     r25_12 by default).
8. **Release the lease:** `python3 tools/creature_workspace.py release --project <path> --token <token>`.

### 4.2 Rules for any fix

- **Spending:** Meshy only through `tools/run_creature_meshy.sh` with the lease token. The job's cap was 5,000 and
  1,365 is spent; a fix that needs credits names the amount up front. ElevenLabs only through
  `tools/run_elevenlabs.sh`.
- **Masters:** Codex HD masters for any new Meshy job (CLAUDE.md step 0). Never send Meshy Maestro's frames or
  enlargements of them. Before the first Meshy job, three independent reviewers judge each new master set
  (`lanes/REVIEWER.md`).
  - A set passes with at least two passes and no hard fault, in at most two rounds.
  - After a failed second round, make a targeted fix that the orchestrator checks alone.
  - Paint-only masters over our own renders need only the orchestrator's check.
- **Files you must not touch:** never edit `assets_dev`, an installed base of another world, or a generated file.
  Every Rise of Baa file is a `rob_*` model.
- **Git:** no git commands. The user commits.
- **Shell:** absolute paths, scripts in files (no heredocs into interpreters), and kill only PIDs you started and have
  just checked.
- **Shared tree:** other sessions share this checkout; make targeted edits only.

### 4.3 Shared scripts here

| Script | Use |
|---|---|
| `heavyslot.sh <GB> <cmd…>` | three heavy-job slots over `tools/heavy.sh` |
| `validate_after_build.sh <log>` | all-worlds actor-model validation after any running build |
| `rob_review_viewer.py <id>…` | rebuild a family's review viewer (`<project>/review/viewer/`) from its row: the engine copy once installed, the export before |
| `publish_row.py <id>…` | copy `rob_<id>_claude/work/row.json` into `viewer/families.json` |
| `check_composite.mjs <url> [wait s] [shot dir]` | open every shown family in the composite and report errors |
| `grip_audit_gate.py`, `grip_audit_shots.py`, `grip_audit_viewer.py` | held-prop gate and its close-up sheets (`grip_audit/`) |
| `rob_normal_sidecars.py`, `rob_normal_sidecars_install.sh`, `rob_normal_cook_check.py` | normal-map cook sidecars |
| `detail_ratio.py` | measure fine and form detail against the raw Meshy paint (keep Meshy's detail) |
| `tiers_vs_maestro.py`, `silhouette_sheet.py`, `shots_sheet.py`, `front_coverage.py` | comparison sheets |
| `extract_native.py [--set xm…]` | rebuild `native/` from the mod install |
| `tri_counts.py` | triangle counts |

## 5. The composite viewer

- **Open it:** serve the repo, then open the viewer:
  - `python3 level_generation/creatures/claude_shared/serve_review.py 8912` (from the repo root, in the background;
    a plain static server with no caching);
  - `http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/`.

  It is local only; nothing is published.
- **What it shows:** one row per family, from `viewer/families.json`:
  - name, kind, lane and state;
  - triangle and texture numbers, and a summary;
  - the accepted departures from Maestro ("look");
  - one entry per tier, with its skin, label, Maestro set and colours, and Maestro's standing frames beside it;
  - the review sheets ("pics").

  Each row embeds the family's own three.js viewer (`<project>/review/viewer/index.html`), which plays every clip of
  every tier with its props.

  Today there are 59 shown rows: 57 families, the reused dire wolf and the bear. The superseded R plate woman is
  hidden unless "Show superseded" is ticked.
- **Row fields:**
  - `id`, `dir` (the project folder) and `stem`;
  - `installed` (true: the viewer loads `assets_source/engine/models/<stem>.glb`; false: the project export);
  - `status`: candidate, approved, installed, blocked, superseded or reuse;
  - `default_clip`, `numbers`, `summary`, `look` and `pics`;
  - `tiers`: `skin`, `label`, `maestro` and `colours`, plus `prop` [glb, socket] where the tier holds one;
  - optionally `viewer_source` and `viewer_models` for a reused model.
- **The user's answers:** verdicts ("Approve" / "Needs work"), notes and answers to the `decisions` list are stored
  in the user's browser (localStorage). The "Your answers" page has "Copy to clipboard"; ask the user to paste that
  text. Each family viewer's "Frame feedback" writes `<project>/review/viewer/feedback/user_feedback.json`.
- **After changing a family:**
  1. Run `scripts/rob_review_viewer.py <id>` to rebuild its viewer. Some families have their own viewer script, which
     their README names; the crossbowman's is `xb_viewer_extra.py installed`, which puts on every attachment.
  2. Update the row: edit the family's `work/row.json` and run `publish_row.py <id>`, or edit `families.json`
     directly with a small script. It is indent 1, UTF-8 and ends in a newline; write it atomically.
  3. Run `node scripts/check_composite.mjs http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/ 40`.
     It must exit 0 with no console errors.
  4. Viewer rebuilds are atomic (a temp folder renamed into place); a half-written GLB hangs the iframe.
- **A model outside the Rise of Baa list** can have a row too. The bear's is under "Extra · N", added by hand.

## 6. Coupling with other work

- **The Summoner layer binds four of these models live** (`assets_dev/engine/layers/summoner/actors.yml`, monster
  ids in `monster_data.append.txt`):

  | Model | Summoner row |
  |---|---|
  | `rob_imp` | 952 "Summoner Imp" |
  | `rob_devil` | 955 "Summoner Pit Fiend" |
  | `rob_archdevil` | 957 "Summoner Archdevil" (also the Grandmaster Fiend and the champion) |
  | `rob_bear` | 949 "Summoner Bear" (Beast Expert, Spd 315) |

  Their bindings were copied from our drafts and add `animation.cast: AttackRanged`.
  - A fix that changes these models' clips, clip names, sockets, scale or height can break the Summoner. Tell that
    session, or the user, and rerun the validation, which does check these four.
  - The bear's draft block carries `monster_ids: [949]` for the record; the live binding is the Summoner's.
- **The Rise of Baa layer (H3, `devdocs/hotn/`)** has not been built. It will turn `bindings_draft.yml` into its own
  `actors.yml`, add the monster rows (656-913) and the sound table. Notes for it:
  - **Spell-casting rows:** a row with a spell (Spl column) needs `animation.cast`, or the validator refuses it.
  - **Taken ids and names:** don't reuse the Summoner's ids or descriptor names. Engine rows 901-906 (custom crusaders
    and mages) sit inside the planned range.
  - **Heights to settle against MonList:** the Archdevil's binding height is 234 against 136, the Executioner's 269
    against 200.
  - **Sounds:** the staged sounds are unheard. The devil's death distorts and the Horned Demon's attack is thin.
  - **First in-game tour:** look at the Ancient Vampire (normal ×3.0) and the Troglodyte's jaw launch point
    (XhalfJaw).
- **Engine colour overlay** (`ORCHESTRATOR.md` §4.5): the infected peasants and the zombie tint wait for it. That is
  not model work.

## 7. Known faults at the original handoff

These are historical observations from before the audit. For current exceptions see the project READMEs
and [individual review decisions](audit_20261212/TRIAGE.md).

- **Wolf Raider:**
  - AttackMelee: the upper arm rolls 98°, the arm turns 35° per frame, the blade peaks 0.13 s early and the hilt goes
    8.7 mm into the right thigh at 0.73 s.
  - The left forearm sits 4-18 mm in the body in the gaits. Moving it out twisted the upper arm 115-138°, since the
    rig has no twist bones.
- **Bear:** a dark stretch under the right armpit at the attack wind-up, from the front only (the leg lift was cut
  from 68° to 46°); LOD3 at 0.125 of LOD0.
- **Crossbowman:**
  - No bolt case: it hits an arm or the thigh at every right-hip spot (`xb_boltcase.py` builds and gates it).
  - C's far plate tip shows behind the neck in the ready stance.
  - B's shield griffin is stand-in paint.
- **Corrupted Elf:** on A, a thin line under the eyes (the base's lid crease) and a wedge in the braid; body atlas
  62.2 %.
- **Soldier:** a sash corner and a pinkish patch on A; the Attack2 thumb (one frame, 1.1-1.3 cm).
- **Plate woman:** A's skirt touches the leg by 2.9 cm in Walking.
- **Archpriest:** the 14,407-triangle Smart Topology body was never decimated, only its wings. It is the heaviest
  body (14,879), and a visual-pick reduction could save 20-30 % at 0 credits. Hydra, manticore and succubus are next
  (13-14k).
- **Others** are in each family's "look" list in the composite viewer, in `FINAL_REPORT.md` and in the READMEs:
  - Water Spirit fluke density;
  - the Witch/Succubus thumb web;
  - the Prophet's stare;
  - the Servant's staff through the robe flap;
  - the Brute Goblin's Hit-L rows;
  - atlases around 56 % left unpacked.

## 8. Decisions on record (do not reopen without the user)

- **Masters:**
  - Maestro's frames are the baseline, and Codex makes the five masters.
  - Three reviewers judge each set (pass with at least two passes and no hard fault; at most two rounds, then a
    targeted fix and the orchestrator's check).
  - Codex moderation refuses crossbow masters as violence (3 of 3), so the crossbow was built in Blender.
- **Kinds the user chose:**
  - New models: Imp, Spider, Fire Elemental, plate woman (rebuilt as a new model), Wolf Raider (Maestro's size, wall
    clipping accepted).
  - Variants: Plague Zombie C (parts and repaint); Blooddrinker (keeps its back wings).
  - Retextures: Cerberus (horns kept); Outlaw (cloak removed on A and B).
  - Tiers: Serpentfly on `mm9_dfly`, Storm Elemental on `mm6_djn`. The Hydra keeps five heads, and the Yearling reuses
    `mm8_wolf`.
  - Corrupted Elf: new heads and a cloak. Crossbowman: helmets and a crossbow.
- **Pilots and approvals:** the T, V and R pilots were approved. Devil and Horned Demon were approved; Imp,
  Archpriest, Fire Elemental and Cerberus were installed on the user's word.
- **Requested by other sessions:** the Brown Bear for the Summoner (the user's decision, relayed by that session).
- **Orchestrator calls:** listed in `LEDGER.md` and in §7.

## 9. Rules learned on this job

- **Grips are judged by eye.** The devil's whip lay on the back of his hand and passed the old intersection check. A
  held prop needs `grip_audit_gate.py` plus a 16-panel textured close-up sheet, re-shot from the final export after
  any rig or finger change. Two-handed props need both hands checked; the crossbow's support hand needed its own
  sheet, cut to a slab around the hand.
- **Keep Meshy's detail.** Compose from the paint's log luminance plus its form band and AO. Keep Meshy's normal at
  full strength and re-centre value on Maestro. Low-passing the paint made the Imp and Spider look plain.
- **Compare with Maestro tier by tier before install.** Use `vs_maestro_<tier>.png` and full-size heads; most late
  fixes came from this read.
- **Normal maps cook through sidecars:** `normal_scale {desktop: 1, android: 0.5}`, `normal_relief {target: 0.25,
  max: 3}`.
- **New-model masters:**
  - Count the legs and claws in every view: one bear set had six claws per paw, another six legs.
  - Check the width in the back view against the side views.
- **LODs:** after a LOD0 texture change, run the far-LOD repair to 0 faces off the charts. A LOD3 ratio a little above
  0.1 is the ladder's accepted floor.
- **Helper processes:** headless Chrome scripts must kill Chrome on every exit path (`check_viewer.mjs` is the
  pattern).
- **Shell rules:** never `pgrep -f` on build text in a wait loop, and kill only your own checked PIDs.

## 10. Historical state before the audit and repaints (2026-12-12)

- No agent, Blender job, game run or Meshy job of this job is running. No `rob_*` lease is held.
- A review server may still run on port 8912 (`serve_review.py`). Check it with `ps` before starting another, and stop
  it only after checking its PID.
- **Meshy:** the primary account has 7,177 credits (the job spent 1,365 of its 5,000) and the backup 100. ElevenLabs
  spent 1,020 of 20,000.
- **Last validation:** 1382 descriptors on 420 models, 0 refused.
- **Uncommitted:** everything, for the user to commit.
  - the sources, sidecars and cooked copies;
  - the projects;
  - `tools/cook_models.py`, `tools/cook/model_textures.yml` and `AGENTS.md` (helper-process rule).
