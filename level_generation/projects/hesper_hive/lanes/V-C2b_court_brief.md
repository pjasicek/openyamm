# V-C2b-court: the winged Noble body's clips, the court weapons, and the six bosses' installs (sub-agent of V-C2b)

You finish the named Noble bosses of Hesper map 2 to the lane's standard. Repository `/home/pjasicek/github/OpenYAMM`.
The lead (V-C2b) keeps `lanes/V-C2.md`; you keep `level_generation/creatures/hh_nobles_claude/README.md` and
`hh_noble_bosses_claude/README.md` current at every step (the resume point if you stop).

## Read first, fully

- `AGENTS.md`, `CLAUDE.md` (creature rules), `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` in full
  (quick start, the **Arm and hand gate**), `level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md`.
- `level_generation/projects/hesper_hive/lanes/V-C2_brief.md`, `K7b_brief.md`, `MAP2_PLAN.md` rules,
  `maps/MAP2_CREATURES.md` "Boss silhouettes", `lanes/V-C2.md` (section V-C2b and its Open questions).
- Both project READMEs above, in full ("Next (resume here)", logs, Checks).
- The demon fix toolkit, which solved the same faults on the MM6 Demon body: `level_generation/creatures/
  hh_lancer_claude/README.md` sections "Gates (V-C2 demonfix2)" and "Gates (V-C2 demonfix)", and
  `hh_lancer_claude/scripts/{motion_fix,fistkit,grip_polish,support_arm,armkin,gatesdf,head_fix}.py` (numpy only),
  plus `level_generation/projects/hesper_hive/lanes/V-C2b_demon_brief.md` and the demon agent's README notes (it
  finished before you start). The noble project's own tools: `hh_nobles_claude/scripts/clip_edit.py`,
  `fault_fix.json`, `fix_hand_weight.py`, `output/hesper_hive/V-C2/noble2/probe.py` (numpy depth probe within 1-4 mm
  of the gate).
- Compact gate summary: `python3 output/hesper_hive/V-C2/b/tools/gsumb.py <gates.json> [clip prefix]` (LOD0 real
  faults per clip, style/library/semantics waived).

## State (lead, 2026-11-26 ~09:00)

- `hh_nobles_claude/export/hh_noble.glb` (00:06): fault_fix + hand weight, not yet kc_apply'd. The installed
  hh_noble.glb (Noble A-C only bound) is the 21:14 export. Gate run on the 00:06 export:
  `output/hesper_hive/V-C2/noble2/gates2/gates.json`: **5/40 clips pass** (Noble_Flight, Ssekh_Dead/Death/Flight/Hit).
  Real faults (gsumb): Noble_AttackMelee elbow plane 28 / forearm roll 103 / upper-arm roll 120; Noble_Cast head into
  shoulders 17.7, Noble_Dead/Death head 15.9/17.3, sidearm into body 5-6 (Death, Hit); Mraal_* arms 7-62 mm into the
  body, cleaver 4-35 mm into the body, feet 2-15 mm under the floor, L wrist/upper-arm rolls 105-164; Xith_* rifle
  23-46 mm into the body, L palm 65-160 deg off the rifle, arms 6-51 mm in; GK_* halberd grip gap 61.7 / pen 16.2
  in every clip (the halberd is held like the Noble blade), arm 13.5, head 10.8-13.2; Ssekh_AttackMelee/Cast/Dive
  elbow/roll and arm 8 mm.
- Bound clips per descriptor (`hh_nobles_claude/source/old_actors.yml`, `scripts/make_binding.py`): Nobles A-C and
  the Conductor and Hierarch use the `Noble_*` set (Flight as standing/walking/fidget, AttackMelee, AttackRanged,
  Hit, Death, Dead, Cast); Ssekh `Ssekh_*`, Mraal `Mraal_*` (Standing, Walking, Running, ...), Xith `Xith_*`, the
  Gatekeeper `GK_*`. Script clips (Mraal_Cleave, Ssekh_Dive, Xith_ChargedShot) also play in fights: gate them too.
- Parts painted and fitted in `hh_nobles_claude/export/`: hh_gk_horns, hh_gk_gorget, hh_gk_halberd,
  hh_mraal_pauldron_l/r, hh_ssekh_tailcloth, hh_xith_crest (check the crest is fitted: `fit_court.json`). None
  installed yet.
- **Court weapons not repainted** (STUB): hh_noble_fang, hh_noble_sidearm, hh_ssekh_fang_l/r, hh_mraal_cleaver,
  hh_xith_rifle are the old maps: atlas 7-27 %, stretch p90 1.8-4.6, fragments up to 9 %. Their earlier layout run
  failed only on the lease token (export `CREATURE_3D_TOKEN=$(cat work/LEASE.txt)` before
  `tools/run_creature_blender.sh`). Guides exist for fang, sidearm, sfang (`references_hd/weapons/<w>/guides`),
  briefs for all five (`scripts/weapon_masters.py`).
