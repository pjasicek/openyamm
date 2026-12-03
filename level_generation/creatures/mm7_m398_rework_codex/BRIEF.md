# A6 pilot, MM7 Skeleton Warrior on MM9 SKELETONWARRIOR

Build the candidate now through the normal creature production entry points. This is the single
worker for this model, and the orchestrator holds its lease. Do not delegate or start a second worker.
Read AGENTS.md, devdocs/agents/ASSET_GENERATION.md and the 2026-12-02 ORCHESTRATOR.md §2 documents for
a humanoid rebuild, particularly COMMON, REBUILD, LEDGER_rebuild, ANIM, modelling, LOD, texture,
creature-to-3d and the MM9 humanoid brief and shared gate runner. Never run git commands.

Project level_generation/creatures/mm7_m398_rework_codex/. Remain inside it for writes. Lease mm7:m398
is already claimed by rework-a6-skeleton. CREATURE_3D_TOKEN is supplied to the process. Do not claim or
release. Backup is work/before_rework/mm7_m398.glb (current source), actors_entries.yml and hashes.txt.
Original runtime is cooked. Only MM7 binds this file (Skeleton Warrior A/B/C, ids 397–399).
Keep the shapes, open joints, helmeted skull, sword and embedded arrows of the MM7 creature. Use the
existing rigid anatomy, hands and head mesh, approved 4K paint and 58.9% layout where adequate.
Existing files are under mm7_m398_claude, mm7_m398_texpass_claude, mm7_m398_lodrepair_claude and
mm7_m398_gait_h09_claude. The native reference project is mm7_m398. Never rerun the old paid layout.
Donor mm9/extracted/MODELS/MODELS/SKELETONWARRIOR.abc has the sword attack, walk, run, wince and
death for this body. Reference mm9_skeletonwarrior_claude (especially rigid arm/head fitting,
finger chains and plate problems), mm9_skeleton_claude, mm6_gua_rebuild_claude. Copy scripts if needed.
Keep a hand bony and jointed. Stage each binding change as a fragment in this project. Preserve Sword,
Arrows, all skin names and clip roles; account for upper-body and look nodes, native timing, events,
stride and floor. Reuse local materials. Pilot has a ceiling of 45 Meshy credits but local assets should
suffice for zero. If paid work becomes necessary give coordinator the estimated price before spending.
Check local animation library before purchase. No spending without parent lane confirmation.

Follow ORCHESTRATOR §5.A, compare all three tiers at the same camera for Standing, Walking, Attack
and Hit. Project export, clip audit, floor/gait, atlas, LOD0, arm/hand gates on all clips, winding and
staged binding validation where possible. Compare against motion ratio 0.78, spine excess 4.5%,
atlas 58.9%, fragments 3.5%. Goal attack ratio >=0.9 and no region >12% worse than Standing. Capture
candidate material path and review evidence, in a project-local review if it isn't installed; never edit
any installed file. Orchestrator handles official install, shared ledger, global viewer and in-game review.
Do not declare a failing gate a pass. If stuck, keep valid candidate and record exact failing gate.
One heavy job per worker at once; every heavy job goes through output/xeen_model_remake/heavyslot.sh
(which calls tools/heavy.sh), 16 GB for headless Blender through tools/run_creature_blender.sh with -t 4,
6 for game. No live Blender MCP. Use no temporary files outside the project. Kill only a just-checked
PID of a worker you started. Keep recent progress and final metrics in the project README.md. Report
candidate, command to reproduce, viewer sheets, gate outputs and any specific open checks in <=300 words.
