# A2 pilot, MM7 Dwarf Peasant Male on MM9 PEASANTMALEDWARF

Build the candidate through gates and review. Work only on mm7_m302; this is the single
production worker. Read AGENTS.md, devdocs/agents/ASSET_GENERATION.md, rework_20261202/ORCHESTRATOR.md,
and applicable §2 guides including the humanoid, MM9, retopology and textures playbooks. No git.
Work in level_generation/creatures/mm7_m302_rework_codex. Only write in this project. The coordinator
already holds mm7:m302 and supplied CREATURE_3D_TOKEN. Leave lease and shared ledgers to coordinator.
Source and cooked runtime backups, hashes and nine actor entries are in work/before_rework.
Use the source mm7_m302.glb as starting point. The cooked runtime backup is inspection-only.

The native identity is a dwarf civilian with hanging stocking cap, fleece-trimmed vest and boots, long
beard and a wooden club hanging diagonally from the right fist. Keep the nine cloth/hair palettes
m302_a1 through m302_c3, ids 322–330. Native attack/shoot alias walk (peasants flee), installed attack
and cast bind Standing. The audit's 0.01 attack ratio measures this alias. Keep the civilian behavior and
report combat energy as inapplicable if the alias is preserved. Show the bound attack in the comparisons.
The current binding has a Jog, walking and running strides, B_Spine, B_Neck, B_Head and the Sword
socket for mm7_m302_club.glb. MM7 alone directly binds this file; Xeen's stock street villagers also
use it. Preserve all behavior of the variants, stage any needed binding edits in a fragment for all
nine descriptors. Do not edit installed files or other project scripts and do not install or roll out.

Native project mm7_m302; mm7_m302_claude has the five HD masters, separate head refs, approved face and
Smart Topology. Inspect historical mm7_m302_reduce_claude, gait_h13, animfix, texpass and lodrepair.
Reuse the qualified 4K paint, intact native features, good mesh and head. The older paid layout is
work/uv_v1.npz in mm7_m302_texpass_claude; never rerun it in place. Atlas needs to improve 53% to
>=55% without painting away the reviewed eyes or adding a brown moustache to every variant.
Reuse/repack the existing texture locally when appropriate. Keep fragments below 5%.
Donor mm9/extracted/MODELS/MODELS/PEASANTMALEDWARF.abc. Start from the scripts in
mm9_peasantdm1_claude (dwarf_roles.py, fit_rig.py, graft_hands.py, clips_mm9.py, build_runtime_pdm1.sh)
and the analogous MM6 donor transfer in mm6_pfem_rebuild_claude and mm6_gua_rebuild_claude. Match
donor joint proportions to the dwarf, maintain posed five-finger hands, the native long beard and
solid club grip; retime mapped donor clips to native timing, extract contacts, audit floor and stride.

Baseline LOD0/1/2/3 are 8755/4376/2188/1092 (shadow chain matches), Jog spine excess 13.7%, no measured
hand intrusion, atlas 53%, fragments 0%. Compare after metrics, motion_audit, gait/floor, winding, G1–7 and
arm/hand every clip; region excess <=12%. Document any unmet gate. Compare all nine looks in identical
cameras showing Standing, Walking, bound attack and Hit with the club. Read captures. Project-local compare
viewer and screenshots, binding regression with an isolated asset root when feasible. Central compare
viewer/in-game review and installation belong to the orchestrator. Read compare_viewer README.
Heavy jobs exclusively through output/xeen_model_remake/heavyslot.sh which calls tools/heavy.sh, caps
16 GB Blender (via tools/run_creature_blender.sh, headless -t 4), game 6 GB. One heavy job per worker.
No live Blender, no nested Codex, no git, no temp files outside project. Work is capped at 45 credits.
First try the zero-credit route. Use only tools/run_creature_meshy.sh if any paid job is justified,
check balance first, respect budget and existing paid jobs. No clip purchases without local library
check. Return actual export, reproducible steps, reviewed sheets/checks, numbers and remaining gates;
keep the project README updated and send the report in <=300 words. Only the orchestrator can install.