- Conductor and Hierarch (lead, `hh_noble_bosses_claude`): shells laid out (fragments 15-18 % accepted outside the
  gate, lane Open question 1), painted (20 credits), composed, applied; glow primitives given planar UVs
  (`scripts/glow_uvs.py`); the Hierarch got the region masks his old export lacked and a separate `hierarch_dark`
  material set (`scripts/hierarch_masks.py`); far LODs by `lod_repair_claude` (Conductor r35_20, Hierarch r30_16);
  **`export/hh_conductor.glb` and `export/hh_hierarch.glb` are final for texture and LODs** (winding 0) and
  kc_apply-built (`output/hesper_hive/KC/install/`, not installed). kc_apply "V-C2b" block keys `conductor`,
  `hierarch`, `hierarch_dark`. Parts fitted and exported (`export/hh_conductor_staff.glb`, `hh_conductor_collar.glb`,
  `hh_hierarch_mantle.glb` with `hierarch`/`hierarch_dark` tint variants; spec `scripts/fit_bosses.json`; winding 0).
  `scripts/make_binding.py` written but NOT run (run it only at install). Previews `review/conductor_tex_v3.png`,
  `review/hierarch_tex_*.png`. No gates.json for either yet; the staff replaced the old baton in Weapon_R (the hand
  was posed for the baton). Clip fixes go on top of these exports (clips only; do not re-run the texture chain).
- Mraal's pauldrons were enlarged by the lead for H-73 (`fit_court.json`: size 0.46, centre [0.26, 1.19, 0.02]);
  re-check their clearance in your gates.

## Your job, in order

1. **Clips of the winged body, until every bound and script clip of every descriptor passes the gate on LOD0 or
   fails only on a listed, justified exception of an allowed kind** (stance, gait style, the sharp library attack
   motion, deliberately sunk mounts). Grips (gap, penetration, palm), arm-into-body, prop-into-body, head-into-
   shoulders, floor and corpse faults are real: fix them. Keep each gesture's intent (smooth corrections: solved on
   keys, low-passed, jitter check against the source clip). The `Noble_*` fixes carry to the Conductor and the
   Hierarch (same rig; copy the fixed channels into their GLBs, keeping the Conductor's folded-wing edit), then fix
   their own grips (the staff, upright in the R hand) and mantle/collar clearances. Gates configs: add
   `hh_noble_bosses_claude/gates_conductor.json`, `gates_hierarch.json` (as `hh_nobles_claude/gates.json`). Keep
   a before/after pass table per descriptor in the READMEs.
2. **Court weapons repaint:** taken over by the lead (combined atlas `texpass_weapons.json`, `work/uv_weapons_c1.npz`,
   masters `references_hd/weapons/combined/`). The lead installs the repainted weapon GLBs; their geometry and nodes do
   not change, so your gates stay valid. Do not touch `texpass_weapons.json` or the weapons' export files.
3. **Install** (only after step 1 passes for that descriptor): `python3 level_generation/projects/hesper_hive/tools/
   kc_apply.py build hh_noble.glb hh_conductor.glb hh_hierarch.glb` then `... install ...`; the parts and weapons with
   `python3 tools/install_model.py <export>.glb --world hesper --root output/hesper_hive/root` (they carry their own
   variants; winding check first: `level_generation/decorations/mm8_3d/animated/scripts/check_winding.py`, 0
   inverted closed parts); `hh_nobles_claude/scripts/make_binding.py`, `hh_noble_bosses_claude/scripts/
   make_binding.py`, `python3 level_generation/creatures/hh_standins_map2/make_binding.py`, `python3
   level_generation/projects/hesper_hive/build.py` (tables and bindings only); read its warnings. Viewer check at 48
   fps of every bound clip with its attachments (hands and weapons traced) before calling a descriptor done; one
   headless isolated game run that spawns the six bosses (rows 10184-10189) on the shared root; LOOK at it.
   Burn-away deaths keep death_rate 1.

## Rules

- **After every install into the root:** a windowed (minimized, `--isolated`) load of a map that uses the model,
  and `grep 'load failed'` in its game.log; headless runs skip model loading (2026-11-26: a material with region
  ramps but no region mask broke every Vharakesh load). Never leave `openyamm_region_ramps` on a material without
  `openyamm_region_mask`.

- Heavy jobs only through `level_generation/projects/hesper_hive/tools/vc2_heavy.sh <cap> ...` (gate runs and Blender
  16, game run 6). At most one heavy job of yours running or queued at a time (the lead holds the other slot).
  Batch small Blender steps into one run.
- Stopping processes: never kill a parent or grandparent PID, never a PID you have not just checked with
  `ps -o pid,ppid,cmd -p <pid>`; kill only your own saved worker PIDs, or use `timeout`.
- Meshy: none (the lead does the weapons paint); anything paid: ask the lead first.
- Never install into `output/hesper_hive/root` data the current `build-hesper/game/openyamm` cannot read; nothing into
  `assets_dev`; no C++ builds (report engine needs); no git add/commit/stash/reset/restore; no Vulkan. Game runs via
  `./tools/run_game.sh --isolated <unique name>` waiting on the exact PID.
- Other sessions edit the same checkout: targeted edits only; `tools/kc_apply.py` only in the noble/boss lines. Do not
  edit `lanes/V-C2.md` (the lead does). Silhouette choices (scale, wing pose, posture) belong to the lead's H-73
  sheet: do not change them except to fix a gate fault, and say so.
- Design calls: the option cheapest to undo, listed under "Open questions" in your README and in your report.
- Work until done or about 300k tokens of context; then stop with both READMEs current.

## Final message (under 400 words)

DONE / STATE / per descriptor: pass counts before -> after (LOD0, exceptions named) / weapons texture numbers /
INSTALLED (paths, times) / CREDITS / viewer sheets (paths) / OPEN QUESTIONS (options taken) / NEXT.
