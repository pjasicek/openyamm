# Lane MR sub-agent brief: reduce one Hesper monster family (2026-11-27)

You are a sub-agent of lane MR (Hesper monster triangle budgets). Lane brief: `lanes/MR_brief.md`; lane record and
the recomputed counts: `lanes/MR.md`. Repo `/home/pjasicek/github/OpenYAMM`. Read `AGENTS.md` first (heavy jobs,
process killing, no git commands at all, models installed only by `tools/install_model.py` from sources).

The user: "One-off monsters (bosses) can have up to 25k tris, otherwise aim for 10-15k for regular mobs. We have a very
good tris reduction pipeline, including good LODs from it, so use that." The count is what the game draws at LOD0:
body plus every attachment of the descriptor.

## Read before starting (follow them; no new route)

- `level_generation/creatures/RETOPOLOGY_PLAYBOOK.md` (default route: texture-aware reduction ladder, keep UVs, fix
  teeth/horns, no retexture when nothing is rebuilt; the held-prop and "no part to rebuild" sections).
- `level_generation/creatures/LOD_PLAYBOOK.md` (LOD ladder, far UVs and textures, shadow LODs, gates, §7 rerun rules,
  §9 traps).
- `level_generation/creatures/REDUCTION_LEDGER.md` (look at a few rows; you write your rows' text into your report,
  the lane lead adds them).
- `level_generation/creatures/claude_shared/reduction_uv_audit.py`, `reduction_uv_closeups.py`: reductions can push
  UVs off the painted charts (12 MM9 installs were rolled back). Run the audit and **read the close-ups yourself**.
- `level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md`, `check_viewer.mjs`.
- `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md` section 8.
- Your family's creature project README and its scripts (listed in your task).

## Rules

- Reduce until visuals or the rig suffer, not further; reach the target given in your task if it looks the same.
- Source = the project's current export that the installed model was built from (compare with
  `assets_source/worlds/hesper/models/<stem>.glb` and `output/hesper_hive/root/worlds/hesper/models/<stem>.glb`
  before you start; memory: a runtime can be newer than a stale source). Copy every input to
  `<your project>/work/before/` first (rollback sources).
- Work in a new project folder `level_generation/creatures/<name>_reduce_mr/` (scripts, work, export, review).
  Copy scripts from the reference reduction projects the playbooks name; never edit another project's files, the
  creature project's `export/`, `assets_source`, `assets_dev` or `output/hesper_hive/root`.
- **Do not install.** The lane lead installs one family at a time under `world_install.lock`. You deliver finished
  export GLBs that are drop-in replacements for the creature project's `export/<file>.glb` (same file names, same
  nodes, skins, clips, materials, variants and sockets; only meshes/LODs/far maps differ), plus the exact install
  steps (which `kc_apply.py build/install` names, which `install_model.py` calls).
- Heavy jobs: every Blender run, bake or MeshLab ladder through `tools/heavy.sh 16 <cmd>`; at most two heavy jobs of
  yours at once (three agents run beside you plus lanes HR and RT). Check `uptime`; if the load average is above
  about 28, wait before starting the next one.
- Processes: kill only PIDs you started and just checked with `ps -o pid,ppid,cmd -p <pid>`; prefer `timeout`.
- No paid Meshy jobs. If a part really needs a retexture, stop and say so in your report instead.
- Files in `/tmp` and the scratchpad do not survive a reboot: keep everything in your project folder.

## Gates (all must pass before you report a candidate ready)

1. LOD0 triangle target met (count every primitive of the colour LOD0 mesh; attachments separately).
2. LOD ladder: strictly decreasing, LOD1 about 50 %, LOD2/LOD3 from the LOD playbook ladder (skinned bodies:
   `lod_repair_claude/scripts/repair.py` gates and `verify_far_only.py` where it applies; rigid attachments: the
   creature project's own static LOD route or `build_lods.py` if it accepts static meshes, LOD3 >= 12 % unless simple).
   Shadow LODs where the source had them. Every LOD's height against LOD0 (thin top features).
3. UV audit: `reduction_uv_audit.py` on every reduced mesh, and the close-ups read by you (seams, junctions, trims,
   spikes, every tier).
4. `texture_quality.py` no worse than the source; `check_winding.py` 0 inverted closed parts on every export.
5. Skinned bodies: deformation error over every clip (the ladder's), the project's own gates re-run on every clip
   (for the hound: `scripts/clip_gates.py`, floor/contact checks; whatever the README lists), no face stretching in
   any clip at any LOD.
6. Rigid add-ons: the fit and grip are unchanged (handle/grip band faces kept exactly), lowest point per clip unchanged
   (the project's `prop_floor.py` or equivalent), no new clipping into the body in the project's preview poses.
7. A viewer or Blender/GLB render you checked yourself: before/after side by side, same view, textured, every tier,
   plus close-ups of the spots the playbook lists (spikes, horns, seams, trims, grips). Write them as PNG/JPG into
   `output/hesper_hive/MR/review/<family>/` with a small `notes.json`: {model: {before: [l0,l1,l2,l3],
   after: [l0,l1,l2,l3]}, images: [{file, caption}]}. The lane lead builds the page from them.

## Report (under 300 words)

Per model: before/after LOD0-3 counts, the ratios or groups used, what you kept exactly and why, gate results, the
paths of the finished exports and of the rollback copies, the install steps, the ledger row text, anything skipped
or left for the user.
