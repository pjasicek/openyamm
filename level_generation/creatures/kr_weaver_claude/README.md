# kr_weaver_claude: the Frost Weaver (Kore lane C, line C-04)

A copy of MM7's spider (`mm7_m402.glb`, "Spider A") with Kore's frost skins. Rows 12340 to 12342 (Frost
Weaver, Rime Weaver, Glass Widow; 70 x 110; C x 1.15). No credits: palette ramps on the source's own mask.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm7/models/mm7_m402.glb`, sha256 `56b2edcf82cfce4f`, 7,868,432 bytes, modified 2026-10-31T16:51:40, copied 2026-12-05T13:50:11. Rework ledger: not on the list.

Clips: Attack 1 s, Dead 1 s, Death 1.2 s, Fidget 1 s, Hit 0.7333 s, Running 0.6 s, Standing 2 s, Walking 1 s, Walk2 0.4167 s, Run2 0.3 s, Sprint 0.2667 s.
Skins: m402_a, m402_b, m402_c. Nodes: 30 (`source/source_version.json`).
<!-- source:end -->

## Build and checks (2026-12-05)

`scripts/build.sh` (re-runnable, no credits): copy, `add_region.py` channel 1 = the red leg fur
(`scripts/legs_region.json`; the source mask covered only the abdomen), `kr_shared/reskin.py` frost skins
`kr_weaver_a/_b/_c` (palette `weavers`: lavender over lavender fur, lavender over slate, bright ice over black),
`floor_fix.py --ground-loop Standing` (at 1.5x the source idle dipped a leg 3.2 units under the floor), winding 0,
binding from MM7 "Spider A" x 1.5. Installed; validation 0 refused; floor audit ok after the fix. Viewer: 3 skins,
11 clips, no console error; shots read.

**Detached parts fixed** (`scripts/fix_parts.py`, run by `build.sh` after the floor fix; audit before
`output/kore/C/weaver_fix/before.json`, after `output/kore/C/audits/kr_weaver_detached.md`: **0 detached in every
clip**). MM7's spider had four faults: (1) the `Fang_L`/`Fang_R` joints sat 49 and 51 cm beside their fangs, so every
clip that turns them (Death 24 degrees, Attack, Hit, Fidget, the runs) swung the fangs off the head by up to 13 cm:
both joints moved to their fang's root (rest translation, inverse bind matrix, the clips' constant translation keys;
the rotation keys kept, so the fangs now flex about their roots); (2) the two palps beside the fangs (parts 12, 23)
sat on the fang joints but rest on the front femurs, 7 cm from the head: now weighted wholly to `Femur_R1`/`Femur_L1`;
(3) the claw piece on `Femur_L1` (part 24, 16 mm off its leg at bind) moved 26 mm onto the leg (LOD0); (4) two small
carapace plates weighted to `Femur_L3` (parts 18, 20) now ride `Thorax`. Floor audit ok, winding 0, reinstalled
2026-12-05 13:5x; actor validation 174 descriptors on 31 models, 0 refused (`output/kore/C/validate_actors_5.log`).
Viewer shots `review/shots/fang_bind.png`, `fang_death.png`, `fang_attack.png`, `death_end.png` read: the fangs stay
on the head through Death.
