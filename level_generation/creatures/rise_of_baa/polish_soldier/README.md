# Soldier of Baa chest emblem polish (rob_POLISH)

## Handoff 2026-12-11

The coordinator approved round e16, but it is **not installed**: the job moves to a new orchestrator session. One
paint touch comes first.

- Candidate: `rob_soldier_claude/export/rob_soldier_v4.glb` (= `work/e16_final.glb`), sha256
  `66b006cdab91db76a2f5f21fc4eb599adfd6eba3f457c35273c04f4100f9038a`. It is built on the grip lane's installed v3
  (`assets_source/engine/models/rob_soldier.glb` = `rob_soldier_claude/export/rob_soldier.glb` =
  `export/rob_soldier_v3.glb`, sha256 `92987fb2caf0f36cb47f8cb035a40e1530609d6fede7664020f827ef83d54e67`).
  - Every mesh, skin and clip is byte-equal to v3, so the left-hand fix is kept.
  - Only these images changed: Guard_A/B LOD0 (base colour, region mask, normal) and their LOD2/3 maps.
  - Tier C and the heads are untouched.
  - Winding 0, texture_quality atlas 74.4 %, check_viewer ok.
- Sheet: `rob_soldier_claude/review/emblem_before_after.png` (tiers A and B, chest front and three-quarter, v3 against
  e16, Maestro xm1205 / xm1206).
- **The live viewer `rob_soldier_claude/review/viewer/` shows the e16 candidate, not the installed v3**
  (`work/polish/candidate_viewer.sh` rebuilds it). The composite's soldier tile shows the candidate too.
- **Paint touch still to do (coordinator):** a red smear on tier A's white gambeson, just above the sash on the
  figure's left flank. It shows in A chest_q in both v3 and e16, and faintly left of the sash in A chest_f. Clean it
  to gambeson white and keep the quilting.
  - Where: in `gua_basecolor` (and the region mask if the smear is in a red channel), as a step after
    `polish_emblem.py` in `scripts/try_emblem.sh` and before its gutter fill.
  - Locate it on the model with `scripts/white_on_chest.py` (adapt it to red texels: it maps texels to bind-pose
    positions per UV island).
  - Then `bash scripts/full_round.sh e17` (absolute paths). Check `work/shots_e17/a/chest_q.png`, rebuild the
    sheet with `python3 scripts/soldier_sheet.py e17 <out png>`, and set `want=` in
    `rob_soldier_claude/work/polish/install_emblem.sh` to the new v4 sha256.
- **e17 (rob_POLISH2, 2026-12-11): smear cleaned; INSTALLED as v4 on the orchestrator's go** (cooked 44c99abe…,
  validation 0 refused, check_viewer 36/0, row published, check_composite 55/55; lease released; details in
  `rob_soldier_claude/README.md`). The orchestrator accepted the corners and patch below as v3 had them. `scripts/clean_smear.py`
  (called by `try_emblem.sh` after polish_emblem.py, before the gutter fill; located with `red_on_chest.py` and
  `texel_positions.py`): zone 36,962 texels on both flanks above the sash; rendered red over 18 in it 2,892 -> 20,
  p99 red excess 97 -> 8; 1,441 mask texels moved to the gambeson channel, light smear neutralised by its red channel,
  28 dark blobs cloned from clean cloth nearby. Tier B, the normals and everything else byte-equal to e16.
  `export/rob_soldier_v4.glb` = `work/e17_final.glb` sha256
  `cb7016e2fec220548c63ab815065723ebe6fd389274455ac6fcdca4e5371760d`; winding 0, atlas 74.4 %, check_viewer ok.
  Sheet `rob_soldier_claude/review/emblem_before_after_e17.png`. Left alone: the side sash's top corners at +90° and
  -84..-90° (sash region), and the pinkish gambeson patch over the sash end on the right flank.
