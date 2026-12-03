# A3 rollout — MM6 Thug / Ruffian / Brigand, mm6_fgt

Build this single candidate. A3's MM7 Swordsman pilot and its gait correction were approved and installed.
Read AGENTS.md, devdocs/agents/ASSET_GENERATION.md, level_generation/creatures/rework_20261202/ORCHESTRATOR.md,
the production §2 references pertaining to humanoids, MM9 donor rebuilds, gates, LOD, textures, and game runs.
No git, no nested workers, commits or shared file edits. Work only in mm6_fgt_rework_codex. The coordinator
claimed mm6:fgt. CREATURE_3D_TOKEN is supplied. Under work/before_rework are verified backups and hashes of
both current source and cooked body/mace plus the exact three actor rows. Work from source backups.
MM6 alone binds this body and attachment. The coordinator owns final review/install, lease release and ledger.

Native Thug, Ruffian, Brigand are FighterLeath A/B/C (IDs 538/539/540), palettes 733/734/735. Right hand
has a spiked mace low in front; left hand down, left-hip sheathed blade. No shield. Native crossed-hand
backhand and backward fall with independently released/tumbling mace on his right side. Preserve visible
studded leather, copper/steel shoulders (user approved revision 2), gloves, hair, scarf, belt and native tier
contrast from revision 3. Use original HD masters in mm6_fgt_claude/references_hd and references_head,
README, ANIMATION_STUDY.md, current installed post-reduction mm6_fgt_reduce_claude and gait_h01. Reuse art,
geometry, fingers or fitted five-finger hands, face and paints wherever adequate. Preserve approved body
and mace proportions. The all-tier body and mace can be reviewed together with the existing mace GLB unchanged.
Retain the Mace socket and matching per-tier attachment variant; preserve held and released transforms and
confirm separation from ground, weapon, body and gauntlets in attack/fall/corpse. Never give him the
Swordsman's sword/shield or the Highwayman's offhand knife. Broken intersections and detached armour are bugs.

Donor candidate MM9 HIGHWAYMAN.abc + child FIGHTERBASE.abc, original files in mm9/extracted/MODELS/MODELS,
merged true-handed rest+clips in mm9_highwayman_claude/source/true/highwayman1_true.glb. Its human rogue
proportions and free-arm adaptation fit a leather brigand; compare Hattack1/Hattack3 and FIGHTERBASE Hattack
against native backhand and held-mace mass. CLANSOLDIER likewise offers a one-hand cut; LoMM BANDIT/SOLDIER
are permissible if a named donor attack fits better. Use native frame evidence, preview ROM and contact arcs,
choose the best hand/action and record why. Source scripts mm9_highwayman_claude, mm6_thf_rebuild_claude,
mm7_m406_rework_codex as applicable; copy scripts, never edit reference projects. Match body proportions,
native hit/death lengths and donor-resolved melee contact (existing bound 0.853 s). Existing native
attack motion 1.25, so compare new energy in context; target >=0.90. Worst excess Hit arm 12.7%, target
<=12 pp. Atlas 50.4%, fragments 14.5%; target >=55%, <5%. Current body LOD0/1/2/3 are 6871/3435/1717/859,
shadow chain same. Mace is 974/400/132 (LOD0/2/3). Preserve quality and cost at distance, with close-up
skin/paint, shoulders, webbing, right-hand grip and outfit checked for all clips.

Standing user choice from 2026-10-22 specifically for this fighter: Standard chase must use Walking as run,
even when it plays fast. Do not silently restore Running as the binding. Keep native gait role mapping, Sprint
for MAW, and raw Running in the file. Read mm6_fgt_claude/README.md including October 31. Compare the
actual skinned crown, chest, pelvis, head pitch and cycle-aware real-time velocity/acceleration or 1/48 s
steps in **every** gait, both Standard and MAW speeds, with old and true MM9 donor normalized to their own
standing heights. Preserve the smooth restrained chase that the user chose. Reduce excess pelvis motion and
jitter from floor corrections, solve hips and legs on actual skinned boot goals, verify both absolute floor
and planted boot paths (horizontal drift, toe lift, stride) several hundred samples per cycle plus union of
all timestamps, including the loop boundary. The approved Swordsman baseline lives in
mm7_m406_rework_codex/review/head_bob/README.md and scripts/head_bob_{review,fix,check}.py.
Adapt thresholds and anatomy; verify comparisons read the intended source hashes. Include normal-speed
phase-locked before/after side-view walk/run visual evidence for this fighter. Preserve user-selected
impact character, tiers and makeup. A donor’s speed or generated grade cannot overrule the MM6 reference.

Stage private candidate, binding fragment and cooked root; no live installation. Follow shared
motion, arm/hand, weapon, floor/gait/stride, winding, texture quality, LOD and binding checks with correct
clip and mace semantics, plus mm6_mm7_mm8_actor_models_build_every_binding and mm6_thug_actor_model_tiers_and_mace.
Get all 3 tier same-camera before/after shots Standing/Walking/Attack/Hit and the actual staged in-game
indoor/outdoor captures. Inspect them and the torso/neck/face, mace, gauntlets, feet and death, then check
the viewer with check_viewer.mjs. Include exact source/cook hashes, measurements, credits, viewer link
and screenshots, all outstanding issues in README and <=300 word report. Leave coordinator to install
once checks and visuals are independently reviewed.

Every heavy job through output/xeen_model_remake/heavyslot.sh (calls tools/heavy.sh), one heavy job
at a time per worker. Blender headless via tools/run_creature_blender.sh at -t 4 (cap 16 GB); game cap
6 GB. No shared live Blender or scratch outside project. Global process safety rules apply. Total ceiling
35 Meshy credits; prefer zero through local approved assets, use tools/run_creature_meshy.sh balance before
each necessary paid job and keep job-level receipts. Check local animation library before any purchase.