- Install, in order (absolute paths under `/home/pjasicek/github/OpenYAMM/level_generation/creatures/`):
  1. claim the lease: `python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py claim --project
     /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude --identity engine:rob_soldier
     --owner <you>` (rob_POLISH released it);
  2. `bash rob_soldier_claude/work/polish/install_emblem.sh > rob_soldier_claude/work/polish/install.log 2>&1`.
     The script stops at the first failure. It:
     - checks the v4 sha (`want=`), and that both the installed source and `export/rob_soldier_v3.glb` are v3;
     - copies v4 to `export/rob_soldier.glb`;
     - runs install_model.py --engine (the cook sidecar `rob_soldier.cook.yml` is already beside the source);
     - runs winding on both installed copies;
     - runs the all-worlds actor validation, which must report 0 refused;
     - rebuilds the review viewer from the engine copy with `viewer_rob.py`, then runs check_viewer;
  3. put the new sha into the four places that name v3's `92987fb2…`:
     - `rob_soldier_claude/scripts/write_rows.py`: the soldier row's `'numbers'` text ("v3 (installed 2026-12-11,
       sha256 92987fb2...)"). Add a v4 sentence: tier A's griffin in Maestro's indigo with the quilting through it,
       B's pale lavender in the tunic cloth without the black halo; meshes, clips and hand fix unchanged.
     - `rise_of_baa/bindings_draft.yml` line 8 (`rob_soldier.glb (v3, left hand round the haft, sha256 92987fb2...)`).
     - `rob_soldier_claude/README.md`: the v3 line near the top (line 16, "v3 installed 2026-12-11 by the grip
       lane …"). Add the v4 install after it.
     - `rob_soldier_claude/README.md` under `## Open`: the grip lane's bullet, word for word:
       "- Attack2 0.312 s (v3): for one release frame the left thumb tip sits 1.1-1.3 cm inside the haft. The
       coordinator accepted it as is on 2026-12-11: it doesn't read inside the fast swing; no further solver pass."
  4. `bash rob_soldier_claude/work/polish/publish_emblem.sh`: runs write_rows.py (it also rewrites rob_cerberus's
     row.json, as it always has; only the soldier is published), `publish_row.py soldier`, check_composite (log
     `work/polish/install/check_composite.json`);
  5. release `engine:rob_soldier`.

## Method (scripts/)

- `polish_emblem.py <glb> <out dir> [tiers]`: per tier, on the LOD0 maps. `EMBLEM_DEBUG=1` writes mask sheets and
  baked before/after images.
  - The emblem spans three UV islands: two boxes (`BOXES`) and a small claw-tip island found on the model
    (`SMALL_ISLANDS`, rasterised from the triangles).
  - A: Maestro's indigo (37,28,138), with the paint's broad shading and the cloth relief.
  - B: lavender (152,147,226), with highlights capped at +0.6 stops. Its wide dark halo is rebuilt as cloth: the
    surrounding cloth's colour and level (`nfill`, wider reach for enclosed texels) times the tier's Meshy relief.
  - Both: a soft embroidered edge, and the normal stays Meshy's cloth normal plus a slight raised edge.
- `clean_smear.py <glb> <out dir> [debug dir]`: tier A's red smear above the sash (e17), on polish_emblem.py's output.
- `try_emblem.sh <tag>`: polish_emblem.py, clean_smear.py (tier A), then gutter_fill on the six maps, then UV crop sheets.
- `build_candidate.sh <tag>`: puts the six images into v3, then fix_variant_maps --all --param for the far LODs, then
  a mesh check.
- `keep_head_far_maps.sh <tag>`: restores the head far maps from v3.
- `full_round.sh <tag>`: everything above, then `rob_soldier_claude/work/polish/candidate_viewer.sh` (export v4,
  winding, texture_quality, viewer, check_viewer, shots).
- Tools: `shots.sh`, `soldier_sheet.py`, `shot_crops.py`, `debug_b.sh`, `find_pasted.py`, `mark_white.py`,
  `white_on_chest.py`, `compare_lods.py`, `image_diff.py`, `box_stats.py`.
