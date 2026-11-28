# hh_nobles_claude: Kreegan Nobles A-C, Lady Ssekh, Lord Mraal, Lord Xith, the Gatekeeper (lane V-C2)

Hesper map 2 (`level_generation/projects/hesper_hive/MAP2_PLAN.md`, lane `lanes/V-C2.md`, brief `lanes/V-C2_brief.md`
on `lanes/K7b_brief.md`). H-4 rework of `hes_nobles_claude` (untouched; its `hes_noble.glb` and weapons copied to
`work/before_texpass/`). Owner V-C2-noble. Meshy lease `hesper:hh_nobles` (budget 220, token in `work/LEASE.txt`).
Sister: `../hh_noble_bosses_claude/` (Conductor, Hierarch). Scratch: `output/hesper_hive/V-C2/noble/`.

Rows (V-W, `world/source/monsters.yml`): 10180-10182 `HH Noble A/B/C`, 10186-10188 `HH Lady Ssekh`, `HH Lord Mraal`,
`HH Lord Xith`, 10189 `HH Gatekeeper`. Colours (H-77, lead rulings H-81/H-82): Nobles pearl-ash and old gold (A ash
skin + antique gold, B black + dark bronze, C pearl + white-gold); Ssekh rose-carmine, Mraal obsidian iron, Xith
gunmetal-black with white-gold glow, Gatekeeper horn-bone and black (violet glow for the uniques except Xith).

## Route

| Set | How | State |
| --- | --- | --- |
| Body (prim 0) | carried from `hh_overseer_claude` (same winged mesh; 5,250 of its 5,285 triangles, matched by welded corner ids): `work/uv_body_carried.npz` + its composed maps | done: atlas 68.9 %, fragments 0.7 %, stretch p90 1.23, spread 1.28 (sister 69.2 / 0.7 / 1.23 / 1.28) |
| Head (prim 1) | carried likewise, `work/uv_head_carried.npz` | done: 70.4 % / 0.9 % / 1.24 / 1.15 (= sister) |
| Carapace (prim 2) | new layout `work/uv_plate.npz` (`texpass_plate.json`, 2048), Codex masters on rest-pose guides (`references_hd/0[0-4]_*.png`, antique gold), one 4K retexture `hh_nobles_plate_retex_v1` (10), `tp_bake_ao`, `tp_resample`, `compose_new` (classes gold/lacquer/bone/ember; mask R gold, G lacquer), `gutter_fill`, `tier_ramps` (reference ramp), `tp_apply` | done: 80.7 % / 1.1 % / 1.13 / 1.10, no island overlap at 4096 |
| Glow seams (prim 3) | factor-only emissive material, kc_apply's glow colours | kept |
| Weapons (fang, sidearm, Ssekh fang, cleaver, rifle) | V-C2b: one shared atlas (`texpass_weapons.json`, `scripts/merge_set.py` merge/split, `work/uv_weapons_c1.npz` 68.6 % / 3.6 % / 1.22 / 1.17), Codex masters `references_hd/weapons/combined/`, one 4K paint `hh_nobles_weapons_retex_v1` (10), `raster.py`, AO, `compose_new`, gutter fill, `tp_apply` per weapon (`work/uvw_<w>.npz`), `finish_noble NB_Weapon=textures/weapons/ramps.json`; left fang `scripts/mirror_weapon.py` | done, installed 2026-11-26 09:53 (old copies `work/before_weapons_vc2b/`) |
| Silhouette add-ons | K7a kit (`props.json`, `scripts/kit.py`, `st.sh`, `run_prop.sh`, `finish.sh`, `fit_parts.py`): `gk_halberd`, `gk_horns`, `gk_gorget`, `ss_tailcloth`, `mr_pauldron` (mirrored), `xi_crest` | Codex masters running/done |
| Silhouette clip edits | `scripts/clip_edit.py` (wing pose, stumps, crouch per clip prefix) | axes found (below) |

Scripts: tp kit copied from `hh_overseer_claude/scripts` (`tp_*.py`, `compose_new.py`, `render_views.py`, ...);
`scripts/finish_noble.py` (reference ramps from the overseer's `ramps.json` onto every variant/LOD; kc_apply keys the
bound skins); `scripts/silhouette.py` (black-on-white H-73 sheets from any posed GLB + attachments, numpy only).

Chain so far: `tp_dump.py` (3 configs) -> `tp_apply.py before_texpass/hes_noble.glb uv_body_carried.npz
../hh_overseer_claude/textures/body/new work/noble_body.glb` -> same for the head -> `finish_noble.py` ->
`work/noble_bodyhead.glb`.

## Export, colours, install

`work/noble_all.glb` (body/head carried, carapace painted, clip edits, reference ramps) -> far LODs
`lod_repair_claude/scripts/repair.py --world hesper --source work/noble_all.glb hh_noble` (LOD_REPAIR_RUN=vc2_noble,
venv on PATH): step r30_16 accepted (LOD2 outline 5.5 % / colour 15.1, LOD3 7.7 / 11.7) -> `export/hh_noble.glb`
(winding 0 inverted) -> `tools/kc_apply.py build|install hh_noble.glb` (SKINS `NOBLE_SKINS`, keys in kc_apply's
V-C2-noble block) -> root. `scripts/make_binding.py` -> `binding.yml` (rows whose attachments exist; the others keep
the map-2 stand-in), then `hh_standins_map2/make_binding.py` and `projects/hesper_hive/build.py`.

## Silhouettes (H-73)

Before: `review/silhouette_before.png` (Noble A, C, Ssekh, Mraal, Xith, Gatekeeper, Conductor, Hierarch at the old
scales, front/side/three-quarter). Every court noble reads as Noble A with a different weapon; the Gatekeeper holds a
carbine; the Conductor's staff is a short horizontal baton; the Hierarch has no mantle.

Wing/spine axes (clip_edit `rotate`, post-multiplied local axis; the right wing uses [x, -y, -z]):
B_Wing_*_Arm z+ raises, z- lowers to the side, y+ folds back, x+ lifts back/up; B_Spine z+ bends forward.
Picked: Conductor fold (y 80, z -40, damped 1.0), Xith high (z 30, x 20), Ssekh swept (y 50, x 20) + crouch
(B_Spine z 25, B_Spine1 z 15), Mraal stumps (B_Wing_*_Arm scale 0.22), Gatekeeper cloak (z -85, y 15, damped 0.8) on `GK_*` (a copy of the Noble clips: the halberd is held like the blade, palm casts). Old `Gate_*` rifle clips dropped. Applied: `work/noble_clips.glb`; mid sheet `review/silhouette_mid.png`.

Binding scales match the rows' heights (V-W, body 1.8 m): Noble A 128, B 131, C 136; Ssekh 147, Mraal 153, Xith 147,
Gatekeeper 153.

## Checks (Noble body, 2026-11-25)

- Gates (`claude_shared/gates/run_gates.sh export/hh_noble.glb --config gates.json`, report
  `review/gates/gates_noble_body.md`): FAIL. LOD0 (NOBLE/colour0) 547 FAIL rows (the old project left 496; the
  difference is the GK_ copy of the Noble clips). By check: angular acceleration (Mraal_AttackMelee L upper arm
  123,113 deg/s^2, limit 20,000), hand stretch 5.50 (Xith_Cast, <= 4.5), arm in body 54.9 mm (Mraal_Standing L) /
  52.6 mm (Mraal_AttackRanged R), upper-arm roll 178.6 deg (Mraal_AttackMelee), elbow plane 72.6 deg, cleaver in body
  44.2 mm (Mraal_Walking), rifle in body 48.5 mm (Xith_Hit), head penetration 17.7 mm (Noble_Cast), floor 10.9 mm
  (Mraal_AttackRanged). All inherited from the old clips (the edits only touch wings, spine bend and wing scale); not
  yet fixed. Visible at fighting distance and still to fix: Mraal's arms through the carapace while standing, the
  cleaver into the hip while walking, Xith's rifle in the body on hit.
- LOD repair: r30_16 accepted (above). Winding: 0 inverted closed parts.
- In game (Kreegfall's square and D04's Brood Nest, Noble A/B/C left to right):
  `review/ingame/nobles_abc_outside_inside.jpg` (`scripts/capture_nobles.py outside|inside --families nobles`).
  A ash-grey with antique gold, B black with dark bronze, C pearl with white-gold: three value steps read at
  fighting distance. Gains raised twice (A 1.0 -> 3.0 skin, C 1.6 -> 3.4) after the first captures read too dark.

## Next (resume here)

State 2026-11-26 00:15 (V-C2-noble2). Export chain now: `work/hh_noble_prefix.glb` (the 21:14 LOD-repaired export)
-> `scripts/clip_edit.py ... scripts/fault_fix.json` -> `work/hh_noble_fixed.glb` -> `scripts/fix_hand_weight.py
work/hh_noble_fixed.glb work/hh_noble_w.glb 7019` (left-hand vertex 7019 and its seam copies skinned to the ring
finger: hand stretch 5.50 -> 4.44 in every Mraal/Ssekh/Xith clip) -> `export/hh_noble.glb` (not yet kc_apply'd).
Parts: all six painted (`gk_halberd` partuv 1.05: 65.7 / 1.17 / 1.08 / 0.0; `xi_crest` cut into band/spike sectors:
70.8 / 1.23 / 1.15 / 1.8, its finish queued after the bosses' prep); fitted: horns, gorget, halberd (upright in
GK_Flight, grip 0.3), tail-cloth, pauldrons (clavicles). `xi_crest` fit pending its export.
Heavy chains: `work/prep_batch.sh`, `work/paint_chain.sh <wait-pid> <props>` (Meshy then finish after the PID);
logs in `output/hesper_hive/V-C2/noble2/`. Numpy depth probe there: `probe.py`, `allclips.py` (every clip + props).

Remaining, in order: crest fit; probe all clips and fix arm/prop/head-in-body and floor faults (Noble_* too, lead
2026-11-26); gates (`run_gates.sh export/hh_noble.glb --config gates.json` through vc2_heavy) with pass counts
before/after per creature (before = `output/hesper_hive/V-C2/noble/gates1/gates.md`); kc_apply build/install
hh_noble.glb; install the parts (`tools/install_model.py --world hesper --root output/hesper_hive/root`);
`scripts/make_binding.py`; stand-ins; build.py; captures `--families court`; after-silhouette sheet. Weapons repaint
(STUB) last.

## V-C2b-court (2026-11-26, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court_brief.md`) - resume here

Scratch `output/hesper_hive/V-C2/court/` (logs, `tools/mgate.py` + `tools/mg.sh` = the shared gate's own code on
LOD0 only for named clips, in Blender through vc2_heavy, about 5 s per clip; `tools/gripview.py` prop-space hand
views; `tools/handdist.py` hand-to-prop distance per clip; `tools/profile.py` prop cross-sections).

- Gate config fixes (`gates.json`; old copy `work/gates.before_court.json`): every weapon's grip surface was empty
  in gates2 (grip_contact UNVERIFIED in every clip: the boxes of cleaver/rifle L were written in glTF instead of
  prop Z-up coordinates, the +-3 cm boxes caught no vertices of the old weapon meshes), so gates2's 5/40 never
  measured a grip. New boxes around each handle where the six-digit hand sits (`shots/gv_*.png`). Mraal's and Xith's
  L hands are free in their clips (`tools/handdist.py`: Xith L 45 cm from the rifle in Flight, Mraal L 10-30 cm from
  the haft, touching only the axe head in passing), so their L grip entries are removed (Open question 1). The six
  parts are gated as unheld props (pauldrons, horns, gorget, tail-cloth, crest).
- Baseline with the fixed config, LOD0, export 00:06: **0/40** (`court/base0`): every R grip palm 19-25 mm off the
  handle and the sixth digit (`B_*_Finger5`, a real finger outside the little finger) 52-62 mm off.
- Tools (copies, the demon toolkit untouched): `scripts/grip_polish6.py` (six digits), `scripts/motion_fix_court.py`
  (free_arm `clear_body`: the free arm's wrist path pushed out of the skin by the gate's arm_body measure, re-solved
  in rounds), `scripts/court_specs.py` (per-group specs `motion_fix_court_<group>.json`, npz in `court/`),
  `scripts/court_build.sh <out> [solve groups] [apply groups]` (apply in order, then the Holster_L offset
  `court/holster.json`: sidearm 9 mm out of the L thigh in Noble_*).
- Fists: `grip_polish_court.json` -> `work/grip_polish_court_v1.json` (fang 0.3 mm pen / every digit <= 1 mm; halberd
  1.3 / <= 0.7; Ssekh R 1.3, L 4.7 with a 11x web stretch between Finger4 and Finger5 -> v2 with a 22 deg finger
  span `grip_polish_court_v2.json`: R 1.37, L 1.44, digits <= 1.1; cleaver 3.98 (thumb) and rifle 7.2 (thumb, Finger2
  18 mm off) still open). The polished fists are applied with motion_fix hand mode `polished`, `move: prop` (the
  weapon moves into the solved fist; arms keep their path).
- Run c1 (`court/hh_noble_c1a.glb`, LOD0 `output/hesper_hive/V-C2/court/c1a`): Noble_Flight and Noble_Hit pass;
  Noble heads unchanged (head_fix used its own obstacle set without the wings/plates the gate counts: now the
  gate's set, `GateHead` in motion_fix_court.py); free_arm L in Noble_AttackRanged pushed the elbow into the body
  (11.9 mm; now limited to +-25 deg around the authored elbow); Xith_Dead's free-arm solve ran 20+ min and was
  stopped (corpse arms now left to a later pass).
- Sunk mounts (allowed kind): Mraal's pauldrons sit 49-54 mm into the shoulder skin at rest and 52-60 in motion
  (rigid on the clavicles, the armour shell covers the shoulder joint; the extra few mm are the deltoid sliding
  under it, not the arm crossing the plate); Ssekh's tail-cloth 22-38 mm into the hips at rest and in motion
  (rigid on the pelvis, covering the tail root).

- Runs c2-c5 (all LOD0 gates in `output/hesper_hive/V-C2/court/<run>`): corpse heads by `scripts/corpse_head.py`
  (`court/motion_fix_corpse.npz`: Noble roll 15 deg, GK pitch -15, one correction per clip eased in where the
  head starts to sink and equal on Death and Dead); Noble_Cast head by head_fix with the gate's obstacles; Noble
  free arms: AttackMelee L+R, AttackRanged L (+-25 deg around the authored elbow) + R, Cast R only (the L rebuild
  flipped the forearm twist); `swivel_after` R +30 deg in AttackRanged 0.15-0.45 s (`tools/swtest.py`: 3.7 -> 1.4);
  the R wing folds back 10 deg in AttackMelee 0.56-0.98 s (`local_bump`; the wrist cut the wing membrane, 2.34 ->
  0, `tools/wingtest.py`); Holster_L 9 mm out of the L thigh in every Noble clip but Cast (there the L forearm
  comes down onto it: 14 mm out made it 3.6).
- **Installed 2026-11-26 15:30**: `export/hh_noble.glb` = `court/hh_noble_c5.glb` (= pre_motionfix + noble +
  corpse groups + holster; Ssekh/Mraal/Xith/GK clips unchanged from the 00:06 export except the GK corpse heads;
  old export `work/before_court/hh_noble.glb`), kc_apply build + install, `scripts/make_binding.py` (HOLD keeps
  Ssekh, Mraal, Xith, the Gatekeeper on their map-2 stand-ins: their clips have not passed), stand-ins
  make_binding, build.py (no warnings). Windowed isolated `hh_vharakesh.odm` load with actor models: 0 'load
  failed', 367/367 actors textured (`output/hesper_hive/V-C2/court/load1/game.log`). Parts not installed (all
  belong to held rows). Trace sheets (48 fps): `review/court_trace/`.

Pass table (LOD0, accepted exceptions = gsumb waivers: stance/gait, angular acceleration and rotation step, blow
timing):

| Clip set (descriptors) | gates2 (old config, grips UNVERIFIED) | base0 (fixed config) | now |
|---|---|---|---|
| Noble_* (Noble A-C) | 1/7 | 0/7 | **4/7; 7/7 with the listed exceptions** (c5; full all-LOD run on c4 the same apart from a Cast sidearm 2.1 mm, fixed in c5) |
| Ssekh_* | 4/8 | 0/8 | 0/8 (c2: v2 fists give a 10.5x web stretch Finger4-5 L, 5.4x R, L curl 8.5 deg; not installed) |
| GK_* | 0/7 | 0/7 | 0/7 (c2: grip fixed, corpse heads fixed; horns 8-37 mm, halberd 10-12 mm into the wings, arm R 12.9) |
| Mraal_* | 0/10 | 0/10 | 0/10 (c1 only: free arms made L roll flips; not applied) |
| Xith_* | 0/8 | 0/8 | not solved (rifle 23-46 mm into the R forearm, fist thumb 7.2 mm into the rifle) |

Noble_* remaining rows, all on the attack/cast swings and none a contact fault: AttackMelee forearm twist 95, wrist
roll 64.9, upper-arm roll 83.5 (R; baseline 103/-/120 plus elbow plane 28, now 0); AttackRanged upper-arm roll L
84.9 (baseline 87.8); Cast upper-arm roll L 113 (baseline same) = the library swing's own rolls (allowed kind).
Outside the four kinds (Open questions): blade_edge_share 0.35/0.37 in AttackMelee/Cast (the fang cuts with the flat
at the gate's blow sample; turning it 90 deg in the fist is a fit change for the lead); arm_stretch_p99 L 2.03 in
Cast (skin weights, limit 2.0, unchanged by clips).

Open questions (cheaper-to-undo calls taken):
1. Mraal's and Xith's L hands are declared free (their clips never hold the haft/rifle) instead of authoring a
   two-handed hold; a support-hand rework (lancer route) is the alternative.
2. Grip boxes cover the handle where the six-digit hand sits (guard/pommel inner faces included for the short fang).
3. Sunk mounts listed: pauldrons, tail-cloth, gorget (50-73 mm into the neck, rigid on B_Neck), the Conductor's
   collar, the Hierarch's mantle.
4. A 10 deg wing fold in Noble_AttackMelee (silhouette edit made only to clear the wrist from the wing; also wanted
   in GK_/Conductor's copies of that clip).

Next (resume here, in order): Ssekh fists without the web stretch (couple Finger5 to Finger4's curl in
grip_polish6, or polish with `fingers` [1,2,3,4,0] and copy Finger4's delta to Finger5) -> re-gate; GK: drop the
Cast L free arm (twist flips), horns vs back/wings (head pitch or horns fit), halberd vs wings (stronger fold
0.5-0.7 s), R arm 12.9 in AttackRanged (swivel_after +30 as the Noble); bosses (`../hh_noble_bosses_claude` README);
Mraal and Xith from c1 (`court/motion_fix_mraal.c1.npz`, specs in `scripts/court_specs.py`): free arms only where
they fix elbow planes, clear_body is slow and did not converge on corpses; polish v2 for cleaver/rifle thumbs
(`grip_polish_court_v2.json` spec exists for the two Ssekh hands; add cleaver/rifle). Remove a row from `HOLD` in
`scripts/make_binding.py` once its clips pass, then kc_apply build/install, bindings, build.py, windowed load.

## V-C2b-court2 (2026-11-26 15:40-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md`) - resume here

Lead rulings recorded (also in `lanes/V-C2.md`): (1) Mraal's and Xith's L hands free: accepted; (2) grip boxes where
the six-digit hand sits: accepted; (3) pauldrons, tail-cloth, gorget, collar, mantle sunk at their mounts: accepted
as deliberately sunk mounts while nothing visible pokes through at fighting distance; (4) the 10 deg R-wing fold in
Noble_AttackMelee: accepted; (5) the fang's blade_edge_share 0.35 (Noble AttackMelee/Cast) and arm_stretch_p99 2.03
(Cast): listed exceptions; (6) the bosses' 200x+ arm stretch is the shell mesh (weld, see the bosses' README).

New tools (scratch `output/hesper_hive/V-C2/court/tools/`): `side.py` (PIL point views, side + front, body grey,
wings light blue, props red/blue/green), `gwhere.py` (which body bones a gate prop_body row's worst prop vertex sits
in), `gpen.py` (hand vertices inside a prop, per bone), `bumpscan.py` (prop depth over a time window for +-x/y/z
bone bumps), `hornscan.py` (proxy only: unreliable, the normal-sign proxy reads 60-100 mm where the gate reads 0).
Project: `scripts/couple_finger5.py` (Finger5 chain takes Finger4's solved deviation from rest: Ssekh web stretch);
`scripts/court_specs.py` now reads `work/grip_polish_court_v3.json` (Ssekh fists, F5 coupled) and keeps Ssekh's
Cast/Dive free arms within +-25 deg of the authored elbow (PHI25; c2 flipped the forearm twists).

Gatekeeper (GK_*), not passed. With the c2 solve: arm L 5.9 (AttackMelee), arm R 12.9 (AttackRanged), head 10.7
(Cast), halberd 3-12 mm into the wings, horns 8-37 mm. The horns are 0.78 m and sweep back; every deep horn vertex
sits in the R cloak wing (`gwhere.py`: B_Wing_R_Lead/Finger1-3, near the wing root beside the head; in the corpses the
horn tips press into the outspread wing on the floor). Horn fit variants (`court/hv/spec*.json`, gated in one run each
as extra props: `court/hv1`, `hv2`): raising, moving forward, shrinking (0.68 m) change little; tilting the tips up
helps (rotate x -30..-60): best `h12` (centre [0, 1.42, 0.06], rotate [-30, 180, 0]): AttackMelee 15.0, AttackRanged
14.4, Cast 17.8, Dead 7.5, Death 10.4, Flight 0, Hit 13.8 mm (h0 = the current fit 36.6/22.3/34.3/8.1/14.3/0/19.5).
Whole-clip cloak changes (`court/wv/A-C`: both wings lowered, folded back or raised 15 deg) move the horn rows by
under 2 mm and make the halberd/arm rows worse. So the horns cannot clear the cloak wing by fit or wing pose alone:
Open question 5 below. Not installed; GK stays in `HOLD`.

Ssekh: `work/grip_polish_court_v3.json` = v2 with Finger5 coupled to Finger4 (`couple_finger5.py`), solved 16:10,
built `court/hh_noble_c6.glb` (not installed). Gate (LOD0, `output/hesper_hive/V-C2/court/c6_ssekh.sum`): **worse**:
the coupled F5 opens the R grip (gap 8.1 mm), pushes the L fist 9.9 mm into the fang, hand stretch 6.1 (L) / 5.4 (R)
(v2: 10.5/5.4); Cast arm L 12.1 with a 111 deg forearm-twist step even with the +-25 deg free arm (PHI25), Dive arm
L 7.1 / R 3.2, arm stretch R 4.8. `court_specs.py` points back to v2 (PHI25 kept). Next for the web stretch: polish
with Finger5 inside the solve (a coupled F4+F5 search in `grip_polish6.solve_finger_m`), not a copy afterwards.

Pass table court2 (LOD0): Noble_* unchanged (4/7, 7/7 with exceptions, installed); GK 0/7 (horns, above); Ssekh 0/8
(c6 worse than c2); Mraal 0/10 and Xith 0/8 not started this session.

Open questions (court2): 5. GK horns vs the cloak wing: options (cheapest to undo first) (a) accept horn tips in the
cloak wing membrane as a listed exception (the cloak is a membrane, the contact is at its root beside the head);
(b) refit to `h12` (tilted 30 deg up: rows drop to 7.5-17.8 mm, still failing) and add per-clip R-wing bumps;
(c) a smaller horn set or horns that sweep up instead of back (H-73 silhouette change, lead's call).

Next (court2, resume here): Ssekh from v2 (c2) with a coupled F4+F5 polish and the Cast/Dive arms; once it passes
apart from the tail-cloth (ruling 3), the blade_edge_share rows (as ruling 5) and the library roll rows, take Ssekh
out of `HOLD` and install (kc_apply build +
install hh_noble.glb from `court/hh_noble_c6.glb` copied to `export/`, `install_model.py export/hh_ssekh_*.glb
--world hesper --root output/hesper_hive/root`, make_binding x2, build.py, windowed load of a D12 map). GK: lead's
answer to Open question 5, then the Noble c5 choices in `court_specs.py` 'gk' (Cast free arm R only, swivel_after R
+30 in AttackRanged, head_fix Cast). Mraal, Xith as the court section's Next.

## V-C2b-court3 (2026-11-26 16:30-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court3") - resume here

Lead ruling 7 (Gatekeeper horns vs the cloak wing): keep the H-73 swept-back horns; take the tilted refit (`h12`) and
accept the residual horn-tip contact with the wing membrane root as a listed exception only if a close-up at fighting
distance (viewer at 48 fps and one in-game shot) shows nothing poking through; otherwise shorten the horns along their
sweep (size 0.78 -> about 0.66) and re-check. The wing pose is not changed for this.

Ssekh web stretch: `scripts/web_relax.py <spec>` (spec `web_relax_ssekh.json`): coordinate descent on Finger1-5's
joints (thumb kept) at the solved fist, minimising the gate's own hand_stretch measure (edges with both vertices
weighted > .5 to the hand) over 4.0 plus per-digit grip pen over 1.5 mm / gap over 2 mm on the gate's samples (exact
signed distance). `tools/hstretch.py` (scratch `output/hesper_hive/V-C2/court/tools/`) reproduces the gate's
hand_stretch_max exactly (v2: L 10.49 F41-F51 web, R 5.42 F32-F42 web; the authored fists were L 4.44 / R 2.81).
Result `work/grip_polish_court_v4.json` (v2 with both Ssekh fists relaxed; other keys unchanged): R stretch 5.42 ->
4.00, pen <= 0.33 mm, gaps <= 1.86; L 10.49 -> 3.94, pen <= 1.36, gaps <= 1.93. `court_specs.py` now reads v4, and
Ssekh_Cast keeps its authored L arm (the L rebuild flipped the forearm twist in c2 and c6: roll step 111-114; the
SupportArm twist share wraps when the authored hand roll nears 180 deg); solve -> `court/hh_noble_c7.glb` (= c5 +
ssekh), gate `output/hesper_hive/V-C2/court/c7_ssekh.sum`.

Ssekh results (LOD0, `output/hesper_hive/V-C2/court/c7_ssekh.sum`, `c8_ssekh.sum`): with the v4 fists every grip,
hand-stretch and finger-curl row passes; c7 left Cast elbow plane L 10.1 (the authored library arm; baseline the same)
and Dive arm L 7.05 (the forearm in the chest at 0.33 s, `tools/armwhere.py`). c8 tried the Cast L rebuild with no
twist share: elbow plane gone but a wrist roll step 108 (the constructed hinge normal flips as the arm straightens),
so Cast L stays authored and gets `scripts/elbow_plane_fix.py` (the upper arm turns about its own long axis until its
-Z hinge is perpendicular to the forearm; forearm, twist and hand keep their world rotations, so no joint moves;
only down to 3 deg; Ssekh_Cast L 10.1 -> 3.1 with at most 15.5 deg of upper-arm roll). Dive: `swivel_after` L +50 deg
over 0.1-0.6 s (`tools/armscan.py`: +35 2.0 mm, +45 0.4, +55 0; c8: arm row gone). Build c10 = c5 + ssekh + elbow.

Gatekeeper: ruling 7 applied: `scripts/fit_court.json` horns centre [0, 1.42, 0.06], rotate [-30, 180, 0] (= court2's
`h12`), `export/hh_gk_horns.glb` re-fitted (old copy and old spec `work/before_court3/`; winding 0). `court_specs.py`
'gk' takes the Noble c5 choices: Cast free arm R only, `swivel_after` R +30 deg in AttackRanged 0.15-0.45 s, head_fix
GK_Cast target 5 mm; build c9 = c8 + gk (gate `c9_gk.sum`).

Ssekh gate c10 (LOD0, `output/hesper_hive/V-C2/court/c10_ssekh.sum`): **8/8 with the listed exceptions**; every grip,
hand-stretch, finger, arm-in-body, elbow-plane, head and roll-step row passes. Left (all of the allowed kinds or the
rulings): tail-cloth 22-38 mm at its pelvis mount (ruling 3; viewer sheet `review/court3_trace/ssekh_tailcloth.png`:
nothing pokes through), the fangs' blade_edge_share 0.41-0.61 (as ruling 5 for the Noble fang: no fit change),
arm_stretch p99 2.03 (Cast L) and max 4.81 (Dive R) = skin weights, the authored clips' own values (base0 2.02 / 4.95),
and the library rolls (upper-arm 78-111, wrist 52-62, base0 the same or higher).

**Installed 2026-11-26 17:14** (`output/hesper_hive/V-C2/court/install2.log`): `export/hh_noble.glb` = `court/hh_noble_c10.glb`
(= c5 + ssekh + elbow; old export `work/before_court3/hh_noble.glb`; winding 0), kc_apply build + install, the
tail-cloth part with install_model.py, Ssekh out of `HOLD` in `scripts/make_binding.py`, stand-ins make_binding,
build.py (1 table changed, no warnings), rampcheck 0, windowed minimized load of hh_d12.blv: 0 'load failed', 45/45 actors textured (`output/hesper_hive/V-C2/court/load3_hh_d12/game.log`).

Gatekeeper c9 (LOD0, `c9_gk.sum`, horns at h12): arm R 12.9, head 10.7 and the Cast roll steps are gone. Left:
AttackMelee arm L 5.85 (0.54 s; `tools/armscan.py` on c9: swivel +20 deg 0.3-0.8 s -> 6.9 proxy, others worse: needs a
`fa('L', body_margin=0.008, body_rounds=6)` or the elbow_plane-style roll), halberd into the head in AttackMelee 10.5
(0.69 s) and Flight 3.0 (0.65 s), into the R wing's leading edge in Cast 11.6 (0.54 s) (`tools/gwhere.py`;
`tools/propscan.py` on c9: AttackMelee B_R_Hand z+ 20 deg 0.45-0.95 s -> 4.3 proxy, try 30; Flight B_R_Hand z+ 8 is
0 in the proxy but the proxy also read 0 before; Cast: no single wrist/wing bump below 9.8 in the proxy, the shaft lies
along the wing's leading edge 0.38-1.04 s), horns 7.5-17.8 mm, gorget 50-73 (ruling 3), arm_stretch p99 2.03 (skin).
**Ruling 7 check failed:** close-ups at the worst horn frames (`review/court3_trace/gk_horns_closeups.png`) show the
horns crossing the wing membranes in AttackMelee, AttackRanged and Hit, so the horns are to be shortened along their
sweep: variants k1-k4 (size 0.66 / 0.60, centre z 0.06-0.10, tilt -30..-40) fitted in
`output/hesper_hive/V-C2/court/hv3/` with a gate config `hv3/gates_hv3.json` (each variant an extra prop): run
`bash output/hesper_hive/V-C2/court/tools/mg.sh level_generation/creatures/hh_nobles_claude/court/hh_noble_c9.glb
output/hesper_hive/V-C2/court/hv3/gates_hv3.json output/hesper_hive/V-C2/court/hv3g GK_AttackMelee GK_AttackRanged
GK_Cast GK_Dead GK_Death GK_Flight GK_Hit`, take the best into `scripts/fit_court.json`, re-render the close-ups. GK
stays in `HOLD`.

Next (court3, resume here, in order): GK (horn variants above, then the halberd/arm fixes as `local_bump` /
`swivel_after` in `court_specs.py` 'gk', re-solve on `work/pre_motionfix` or incrementally on c10, gate, look); then
Mraal and Xith (c1 state: start from `court_specs.py` 'mraal'/'xith', use `web_relax.py` on their cleaver/rifle fists
with `fingers` [0-5], `palm_gap`, `move_x` instead of more polish rounds, Cast-L-style authored arms plus
`elbow_plane_fix.py` where a rebuilt free arm flips its twist). Every install: kc_apply build + install hh_noble.glb
from the newest build that contains every passed group (apply order c5 -> ssekh -> elbow -> gk -> ...), parts with
install_model.py, take the row out of `HOLD`, bindings, build.py, rampcheck, windowed load (D11 GK, D12 court three).

## V-C2b-court4 (2026-11-26 17:20-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court4") - resume here

Order: Hierarch mantle (ruling 8, `../hh_noble_bosses_claude/README.md` court4), Gatekeeper, Mraal, Xith. New scratch
tool `output/hesper_hive/V-C2/court/tools/pokeback.py` (body pixels through a rigid mantle from behind, in the
mantle node's frame, legs/torso split) and `pokescan_zid.py` (its z-buffer).

Gatekeeper (on `court/hh_noble_c9.glb` = c10's GK clips + the gk group; LOD0 `mg.sh` runs `hv3g`, `hv4g`):
- Ruling 7 re-check: the shortened horns do **not** clear the cloak wings. `hv3` k1-k4 (size 0.66/0.60, tilt -30..-40,
  centre z 0.06-0.10): 15.3-21.9 mm (AttackMelee/Cast/Hit), 7-11 (Dead/Death), worse than h12 (the installed fit,
  0.78: 15.0/14.4/17.8/7.5/10.4/0/13.8). More upright `hv4` m1-m5 (tilt -45..-60, 0.66-0.78; `hv4/spec.json`):
  13.1-19.3 AttackMelee/Cast, 17-19 Hit, 3-8.5 AttackRanged, 4.7-11.7 corpses: no variant under ~13 mm in the swings.
  The contact is the wing root and leading edge crossing the horns' mid-sweep beside the head (court2 `gwhere`), not
  the tips, so shortening along the sweep cannot remove it. Needs the lead (Open question C4-1 below). GK stays in HOLD.
- Halberd into the head, AttackMelee 0.69 s (10.5): `propscan.py` B_R_Hand z+ 45 deg over 0.45-1.0 s -> 0 (40 over
  0.45-1.05: 2.5; 50: 3.8). Not yet in `court_specs.py` 'gk' (add `['B_R_Hand', 0.45, 1.0, [0, 0, 1], 45]` to its
  AttackMelee `local_bump`, then gate: the wrist rows may grow).
- Halberd along the R wing's leading edge in Cast (11.6 gate, 10.0 proxy, 0.38-1.04 s): no single wing or wrist bump
  helps (R wing x+-/z+- 20: 10.9-14.1; wrist x/y/z 20-25: 8.3-14.5; best B_R_Hand y+ 25 -> 8.3). Flight 3.0 (gate) reads 0
  in the proxy.
- L forearm in the L wing's leading edge (B_Wing_L_Lead), AttackMelee 0.4-0.6 s (5.85 gate, 9.7 proxy): swivels
  +-20..50 and upper-arm rolls 15: 7.8-13.4; L wing lift x+ 15 over 0.3-0.75 s: 4.4, but not monotonic (x+ 20-35 and
  other windows 5.5-11.2). Not applied.

Mraal (not passed, not installed; GK/Mraal/Xith stay in HOLD):
- Fists: `web_relax_court_v5.json` (thumb included, palm_gap, move_x) on v1 -> `work/grip_polish_court_v5.json`
  (log `work/web_relax_v5.log`): cleaver R web stretch 3.38 -> 3.38, digits F2 2.85 -> 0.33, but the thumb/palm stays
  3.93 mm inside the haft; rifle R stretch 7.71 -> 3.73, F2 gap 18.5 -> 2.07, thumb 7.15 inside. `court_specs.py`
  takes only these two keys from v5 (POLMAP), Ssekh keeps v4.
- `court_specs.py` 'mraal': free arms now PHI25 (+-25 deg about the authored elbow) in every clip but Dead (authored).
  Solve (vc2_heavy, about 20 min, log `output/hesper_hive/V-C2/court/solve_mraal_c4.log`) -> `court/motion_fix_mraal.npz`;
  `court/hh_noble_c11.glb` = c10 + mraal. Gate LOD0 `output/hesper_hive/V-C2/court/c11_mraal.sum`: 0/10. Left: cleaver
  thumb 3.93 in every clip; arm in body L 6-54 / R 21-35 mm (AttackRanged, Cleave, Death worst; Cast 7.6, Running 6.1,
  AttackMelee 6.7); cleaver in body 8.8-32.8 (AttackMelee, AttackRanged, Cleave, Death, Running); roll steps 36-163
  (AttackMelee L forearm 163, Cleave, Death: the PHI25 arms still flip); Walking knee 13-19 deg (walking_knee_min) and
  palm_thigh L 77-90 (Standing/Walking: the L hand rests on the thigh: probably a style row); floor rows are gone (lift).
  Pauldrons 37-60 (ruling 3). Base0 had the same kinds, larger (arms up to 61.6, floor 14.6, grip gap 57.9).
- Next for Mraal: the cleaver thumb (polish the thumb alone with a larger lift, or `grip_polish6` with `align_from` onto
  a box 2-3 cm along the haft); arms: authored arms + `elbow_plane_fix.py` + `swivel_after` per window instead of free
  arms where the twist flips (AttackMelee L, Cleave, Death), `armscan.py` for the swivel angle; Death/Cleave arms 30-54
  mm need a real rebuild (free arm with clear_body and more rounds) or a `copy` of the Dead arms.

Xith: not started this session (rifle fist v5 ready: thumb still 7.15 inside).

Next (court4, resume here): the lead's answer to C4-1 (GK horns) before any more GK work; then GK halberd/arm as
above; Mraal from c11 (list above); Xith from the v5 rifle fist (thumb first). Builds: c10 (installed) -> + gk -> + mraal
(c11 = c10 + mraal); each install as court3's (kc_apply build/install hh_noble.glb, parts, HOLD, bindings, build.py,
rampcheck, windowed load of D11/D12).

Open questions (court4): C4-1. GK horns vs the cloak wing after the ruling-7 shortening failed: (a, cheapest to undo)
keep h12 and list the horn rows with the close-ups as the evidence (they do show through); (b) allow a horn-only wing
pose change (the R wing root lowered/spread 10-15 deg while the head is near it) - ruling 7 forbids it today; (c) a
horn design that sweeps up instead of back, or smaller horns (H-73 silhouette change, lead's call).

## V-C2b-court5 (2026-11-26 18:40-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court5") - resume here

Lead rulings 9 (GK horns may rise: tips 35-45 deg above the horizontal from the side, same size; if that alone does
not clear, the wing roots may go lower/forward up to 15 deg) and 10 (Hierarch leg remnants accepted, bosses README).
Nothing installed this session; GK, Mraal and Xith stay in `HOLD`.

New tools (scratch `output/hesper_hive/V-C2/court/tools/`): `hornfit.py` (horn depth in the whole skin, wings included,
exact signed, 24 Hz, per fit variant: lift about the horns' base, dz/dy, optional windowed one-side wing-root bump;
`SHOW="out.png clip@t ..."` point views; reads within ~1 mm of the gate), `horngeo.py` (tip direction/elevation and
root gap of a fitted horn GLB in the Flight pose), `horn_closeup.py` (z-buffered close-ups around the head, five
views; `HORN_WING` applies wing bumps). Project: `scripts/fist_shift.py` (joint grid search of a fist's hand-in-prop
transform on the gate's hand samples), `web_relax.py` option `turn_x` (prop turns in the fist), `motion_fix_court.py`
`local_bump` optional 6th item = plateau ramp (s); `propscan.py` variants take `:<ramp>` likewise.

**Finding: the installed-fit horns point forward, not back.** The thin spikes run forward over the brow and end about 22 cm in
front of the face, about 30 deg below the horizontal in Flight; the thick curl sits behind/over the skull (`fit_court.json` rotate [-30, 180, 0]: the 180
turned the kit's back-pointing horns forward; H-73's yaw-90 silhouette shows the same). Ruling 9 asks for tips back
and up, so the fits below drop the 180: `output/hesper_hive/V-C2/court/hv5/` (`spec.json`, n10-n50 = rotate [rx, 0, 0],
centre [0, 1.42, 0.06], size 0.78). Tip elevation in Flight (`horngeo.py`): n10 36, n15 41, n20 46, n30 56 deg.
Side silhouettes before/after: `review/court5_gk_horns_side_before_after.png` (h12 installed fit vs n20, Flight and Hit,
three yaws).

GK horn rows (hornfit, worst mm per clip AttackMelee / AttackRanged / Cast / Dead / Death / Flight / Hit; logs
`hv5/scan_n.txt`, `hv5/wingbumps_n20.txt`, `hv5/scan_lift_old_orientation.txt`):

| Fit | AM | AR | Cast | Dead | Death | Flight | Hit |
|---|---|---|---|---|---|---|---|
| h12 (installed export, tips forward) | 14.5 | 13.2 | 12.2 | 4.9 | 10.4 | 0 | 12.8 |
| n10 (tips back, 36 deg) | 9.2 | 2.3 | 10.9 | 7.3 | 8.7 | 0 | 13.5 |
| n15 (41 deg) | 8.5 | 7.3 | 11.6 | 9.8 | 8.9 | 0 | 10.1 |
| n20 (46 deg; gate c13: 13.1 / 9.5 / 12.8 / 10.5 / 11.6 / 0 / 14.3) | 11.4 | 8.9 | 9.8 | 10.5 | 11.6 | 0.8 | 9.3 |
| n20 + wing root 15 deg lower / forward / both, over the contact window, the touching wing only | 9.4-11.9 | - | 10.7-13.9 | - | - | - | 12.4-18.5 |

What they touch: in AttackMelee/Cast/Hit the rising wing's leading edge (B_Wing_*_Lead) crosses the horn spikes at
head height (Hit: the wings spread level with the horns); in AttackRanged/Dead/Death the horn base and spikes press
into the wing-root skin on the upper back (weighted to B_Spine2, beside B_Wing_L_Arm) as the head bows forward. The
wing-root bumps cannot reach the Spine2-weighted root skin and only move the leading-edge contact by +-3 mm.
Close-ups (`review/court5_trace/gk_horns_n20_closeups.png`: AttackRanged 0.17, Death 0.54, Hit 0.08, AttackMelee
0.83) show the spikes through the wing membranes in Death, Hit and AttackMelee: not listable under ruling 7's rule.
Open question C5-1 below. `scripts/fit_court.json` and `export/hh_gk_horns.glb` are unchanged (still h12).

GK clips (`scripts/court_specs.py` 'gk', solves on `work/pre_motionfix`, applied to the installed c10):
- Wrist turn B_R_Hand local z+ (`local_bump`): AttackMelee 45 deg over 0.45-1.0 s (halberd into the head 10.5 -> 0),
  Cast 50 deg plateau 0.25-1.25 s ramp 0.15 (halberd along the R wing's leading edge 11.6 -> 0; `propscan.py`: x+ 50
  6.3, y+ 50 6.7, z+ 50 0, the minus axes 34-58), Flight 8 deg over 0.45-0.85 s (shaft into the head 2.96 -> 0).
  The R wrist rows did not grow (AttackMelee wrist roll 62.9 -> 57.8).
- L forearm in the L wing's leading edge (AttackMelee 0.4-0.6 s, gate 5.85): `fa('L', body_margin=0.008,
  body_rounds=6)` gave 10.5 and a 36.5 deg twist step (c12), an L wing lift x+15 over 0.3-0.75 s gave 8.2 (c13);
  `armscan.py` swivels -20..+50 and B_Wing_L_Lead bumps +-20 on every axis: 7.4-14.9 (proxy; as-built proxy 9.7).
  Kept as c9 (default free arm, 5.85): open.
- Builds: c12 = c10 + gk (L margin), c13 = c10 + gk (L wing lift), **c14 = c10 + gk (final spec)**: gate
  `output/hesper_hive/V-C2/court/c14_gk.sum` with the n20 horns (`hv5/gates_n20.json`).

Mraal cleaver grip (3.93 mm in every Mraal clip, limit 3.0): it is not the thumb tip but the thumb web/thenar skin
(vertices 1170/1201/1250/1329/1418-1446, weighted B_R_Hand 0.2-0.84 with Finger0/Finger0.001), which the closed thumb
folds into the fist's hollow. `web_relax.py` with `turn_x` (`web_relax_court_v6.json`, log `work/web_relax_v6.log`):
no accepted move in 22 rounds (stopped; no v6 written). `fist_shift.py` (+-3 mm grid x turns 0/5 deg): best 3.72 with
F2 3.05 (`fist_shift.py web_relax_court_v5.json "phase_cleaver R" --mm 3 --step 1 --deg 0,5`). Turning the thumb
root +-10/20 deg about its axes: 4.38-4.83 (worse). The haft is 2 cm thick and curved through the grip box
(`tools/profile.py`: y shifts 9 cm over the 18 cm box). Next: re-polish the thumb with the prop slid 2-3 cm along the
haft to its straight part (`grip_polish6` `align_from`), or a thumb opened around the haft (thumb over the index,
not across the palm). Mraal arms/cleaver/rolls unchanged from court4 (c11).

Xith: not started.

Pass table court5 (LOD0; exceptions = gsumb waivers, ruling 3 sunk mounts, ruling 5 kinds):

| Clip set | base0 | court4 | court5 |
|---|---|---|---|
| GK_* (n20 horns) | 0/7 | 0/7 (c9) | c14: 1/7 with exceptions (Flight: gorget only); horns 9.5-14.3 in the other six (C5-1); without the horn rows 6/7 with exceptions (gorget ruling 3, Cast arm_stretch p99 2.03 as ruling 5, library rolls); AttackMelee L arm 5.85 the one other real fault |
| Mraal_* | 0/10 | 0/10 (c11) | unchanged (c11) |
| Xith_* | 0/8 | 0/8 | unchanged |

Open questions (court5): **C5-1. GK horns after ruling 9:** no back-and-up fit (35-56 deg) with or without the
15 deg wing-root bumps gets the horn rows under 8 mm in AttackMelee, Cast, Hit, Dead and Death, and the close-ups show
spikes through the wing membranes. Options, cheapest to undo first: (a) install the GK with no horns once its L arm passes (row out of
`HOLD`, `hh_gk_horns.glb` dropped from its attachment list in `scripts/make_binding.py`; halberd and gorget stay) until a
horn design is chosen; (b) a compact horn set that stays within the head's silhouette (size about 0.4-0.45 m, tips
up, no spike past the back of the skull: the wings cross head height in Hit and AttackMelee); (c) per-clip wing poses
beyond 15 deg (Hit: wings held below head height; corpses: wings spread wider) - a silhouette change in five clips.

Next (court5, resume here): the lead's answer to C5-1; then GK L arm (AttackMelee 0.4-0.6 s; a solved free arm with
the wing's leading edge in its body measure, or an elbow swivel solved per frame against the wing only), install GK
from the newest build (c14 contains c10 + gk; any later group applies on top: c5 -> ssekh -> elbow -> gk -> mraal);
Mraal from c11 (cleaver thumb re-polish first: it alone fails Hit, Standing, Walking; then the arm/cleaver rows as
court4's list); Xith from the v5 rifle fist.

## V-C2b-court6 (2026-11-26 19:15-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court6")

Lead rulings 11 (GK horns: a compact pair, about 0.45-0.5 m, the same part scaled, swept back and up, inside the
head-and-wing-root outline so nothing crosses a membrane; then the L forearm; install), 12 (Mraal's cleaver thumb web:
one more polish; if the best stays <= 4.0 mm and only the thumb web skin is involved, list it) and 13 (Xith from the
v5 rifle fist). New scratch tools (`output/hesper_hive/V-C2/court/tools/`): `hornopt.py` (fast horn-fit grid: 7 GK
clips at 12 Hz, one near-head ExactSigned per frame, variants = uniform scale k about the horn root, lift, dy, dz;
reads within ~1-3 mm of hornfit/the gate), `wingscan.py` (horn depth per clip under eased local bone bumps),
`hornwhere.py` / `hornunion.py` (which horn vertices go in, by distance from the root / union over clips),
`headspace.py` (where the body passes around the head over all GK frames).

**C6-1. Ruling 11 cannot be met: no horn of any useful size clears the cloak wings.** Fits in
`output/hesper_hive/V-C2/court/hv6/` (`spec.json`: size 0.45/0.50, rotate [15/25/35, 0, 0], centre y 1.42/1.45;
tips 39-60 deg back and up, `horngeo.py`). hornfit (24 Hz, `hv6/*.glb.txt`) and hornopt grids (`hv6/opt1.txt`, 192
fits of the 0.45 part scaled 0.8-1.1 with lift -15..15, dy -4..2 cm, dz -1..3 cm; `opt2.txt` scale 0.55/0.7): the
best per scale, worst mm AttackMelee / Cast / Hit (the other four clips can reach 0):

| Horns (size of the part) | AM | Cast | Hit |
|---|---|---|---|
| 0.50 m (k 1.1, tips 53 deg) | 7.9 | 8.3 | 10.3 |
| 0.45 m (k 1.0, tips 64 deg) | 7.6 | 5.3 | 8.9 |
| 0.36-0.41 m (k 0.8-0.9) | 9.7-11.2 | 10.7 | 9.3-10.4 |
| 0.25 m (k 0.55, tips 70 deg, 8 cm above the skull) | 6.1 | 6.8 | 7.4 |
| 0.16 m (k 0.35, 4 cm above the skull) | 6.4 | 7.9 | 5.2 |
| 0.09 m (k 0.2, nubs) | 0 | 0 | 0 |

In AttackMelee, Cast and Hit the wing membranes (B_Wing_*_Lead, B_Wing_*_Finger3 and the Spine2-weighted wing-root
skin) pass within 4-5 cm of the top and back of the skull; the spikes go in 10-25 cm from their root
(`hornwhere.py`). Wing bumps on the compact pair (`wingscan.py`, GK_Hit, 20 deg about each axis on B_Wing_R_Arm,
B_Wing_R_Finger3, B_Wing_R_Root, and 15 deg head turns): 8.2-21 mm, none clears. Close-ups of the 0.45 m candidate
(`s45_r25_y142`: size 0.45, rotate [25, 0, 0], centre [0, 1.42, 0.06], tips 41 deg back and up):
`review/court6_trace/gk_horns_s45_closeups.png` (spikes through the membranes in AttackMelee 0.92, Cast 0.54, Hit
0.08). Gate configs: `output/hesper_hive/V-C2/court/hv6/gates_nohorns.json` (`gates.json` without gk_horns, absolute paths) and `hv6/gates_s45.json` (plus the candidate). Gate on c15 with it as an extra prop (`c15_gk.sum`): horns 17.1 / 9.1 / 14.3 / 0 / 6.5 / 0 / 11.6. Side and
front silhouettes, installed-export h12 vs the 0.45 m candidate vs no horns: `review/court6_gk_horns_side.png` (the
compact pair still reads as two horns from the front; from the side they barely show).
**Option taken (cheapest to undo): the Gatekeeper installed without horns** (`scripts/make_binding.py`: the
`hh_gk_horns.glb` attachment removed with a comment; re-adding it is one line plus an install of the part).
`scripts/fit_court.json` and `export/hh_gk_horns.glb` unchanged (h12). Options for the lead: (a, taken) no horns;
(b) horn nubs (about 0.1 m, k 0.2) that clear; (c) the 0.45 m pair with per-clip wing poses beyond ruling 9's 15 deg
in AttackMelee, Cast and Hit (the wings held below head height there).

GK L forearm (AttackMelee 0.4-0.6 s, 5.85 in c14): the L wing turns 25 deg about its local -x over 0.25-0.75 s
(`local_bump` in `court_specs.py` 'gk'; `armscan.py` on c14: 9.7 proxy -> 0, also 0 at 20 and 30 deg and 0.2-0.8 s;
+x 15 had given 8.2 in the gate in court5). Solve (log `output/hesper_hive/V-C2/court/solve_gk_c15.log`) ->
`court/motion_fix_gk.npz` (old `court/motion_fix_gk.c14.npz`), **`court/hh_noble_c15.glb` = c10 + gk**. Gate LOD0
`output/hesper_hive/V-C2/court/c15_gk.sum`: **7/7 with the listed exceptions** (no horns): gorget 50-73 mm at its
neck mount (ruling 3), Cast arm_stretch p99 2.03 (skin weights, ruling 5's kind), library rolls (AttackMelee R
forearm 94.9 / wrist 57.8 / upper arm 68.2, AttackRanged L upper arm 84.9, Cast L upper arm 113; the same as c9-c14).
Arm-in-body, grips, halberd-into-body, head rows all pass. Trace sheets at 48 fps with the halberd and gorget:
`review/court6_trace/GK_<clip>_48.png` (seven clips) and `gk_AttackMelee_L_48.png` (the L wing window).

**Installed 2026-11-26 19:44** (`output/hesper_hive/V-C2/court/install4.sh`, `.log`): `export/hh_noble.glb` =
`court/hh_noble_c15.glb` (old export = c10 in `work/before_court6/hh_noble.glb`; winding 0), kc_apply build +
install, `hh_gk_gorget.glb` and `hh_gk_halberd.glb` with install_model.py (winding 0), the Gatekeeper out of `HOLD`
(horns dropped), stand-ins make_binding, build.py (1 table changed), rampcheck 0 (hh_noble 133 materials, gorget 2,
halberd 2), windowed minimized isolated load of hh_d11.blv (places The Gatekeeper): 0 'load failed', 51/51 actors
textured (`output/hesper_hive/V-C2/court/load5_hh_d11/game.log`). Builds from here apply c5 -> ssekh -> elbow -> gk
-> mraal (c15 is the base for Mraal).

Mraal cleaver thumb web (ruling 12): one more polish along the haft: `fist_shift.py web_relax_court_v5.json
"phase_cleaver R" --mm 24 --step 6 --deg 0` (the prop slid up to 2.4 cm along and across the haft with the solved
fingers): best pen 2.13 but finger gaps 10-15 mm (the fingers leave the haft); nothing better than v5's 3.93 with
the fingers closed. 3.93 <= 4.0, only the palm/thumb-web labels (palm 3.93, F0 3.93; F1-F5 <= 0.33), and the
close-up `output/hesper_hive/V-C2/court/shots/c11_cleaver_grip.png` (three ortho views) shows no digit in the haft:
**listed exception (ruling 12)**.

Mraal (`court_specs.py` 'mraal', c11 rows by time, `gwhere.py`/`armwhere.py` on c11): most cleaver-into-body rows are
the cleaver in the free L arm/hand (AttackMelee 1.04 s L upper arm, AttackRanged 0.98 L forearm twist, Cleave 0.75 L
forearm/hand, Running 0.54 L fingers); Death 0.96 is the cleaver in the R foot/calf (the fall; base0 34.7). Arms:
AttackRanged L hand into the R hand 0.96, Cleave L forearm in the L thigh 0.08 (42), Death L forearm in the L calf,
R fingers in the R calf. court6 change: `local_bump` B_L_UpperArm Cast x+15 over 0.1-0.65 s (armscan 7.7 -> 0),
Running z+12 over 0-0.42 and x+15 over 0.35-0.8 (arm 6.1 -> 0, cleaver 8.8 -> 0 in propscan). Authored AttackMelee L
(pre_motionfix) is 32 mm in at 1.12 s; upper-arm bumps 20 deg and swivels +-30: 22-48 (no fix found yet).

Mraal solve with the court6 bumps (log `output/hesper_hive/V-C2/court/solve_mraal_c16.log`; old npz
`court/motion_fix_mraal.c11.npz`) -> **`court/hh_noble_c16.glb` = c15 + mraal**; gate LOD0
`output/hesper_hive/V-C2/court/c16_mraal.sum`: Cast arm row gone, Running arm row gone (its cleaver row 8.8 -> 3.1:
the L fingers at 0.54 s; `B_L_UpperArm` z+8 over 0.35-0.8 s added to the spec afterwards, propscan on c16 3.1 -> 0,
**not solved yet**). Mraal by clip, with ruling 12 (thumb web 3.93) and ruling 3 (pauldrons 37-60 mm) as exceptions:
Hit, Cast pass; Standing and Walking pass but for palm_thigh L 77-90 (the L hand rests on the thigh: a stance row) and
Walking's walking_knee_min 13-19 (gait style); Dead passes but for trunk_lean 127 (the corpse lies down; the gate's
`Mraal_*` posture row, 70 deg, shadows `*_Dead`: a config row for `Mraal_Dead`/`Mraal_Death` is due), arm_stretch
p99 2.0 (skin) and library rolls. Real faults left: AttackMelee (cleaver in the L upper arm 29.8 at 1.04 s, L arm 6.7,
L forearm/wrist roll steps 163/135 at 0.92 s from the PHI25 free arm; authored L arm 32 mm in at 1.12 s), AttackRanged
(L hand into the R hand 15.2 at 0.96 s, R arm 34.6 at 1.29 s, cleaver in the L forearm 20.5; L upper-arm bumps 20 deg
on c16: 10.5-23.6), Cleave (L forearm 54 mm in the L thigh from 0.08 s: upper-arm plateau bumps 20 deg 45-61; R 20.9;
cleaver in the L forearm 22.0; R roll steps 92/59 at 0.75 s), Death (L forearm in the L calf 29.8, R fingers in the
R calf 30.5, cleaver in the R foot 32.8 at 0.96 s, roll steps; base0 the same size), Running (3.1 above, fixed in the
spec). Mraal stays in `HOLD`.

Xith (ruling 13): `court_specs.py` 'xith' free arms now PHI25 (as Mraal); the rifle fist is v5 (POLMAP). Its thumb
row is the thumb web, like Mraal's: `scripts/thumb_open.py` (new: extra local rotations of the thumb root/second joint
+-40 deg on all three axes, scored like fist_shift plus the hand_stretch of the web) finds no rotation that changes
F0 7.15 (the deepest F0 samples are root skin following B_R_Hand), and `fist_shift.py ... "storm_rifle R" --mm 4
--step 1 --deg 0,5`: best 7.01. 7.15 is over ruling 12's 4.0, so the stock needs another seat in the hand (a
`grip_polish6` re-polish with the rifle's grip box moved along the stock, or the stock turned 10-20 deg in the fist).

Xith solve (PHI25 arms, v5 fist; log `output/hesper_hive/V-C2/court/solve_xith_c17.log`, about 30 min, the corpse
head_fix the slowest) -> `court/motion_fix_xith.npz`, **`court/hh_noble_c17.glb` = c16 + xith** (contains every group:
c5 -> ssekh -> elbow -> gk -> mraal(c16 spec, without the late Running z+8) -> xith). Gate LOD0
`output/hesper_hive/V-C2/court/c17_xith.sum`: 0/8. Where (`gwhere.py` on c17): **the rifle lies through the R upper
arm** in AttackRanged, Cast, ChargedShot, Dead, Flight and Hit (26.6-36.2 mm: the stock runs back along the arm from
the fist; the same seat that puts the thumb web 7.15 mm into the stock), through the L forearm in AttackMelee (32.6 at
0.75 s), into the L thigh at Death 0.0 (48.0); **the crest** (0.5 m spikes around the head, `fit_court.json` centre
[0, 1.47, 0.12]) goes 12-32 mm into the R wing root/arm and leading edge (Cast, ChargedShot, Dead, Death, Flight) and
the upper arms (AttackMelee L 27.3, AttackRanged R 31.8, Hit 22.7): the same conflict as the Gatekeeper's horns.
Arms: Cast R 33.8 / L 7.7 at 0.02 s, Dead R 38.5, Death L 42.7 / R 50.5 (from the first frames), AttackMelee L 8.5
(roll steps 73 at 0.62 s), ChargedShot L 8.6 / R 3.6. Xith stays in `HOLD`.

Pass table court6 (LOD0; exceptions = gsumb waivers, ruling 3 sunk mounts, ruling 5 kinds, ruling 12):

| Clip set | base0 | court5 | court6 |
|---|---|---|---|
| GK_* | 0/7 | c14: 1/7 with exceptions (horn rows; L arm 5.85) | **c15: 7/7 with the listed exceptions, no horns (C6-1); installed 19:44** |
| Mraal_* | 0/10 | 0/10 (c11) | c16: 0/10 raw; with ruling 12 and the stance/gait/corpse-posture rows: Hit, Cast, Standing, Walking, Dead (5/10); Running 3.1 (fix in the spec, unsolved); AttackMelee, AttackRanged, Cleave, Death real faults (above) |
| Xith_* | 0/8 | not started | c17: 0/8 (rifle through the R upper arm, crest into the wings/arms, thumb web 7.15, corpse arms) |

Open questions (court6): **C6-1. GK horns:** ruling 11's compact pair cannot clear (any horn rising more than about
3 cm above the skull crosses a membrane in AttackMelee, Cast and Hit; table above). Options, cheapest to undo first:
(a, taken) the Gatekeeper installed without horns; (b) horn nubs (about 0.1 m) that clear; (c) the 0.45 m pair
(`hv6/s45_r25_y142.glb`) with the wings held below head height in AttackMelee, Cast and Hit (beyond ruling 9's 15 deg;
a silhouette change in three clips); (d) list the compact pair's 9-17 mm horn rows as an exception (they show through
the membranes in the close-ups). **C6-2. Xith's crest** has the same conflict with the wing roots and upper arms
(12-32 mm): the same options apply (lead's call before more crest work); the rifle seat is a clip/grip fix (below).

Next (court6, resume here): (1) the lead's answers to C6-1/C6-2; (2) Mraal: re-solve with the spec as it is (Running
z+8 is in `court_specs.py`), then AttackMelee / AttackRanged / Cleave / Death: the L arm needs a rebuilt path, not
bumps: a free L arm with `clear_body`, `body_margin` 0.008, `body_rounds` 6 and `clear_prop: 'phase_cleaver'` (keeps
the L hand off the cleaver and the R hand), PHI25 kept where the twist flipped; Cleave/Death L forearm in the thigh/calf
from the first frames: a `copy` of the Dead L arm or a plateau bump starting before 0; the corpse posture rows: a
`Mraal_Dead`/`Mraal_Death` posture entry in `gates.json` (trunk 180, pelvis 0) as `*_Dead`; (3) Xith: re-seat the
rifle (stock off the R upper arm and the thumb web): `web_relax.py` with `turn_x` on 'storm_rifle R' or a
`grip_polish6` re-polish with the stock turned 10-20 deg out from the arm in the fist, then re-solve and gate; corpse
arms (Dead R, Death L/R from the first frames) like Mraal's. Every hh_noble.glb build applies c5 -> ssekh -> elbow ->
gk -> mraal -> xith (c15 installed; c16/c17 are not).

## V-C2b-court7 (2026-11-26 20:30-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court7")

Lead rulings 14 (GK horns option (c): the 0.45 m pair swept back and up, wings held below head height in AttackMelee,
Cast and Hit with smooth low-passed edits that keep the half-spread cloak; horns back in his binding; reinstall from
c15 + the new edits), 15 (Xith's crest compact and vertical first; lower the wings in the crossing clips only if it
still crosses; Flight keeps its high spread wings; a crown of spikes stays visible from the side) and 16 (Mraal and
Xith per the court6 NEXT list).

New tools (scratch `output/hesper_hive/V-C2/court/tools/`): `wingdrop.py` (wingscan with chest-axis bumps as
motion_fix_court `bone_bump` plus plateau ramps, `~<bone>:<f>:...` damps a bone toward the clip's first frame,
`DETAIL=1` per-frame contacts), `crestopt.py` (hornopt for any clip set: `CLIPS=`, `BUMPS='<clip>|<item>;...'` in the
wingdrop syntax), `hornhit.py` (which skin a horn enters: bone weights and head-frame position), `horn_closeup.py`
`HORN_DROP=` (the same chest-axis bumps). Project: `scripts/motion_fix_court.py` `bone_bump` takes an optional 6th
item (plateau ramp, s) and a new `damp` key `{clip: [[bone, f, t0, t1, ramp]]}` (local rotation eased toward the
clip's first frame by f).

**GK horns (ruling 14): installed 21:00 with c19 (7/7 with the listed exceptions); the fit that clears sits 3-4 cm
off the skull (C7-1).** c19 = c10 + gk with the Cast R root fold below (solve log
`output/hesper_hive/V-C2/court/solve_gk_c19.log`, npz backups `court/motion_fix_gk.c15.npz`, `.c18.npz`); gate LOD0
`output/hesper_hive/V-C2/court/c19_gk.sum`: no horn row in any clip; the rest as c15 (gorget 48-73 mm at its neck
mount, ruling 3; Cast arm_stretch p99 2.03, ruling 5's kind; library rolls AttackMelee R forearm 94.9 / wrist 57.8 /
upper arm 68.2, AttackRanged L upper arm 84.9, Cast L upper arm 113). **Installed 2026-11-26 21:00**
(`output/hesper_hive/V-C2/court/install5.sh`, `.log`): `export/hh_noble.glb` = c19 (old = c15 in
`work/before_court7/hh_noble.glb`; winding 0), kc_apply build + install, `hh_gk_horns.glb` (y145/z10 fit, winding 0,
rampcheck 0) with install_model.py, the horns back in `scripts/make_binding.py`, stand-ins, build.py (0 tables
changed), windowed minimized isolated loads of hh_d11.blv: 0 'load failed', 51/51 actors textured (the queued and
the foreground copy of install5.sh both ran, at the same time; both builds identical, both loads clean; game logs
`/tmp/openyamm-desktop-vc2b_court7_hh_d11_*`, copied to `load6_hh_d11/`). Trace sheets at 48 fps with halberd,
gorget and horns: `review/court7_trace/trace_GK_<AttackMelee|Cast|Hit>_side.png`. Fit study below. Fits
`output/hesper_hive/V-C2/court/hv7/` (`spec.json`, `spec2.json`, `spec3.json`: size 0.45, rotate [25, 0, 0], centre
y 1.42-1.49, z 0.06-0.14; `tools/horngeo.py` root gap to the skull: y142/z06 3 mm, y142/z08 13, y143/z08 15, y142/z10
25, y145/z10 38, y149/z14 69). The contacts are the wing-root membrane skin (weights 50-70 % B_Spine2, the rest
B_Wing_*_Arm/Lead/Finger, `tools/hornhit.py`) and the R wing fingers; local wing bumps alone cannot move the
Spine2-weighted skin, so the wings turn down about the chest's forward axis (Spine2 x, root 30 + arm 20 deg, plateau
over the clip) and the head snap is damped. Grids (`hv7/opt_*.txt`, `combo*_*.txt`, `lowfit*.txt`, crestopt at
12-24 Hz on c15/c18):

| Fit (root gap) | edits | AM | AR | Cast | Dead | Death | Flight | Hit |
|---|---|---|---|---|---|---|---|---|
| y142/z06 (3 mm, ruling 14's candidate) | none (c15) | 14.1 | 9.1 | 14.3 | 0 | 4.6 | 0 | 11.6 |
| y145/z10 (38 mm) | none | 14.5 | 0 | 11.6 | 0 | 0 | 0 | 7.8 |
| y145/z10 | c18 (AM/Cast/Hit drops + damps), **gate LOD0** | 0 | 0 | 13.7 | 0 | 0 | 0 | 0 |
| y145/z10 | c18 + Cast R root fold (spec, unsolved; 24 Hz scan) | 0.8 | 0 | 2.3 | 0 | 0 | 0 | 0 |
| y143/z08 (15 mm) | c18 + Cast fold | 4.1 | 7.6 | 2.0 | 0 | 4.8 | 0 | 0 |
| y143/z08 | + AR head damp 0.8; Death drop + root fold 25 + neck 8 deg over 0.25-0.6 s (48 Hz scans) | 2-4 | 0 | ~2 | 0 | 0.7 | 0 | 0 |

The fit that clears (y145/z10, 4 cm forward and 3 cm up of the seated pair) floats 3-4 cm off the skull: visible in
`output/hesper_hive/V-C2/court/hv7/z10_rest_zoom.png` (Flight 0.0 and AttackMelee 0.83, 0.5 m span) and
`review/court7_trace/gk_horns_c18_closeups.png`; not installed for that reason. The seated pair (13-15 mm) needs
AttackRanged and Death edits too and still leaves 2-4 mm wing-root contacts through AttackMelee 0.4-1.3 s.

Earlier step, c18 (`court/hh_noble_c18.glb` = c10 + gk, solve log `output/hesper_hive/V-C2/court/solve_gk_c18.log`, old npz
`court/motion_fix_gk.c15.npz`, old spec `court/motion_fix_court_gk.c15.json`): the ruling-14 edits in
`scripts/court_specs.py` 'gk' (`bone_bump` wing drops in AttackMelee, Cast, Hit; `damp` neck/head AttackMelee 0.7 over
0.4-1.3 s, Hit 0.8 plateau). Gate LOD0 with the y145/z10 horns `output/hesper_hive/V-C2/court/c18_gk.sum`: the horn
rows gone in six clips, Cast 13.7 (R wing finger3 at 0.50 s; the spec now adds the R root fold, not solved); every
other row as c15 (gorget ruling 3, Cast arm_stretch, library rolls). `scripts/fit_court.json` hh_gk_horns and
`export/hh_gk_horns.glb` = the y145/z10 fit (old h12 in `work/before_court7/`); c19 adds the Cast R root
fold and is the installed build.

Xith (ruling 15, findings so far; nothing built): the installed crest (`fit_court.json` size 0.5, centre
[0, 1.47, 0.12]) is a 0.4 m halo ring around the brow with back-swept spikes (close-ups
`output/hesper_hive/V-C2/court/xc7/crest_installed.png`); the wing roots and upper arms cross the ring itself, not
only the spikes. Uniformly smaller fits (size 0.3/0.36, rotate x -40..40, `xc7/spec.json`, crestopt grids
`xc7/opt_c30_r*.txt`) put the ring into the skull and Xith's own head horns (19-35 mm in every clip, Flight included,
`tools/hornhit.py`: 93 % B_Head skin): a compact crest needs the ring raised onto the skull top (grid
`xc7/crest_grid2.sh`, dz +2..+8 cm) or a smaller ring part (geometry, not a fit). Rifle seat (`tools/propscan.py` on
c17, a whole-clip B_R_Hand local z+ wrist turn): 35 deg clears Flight (23.2 -> 0) and AttackRanged (26.5 -> 1.7),
50 deg Hit (31.0 -> 0) and AttackMelee (32.6 -> 4.6); Cast (31.5), ChargedShot (29.5), Dead (27.1) and Death (48.0)
do not improve (35/50 deg: 31.9-42.4 / 26.9-28.4 / 24-49 / 40-46): those need the arm path, not the wrist.

Mraal (findings so far; nothing built): Cleave's L forearm is 54 mm in the pelvis/thighs from the first frame
(`tools/armwhere.py`: B_L_ForearmTwist in B_Pelvis/L_Thigh/R_Thigh: it crosses in front of the hips), plateau
upper-arm and forearm turns of 30 deg from before t=0 (`armscan.py` windows -0.5..0.6 s): 48-62, none clears; the
free-arm `clear_body` rounds do not converge there (solve log: 57.7, 51.5, 50.7, 60.2 mm). `gates.json` posture
rows `Mraal_Dead`/`Mraal_Death` added (pelvis 0-1.2 m, trunk 180; the gate looks the clip name up exactly, then `*`).


Pass table court7 (LOD0; exceptions = gsumb waivers, ruling 3 sunk mounts, ruling 5 kinds, ruling 12):

| Clip set | court6 | court7 |
|---|---|---|
| GK_* | c15: 7/7 with exceptions, no horns (installed 19:44) | **c19 with the 0.45 m horns: 7/7 with the same listed exceptions; installed 21:00** (c18: Cast horns 13.7) |
| Mraal_* | c16: 5/10 with exceptions | unchanged (c16); `gates.json` posture rows for Mraal_Dead/Death |
| Xith_* | c17: 0/8 | unchanged (c17); crest and rifle findings above |

Open questions (court7): **C7-1. GK horns sit 3-4 cm off the skull** (the only 0.45 m fit that clears with the
three-clip edits; `hv7/z10_rest_zoom.png`). Options, cheapest to undo first: (a, taken) installed as is (c19 + the
y145/z10 fit); (b) the seated y143/z08
fit with head/wing edits in five clips (AM, AR, Cast, Death, Hit; AM still 2-4 mm); (c) close the y145/z10 gap in
the part (a horn-base plate or the part's base extended down to the skull, a geometry edit of `gk_horns`) and keep
c19's three-clip edits; (d) hornless again (drop the tuple in `make_binding.py`, reinstall c15). **C7-2. Xith's crest:** the halo ring (not only the spikes)
crosses the wing roots and arms; a compact ring cuts into the skull and Xith's own head horns. Options: raised compact
fits do not help either (`xc7/opt2_c30_r0.txt`, `opt2_c30_r20.txt`: size 0.24-0.36, spikes upright, centre raised
2-8 cm: 7-20 mm in every clip but Flight, which reaches 0). Options: (a) a smaller ring part (geometry: a crown that
sits on the skull, between Xith's own head horns); (b) the ruling's wing lowering, needed in all seven non-Flight
clips for the current ring; (c) Xith without the crest until (a).

Next (court7): (1) the lead's answers to C7-1/C7-2; (2) Xith rifle: per-clip whole-clip B_R_Hand z+
turns (35 deg Flight/AttackRanged, 50 deg Hit/AttackMelee) in the xith spec, then the arm path for Cast, ChargedShot,
Dead, Death; thumb web 7.15 (ruling 12's kind if <= 4.0 after the re-seat); (3) Mraal per the court6 list (Cleave
L arm from frame 0 is not reachable by bumps: a copied or rebuilt L arm). Every hh_noble.glb build applies c5 ->
ssekh -> elbow -> gk -> mraal -> xith (installed: c19 = c10 + gk; Mraal from c19 + mraal).

## V-C2b-court8 (2026-11-26 21:10-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court8")

Lead rulings 17 (GK horns 3-4 cm off the skull: kept, an open item for the orchestrator), 18 (Xith's crest kept; his
wings lowered in the seven non-Flight clips, Flight keeps the high spread wings) and 19 (Xith's rifle, then Mraal;
base c19). Scratch `output/hesper_hive/V-C2/court/xc8/` (scans) and new tools in `court/tools/`: `wingshift.py`
(wingdrop plus world shifts of a bone along a chest axis), `crestcut.py` (crestopt frames; the crest with its points
more than CUT m behind the head removed), `rifle_seat.py` (turns of a rigid prop in its polished fist about the grip
origin: palm/thumb pen at the reference pose and the prop's depth in the body over every clip), `posefrom_scan.py`
(a free arm's local rotations from another clip's pose over the whole clip, optional `BUMP`; arm depth and the
`PROP`'s depth in the limb). Project: `scripts/motion_fix_court.py` gained `pose_from` ({clip: [[source clip, time,
[bones], t0, t1, ramp]]}).

**C8-1. Ruling 18 cannot clear the installed crest, Flight included.** The c17 gate already has the crest 18.7 mm in
Xith_Flight, and every clip's contact is the same: the 0.43 m ring passes through the inner edge of both wing-root
membranes behind the head (`tools/hornhit.py`: B_Wing_*_Root/Arm/Finger3 skin), a crossing, not a graze, so the depth
is the ring's own thickness (13-19 mm) wherever the wings are. Scans on c17 (crestopt/wingdrop/wingshift, 12 Hz,
`xc8/drop1.sh`, `wd1.txt`, `ws1.txt`, `grid1.txt`): GK-style wing drops in the seven clips (root 30/arm 20 and 40/25
deg about the chest's forward axis): AttackMelee 17.8, AttackRanged 31.8, Cast 11.0-11.1, ChargedShot 10.6-11.3, Dead
9.7-11.4, Death 12.4-17.2, Hit 20.0 (base 17.8/31.8/13.4/12.3/11.9/15.5/20.0; AM, AR and Hit are the free upper arms
beside the head); R root turns of +-15/30 deg about each chest axis, 30 mm root shifts along each chest axis, a full
head damp: Flight 14.9-18.7, Cast 13.4-17.3. Fit moves (scale 0.85-1.0, lift +-12, dy +-3 cm, dz 0-2.5 cm): best sum
79 (every clip 8.6-14.3). What does clear: **the ring without its back arc** (`xc8/cut1.txt`, `crestcut.py`, no
clip edits): cut at the head's centre (64 % of the part kept, span 0.39 m, the side and front spikes stay):
AttackRanged, Cast, ChargedShot, Flight 0; AttackMelee 6.4, Dead 11.9, Death 15.5, Hit 13.5 (the arms and the R wing
in those four, where ruling 18's lowering applies). Options in "Open questions (court8)".

**Xith rifle (ruling 19), findings; nothing built.** `xc8/seat1.txt` (`rifle_seat.py` on c17, 125 turns of the rifle in
the fist, +-30 deg about each prop axis): the best seat (x +30, z -30) still leaves 20-27 mm in AttackMelee (L
forearm), Cast, ChargedShot and Death (sum 115 vs 240 as built) and makes the fist worse (palm 3.0, thumb 8.9,
fingers 12-13 before a re-polish); the stock is about 1.1 m corner to corner and lies along the R upper arm whenever
the elbow bends. Thumb web: `fist_shift.py web_relax_court_v5.json "storm_rifle R" --mm 12 --step 3 --deg 0,10`:
no rigid move of the fist below 7.15 (best alternatives 7.5-8.0); with ruling 12's limit (4.0) it is a real row.
Arms (`tools/armwhere.py` on c17): Cast R fingers 33 mm in the R thigh and L fingers 8 mm in the L calf at 0.02 s,
Dead R fingers 38.5 in the R thigh, Death L hand 42 in the L calf and R forearm 50 in the R thigh, ChargedShot L
fingers 6.4 in the L calf, AttackMelee L forearm 8.2 in the chest: the hanging hands reach the folded legs.

**Mraal (ruling 19).** The free L arm is rebuilt from a clear library pose (`pose_from`, scans `xc8/pf1-pf4.txt`
with `tools/posefrom_scan.py` on c16): Cleave from Mraal_Running 0.2 s over the whole clip (L arm 54.4 -> 0, the
cleaver in the L forearm gone), AttackRanged from Mraal_Walking 0.2 s (L hand in the R hand 15.2 -> 0, cleaver 20.5
-> 0), AttackMelee from Walking 0.2 s from the first frame plus the upper arm back (local y). Then per-clip wrist turns
(the blade, which follows the R hand) and upper-arm turns from `armscan.py`/`propscan.py` scans on each build
(`xc8/m2-m8.txt`), every value with its reason in `scripts/court_specs.py` 'mraal'. `gates.json`: posture row
`Mraal_Cleave` (pelvis 0.4-1.2, trunk 70: the gate looks clip names up exactly, so `Mraal_*` never applied; the
authored chop bends 61.6 deg, base0 the same). Builds (`court/hh_noble_c2N.glb` = c19 + mraal, solve logs
`output/hesper_hive/V-C2/court/solve_mraal_c2N.log`, npz backups `court/motion_fix_mraal.c2N.npz`, gates
`court/c2N_mraal.sum`):

| Build | Real rows left (LOD0; exceptions: ruling 12 thumb web 3.93, ruling 3 pauldrons 37-60, arm_stretch 2.0, library rolls, stance/gait) |
|---|---|
| c16 (court6) | AttackMelee (cleaver 29.8, L arm 6.7), AttackRanged (L 15.2, R 34.6, cleaver 20.5), Cleave (L 54.4, R 20.9, cleaver 22.0, trunk 61.6), Death (L 29.8, R 30.5, cleaver 32.8), Running (cleaver 3.1) |
| c20 (L arms from library poses) | AttackMelee (L 17.0, cleaver 10.6), AttackRanged (R 6.2), Cleave (R 13.8, cleaver 10.9), Death (unchanged), Running (cleaver 8.4) |
| c21 (+ wrist/arm turns, Death) | AttackMelee (L 17.0 at 0.08 s in the ramp, cleaver 9.0), Cleave (R 6.2, cleaver 4.5), Death (L 2.3, R 2.9), Running (L 8.4) |
| c22 (+ blade turns) | AttackMelee (L 7.2), Cleave (cleaver 4.4 in the pelvis at 0.71 s), Death (L 13.9), Running (cleaver 3.1 at 0.33 s) |
| c23 (+ R wrist windows, Death L margin 8 mm) | AttackMelee (L 3.1 at 1.58 s), Cleave (cleaver 3.3 in the L fingers at 1.15 s), Death (L thumb 3.5 in the pelvis at 0.98 s) |
| **c24** (+ AM L x+8 to the end, Cleave L z+10, Death L hand z+20 and margin 12 mm) | **none: 10/10 with the listed exceptions** |

**Mraal c24 gate (LOD0, `output/hesper_hive/V-C2/court/c24_mraal.sum`): 10/10 with the listed exceptions only**:
cleaver thumb web 3.93 in every clip (ruling 12), pauldrons 37-60 mm at their clavicle mounts (ruling 3), Dead
arm_stretch p99 2.0 (skin weights, ruling 5's kind), library rolls/wrist flexion (AttackRanged R wrist 64 / upper arm
81, Cleave R forearm step 39 / wrist 77-52 / upper arm 74, Dead upper arms 111/84, Death L wrist 74 / upper arm 96, R
wrist 48), stance/gait rows (Standing/Walking palm_thigh L 77-90, Walking knee 13-19). No arm, prop, grip-gap, head,
floor or posture row. Trace sheets with the cleaver (red) and pauldrons (green/blue): `review/court8_trace/
mraal_<AttackMelee|AttackRanged|Cleave|Death>_c24.png` (eight frames each, side and front; the L arm hangs clear in
Cleave and AttackRanged, the blade passes in front in the chop, the fall ends lying with the cleaver beside him).
Gesture changes (all smooth, eased): the L arm no longer swings with the library chop in Cleave/AttackRanged/
AttackMelee (held as Running/Walking poses), the R wrist turns 15-30 deg in the blade windows.

**Installed 2026-11-26 22:57** (`output/hesper_hive/V-C2/court/install6.sh`, `.log`): `export/hh_noble.glb` =
`court/hh_noble_c24.glb` (= c19 + mraal; old = c19 in `work/before_court8/hh_noble.glb`; winding 0), kc_apply build +
install, `hh_mraal_pauldron_l/r.glb` with install_model.py (winding 0), Lord Mraal out of `HOLD` in
`scripts/make_binding.py` (binding.yml 6 rows), stand-ins make_binding, build.py (1 table changed, no warnings),
rampcheck 0 (hh_noble 133 materials, pauldrons 2 each), windowed minimized isolated load of hh_d12.blv: 0 'load
failed', 45/45 actors textured (`output/hesper_hive/V-C2/court/load7_hh_d12/game.log`). The cleaver was already in the
root (lead's weapons install). Builds from here apply c5 -> ssekh -> elbow -> gk -> mraal (c24) -> xith.

Pass table court8 (LOD0; exceptions = gsumb waivers, ruling 3 sunk mounts, ruling 5 kinds, ruling 12):

| Clip set | court7 | court8 |
|---|---|---|
| GK_* | c19 7/7 with exceptions, horns 3-4 cm off the skull (installed 21:00) | unchanged (ruling 17: kept, open item for the orchestrator) |
| Mraal_* | c16: 5/10 with exceptions | **c24: 10/10 with the listed exceptions; installed 22:57** |
| Xith_* | c17: 0/8 | unchanged (c17): crest crossing (C8-1), rifle through the R upper arm, thumb web 7.15, hands in the legs |

Open questions (court8): **C8-1. Xith's crest vs ruling 18.** The installed ring crosses both wing-root membranes in
every clip, Flight included (17.3-18.7 mm as built); wing lowering, root folds and shifts do not change it (above).
Options, cheapest to undo first: (a) Xith stays in HOLD with the crest as is until the lead rules (taken: nothing
changed); (b) the crest without its back arc (cut at the head's centre, 64 % kept: clears Flight, Cast, ChargedShot,
AttackRanged with no clip edit; AttackMelee 6.4, Dead 11.9, Death 15.5, Hit 13.5 left for ruling 18's wing lowering
and the free arms) - a geometry edit of `xi_crest` (its 8 band/spike sectors from `prep_uv.py`); (c) Xith without
the crest (drop the tuple in `make_binding.py`); (d) a smaller ring part (C7-2 (a)). **C8-2. Xith's rifle seat:**
turning the rifle in the fist does not clear the body (above) and the thumb web stays 7.15 under any rigid move:
the rifle fist needs a new grip solve (`grip_polish6` with the hand further down the grip, or a thumb laid along
the stock), then per-clip wrist turns (court7: 35 deg Flight/AttackRanged, 50 deg Hit/AttackMelee) and arm paths
in Cast, ChargedShot, Dead, Death (the hands into the folded legs: `pose_from` as Mraal's, sources from Flight).

Next (court8): (1) the lead's answer to C8-1; (2) Xith: a new rifle fist (C8-2), then `pose_from` /
wrist turns per clip on the xith spec (`court_specs.py` 'xith'), solve on top of c24 (`motion_fix_court.py apply
court/hh_noble_c24.glb ...`), gate the eight Xith clips, install with the crest per the ruling. Every hh_noble.glb
build applies c5 -> ssekh -> elbow -> gk -> mraal (c24 spec) -> xith.


## V-C2b-court9 (2026-11-26 23:10-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court9") - resume here

Lead rulings 20 (C8-1: Xith's crest with the ring's back arc cut behind the head centre, the 64 % front crown; show
the side silhouette before/after; then ruling 18's wing lowering and arm fixes for AttackMelee, Dead, Death, Hit) and 21
(C8-2: a new rifle grip solve, then per-clip wrist turns and arm paths for Cast, ChargedShot, Dead, Death; base c24;
build order c5 -> ssekh -> elbow -> gk -> mraal -> xith; install as soon as he passes). Scratch
`output/hesper_hive/V-C2/court/xc9/`.

**Crest (ruling 20):** `scripts/crest_backcut.py` (new) drops every triangle of every LOD with a corner behind the head
centre (rest pose, as `crestcut.py` measured it), index accessors shortened in place: LOD0 2500 -> 1557 triangles
(62 %), LOD1 1250 -> 773, LOD2 624 -> 385, LOD3 300 -> 182. Old export `work/before_court9/hh_xith_crest.glb`; cut
copy `court/hh_xith_crest_cut0.glb`. Side silhouette before/after (Flight 0.0, binding scale 147, yaw 0/90/45/180):
`review/court9_xith_crest_silhouette.png` (spec `work/sil_xith_crest.json`): the long back-swept spikes are gone, an
upright crown of spikes stays above the brow from the front, side and 45 deg.

**Rifle seat (ruling 21):** `output/hesper_hive/V-C2/court/tools/seat2.py` (new: as `rifle_seat.py`, turns in the
rifle's barrel frame at the hand, e1 barrel / e2 grip-perpendicular / e3 lateral, a slide along the thumbhole strut,
and the body depth split into the holding arm (R clavicle/upper arm/forearm: the seat's own fault) and the rest (wrist
turns / arm paths)), scans `xc9/s1.txt`, `s2.txt` on c17 (12 Hz): as built own-arm 21-30 mm in every clip (sum 202);
**pitch +20 / yaw -20 deg: own-arm sum 11.9** (Cast 6.2, ChargedShot 5.7, the rest 0), the rest AttackRanged 0,
Flight 0, Hit 8.2, ChargedShot 4.6, Cast 24.7, Dead 17.4, Death 48.1, AttackMelee 61.2 (arm paths). Sliding the hand
along the strut (4-8 cm) made every variant worse. Re-polish from that seat: spec `grip_polish_court_v7.json`
(grip_polish6 with the turned hand-in-prop start) -> `work/grip_polish_court_v7a.json`, then `web_relax_court_v7.json`
-> `work/grip_polish_court_v7.json`: **failed** (palm and thumb web 9.8 mm in the comb bar behind the grip: the turned
grip no longer lies in the palm channel; turns about the grip axis itself, `xc9/s3.txt`, keep neither the palm nor the
own-arm clearance). Where the v5/v7 palm and thumb go in (scratchpad scan): the comb bar 5 cm behind the grip point,
on the rifle's mid plane. **v8 (taken):** the v7 hand moved (-3, +3, +2.5) cm in the barrel frame before the re-polish
(`grip_polish_court_v8.json` -> `work/grip_polish_court_v8a.json`, `web_relax_court_v8.json` ->
`work/grip_polish_court_v8.json`; `xc9/pol8.txt`): palm 1.44, thumb 0.14, fingers <= 1.44 mm in, gaps <= 1.95 mm,
web stretch 3.54 (v5: thumb web 7.15). Scan proxy without a solve: `court/tools/proxy_seat.py` (new: c17's Xith
clips with Grip_R re-seated old X -> new X and the new fingers; checked to 1e-7 against hand X^-1) ->
`xc9/p8.glb`; `seat2.py` on it (`xc9/p8.txt`, 24 Hz): **own-arm 0 in every clip**; rifle in the rest of the body
(`tools/propwhere.py`, new; `xc9/w8.txt`): AttackMelee 46 at 0.58 s (spine, the swing), AttackRanged 14 at 0.0 (R
foot), Cast 22 (the L hand on the rifle 0.17-1.33 s), ChargedShot 2 (L finger), Dead 18 (L forearm), Death 44 at 0.0
(L thigh) then 18 (L forearm); Flight, Hit 0. The barrel points 20-25 deg lower than the v5 seat in Flight/Hit, aims as
before in AttackRanged and level in ChargedShot (scratchpad comparison sheet).

`crest_backcut.py` now also compacts each primitive (the gate and the scans read every POSITION, so the cut
triangles' vertices go too): LOD0 vertices 1819 -> 1147, LOD1 1035 -> 655, LOD2 589 -> 371, LOD3 338 -> 212.
New scan tool `court/tools/clipscan.py` (L arm, R arm, rifle and crest depth per variant: local bumps, chest-axis
bumps, damps, pose_from).

Clip edits (ruling 18 for the crest, 21 for the rifle), scanned on the v8 proxy with `clipscan.py` (`xc9/cr2.txt`,
`ar1.txt`, `rd2.txt`-`rd6.txt`; AttackMelee at 24 Hz, its chop is fast: 12 Hz showed 46 mm where 24 Hz shows 65),
written into `scripts/court_specs.py` 'xith' with their reasons:

| Clip | fault on p8 (crest cut) | edit | scan after |
|---|---|---|---|
| AttackMelee | rifle 65 through the chest at 0.54 s (the overhead chop), L arm 4.7, crest 9.1 (Spine2 wing-root skin) | after the free arm: L upper arm y+30 (0.3-0.9 s); R upper arm x-30, wrist y+30, forearm y-30 / z+30, clavicle z+20 (0.25-1.0 s); head/neck damp 0.7 (0.1-1.2 s) | all 0 (24 Hz) |
| AttackRanged | rifle 13.8 in the R foot at 0.0 s | R upper arm y+20 over the first 0.35 s (after the free arm) | 0 |
| Cast | the L hand on the rifle 22, R 3.6, L 6.6 | R upper arm y+30, L upper arm z+30, whole clip (after the free arm) | 0 |
| ChargedShot | L arm 5.7, rifle 2.0 (L finger) | L upper arm z+30, whole clip | 0 |
| Dead | R fingers 50 in the R thigh, rifle 18 in the L forearm, crest 11.9 | wings 30/20 deg about the chest's forward axis, away from the head (ruling 18's lowering, for the lying corpse the other sign); L upper arm z+30; R upper arm y+40, x-15 (whole clip) | 0 |
| Death | L 40, R 47, rifle 44 at 0.0 s, crest 15.5 | the same as Dead (so Death ends in Dead's pose) | 0 |
| Hit | crest 13.5 (L wing leading edge) | head/neck damp 0.8 (as the GK's Hit) | 0 |
| Flight | none | none (keeps the high spread wings, H-73) | 0 |

`scripts/motion_fix_court.py` gained `local_bump_after` (a local bump applied after the free-arm rebuild: the rebuild
re-derives the elbow from the authored hand, so arm bumps scanned on a solved build only reproduce on top of it).
`export/hh_xith_crest.glb` = the cut (`court/hh_xith_crest_cut0.glb`; old in `work/before_court9/`); old xith spec and
npz `work/motion_fix_court_xith.c17.json`, `work/motion_fix_xith.c17.npz`. Solve + gate: `court/chain22.sh` (log
`output/hesper_hive/V-C2/court/solve_xith_c25.log`) -> `court/hh_noble_c25.glb` = c24 + xith, gate `c25_xith.sum`.

**c25 gate (LOD0, `output/hesper_hive/V-C2/court/c25_xith.sum`): 3/8 pass outright (Cast, ChargedShot, Flight),
AttackRanged and Hit only library rolls (L wrist 70 / roll 58 / upper arm 84; Hit L upper arm 88: the authored values,
as c17).** Every rifle row, the thumb web and the grip rows are gone. Left: AttackMelee L arm 5.2 at 0.60 s (the free
L arm swings up beside the head; scans at 48 Hz on c25, `xc9/rd10.txt`: no bump clears it), crest 2.3 (against that L
arm), R elbow plane 22.1 (from the chop's forearm bumps); Dead crest 5.4, Death 12.5 (the corpse head_fix re-pitched
the neck after the wing turns). Fixes (`xc9/rd8`-`rd12`, `cf1`, `cf2`; `court/tools/crestfit.py`, new: coordinate
descent over wing/head/finger turns minimising the crest depth on several clips, every crest vertex):
AttackMelee's L arm held in Flight's pose at 0.0 s over the clip (`pose_from`; L 0, crest 0, rifle 0 at 48 Hz);
`scripts/elbow_plane_fix.py` on AttackMelee R after the solve (22.1 -> 3.1, the upper arm rolls up to 30 deg, joints
and the rifle stay); the corpses without head_fix, wings L 37/20, R 60/20 deg about the chest's forward axis, L root
15 deg about its up axis, L wing Finger3 15 deg, head turned 22 deg (crest 0 in both at 6 Hz). Build
`court/chain23.sh`: c26a = c24 + xith, c26 = c26a + `court/motion_fix_xith_elbow.npz`; gate `c26_xith.sum`. Every
later hh_noble.glb build applies c5 -> ssekh -> elbow -> gk -> mraal -> xith -> xith_elbow.

**c26 gate** (`c26_xith.sum`): AttackMelee's L arm, crest and elbow-plane rows gone, but the R upper-arm roll 157 /
wrist roll 58 (the roll-type chop turns plus elbow_plane_fix) and the corpses' head_penetration 14.6 / 14.8 (limit 10:
the head turn without head_fix). Fixes: `court/tools/clipscan.py` gained the gate's head_penetration (HEAD=1, as
motion_fix_court's GateHead; matches the gate exactly: c25 Dead 3.5, c26 14.6); `crestfit.py` keeps it <= 9 mm
(`xc9/fit3.txt`): corpse wings L root 52 / arm 20, R root 45 / arm 5 deg (chest forward axis), L root 15 deg (chest up
axis), L wing Finger3 30 deg, head 22 deg (local -z), neck 15 deg (local -x); new `court/tools/armfit.py`
(coordinate descent on flexion-type arm axes only, rifle + R arm depth): AttackMelee R upper arm z+25 (out), clavicle
z+20, wrist x-40 over 0.25-1.0 s (rifle 0, R arm 0 at 24 Hz), replacing the roll-type turns (elbow_plane_fix then a
no-op, kept in the chain). Build `court/chain24.sh` -> **`court/hh_noble_c27.glb` = c24 + xith (+ the no-op
xith_elbow)**, solve log `output/hesper_hive/V-C2/court/solve_xith_c27.log`.

**c27 gate (LOD0, `output/hesper_hive/V-C2/court/c27_xith.sum`): 5/8 pass outright, 8/8 with the listed exceptions**
(library rolls / wrist flexion, as every installed descriptor): AttackMelee R wrist flexion 82.1 and R upper-arm roll
98.6 (the authored chop had 117 / 75.5: the chop's abduction edit moves the roll measure by 23 deg, within the
78-111 deg already accepted on Ssekh, Mraal and the GK), AttackRanged L wrist 70.1 / wrist roll 58.1 / upper arm 84
(authored, unchanged since c17), Hit L upper arm 88.4 (authored). No grip (thumb web gone: v8 fist palm 1.44, digits
<= 1.44 mm), arm, rifle, crest, head, floor or posture row. Trace sheets at 48 fps sampling with the rifle (red) and
crest (blue), eight frames per clip, side and front: `review/court9_trace/xith_<clip>_c27.png` (`xc9/trace.sh`). In
AttackMelee the chop now sweeps out to his right instead of down through the chest; the corpses lie with the wings
spread a little higher and the head turned; Flight keeps the high spread wings and the crown reads above the brow.

**Installed 2026-11-27 01:59-02:00** (`output/hesper_hive/V-C2/court/install7.sh c27`, `install7.log`):
`export/hh_noble.glb` = `court/hh_noble_c27.glb` (old = c24 in `work/before_court9/hh_noble.glb`), winding 0 (body,
crest, rifle), kc_apply build + install, `hh_xith_crest.glb` (the back-arc cut) and `hh_xith_rifle.glb` (unchanged,
skipped by the cook) with install_model.py, Lord Xith out of `HOLD` in `scripts/make_binding.py` (binding.yml 7 rows),
stand-ins make_binding (31), build.py (1 table changed, no warnings), rampcheck 0 (hh_noble 133 materials, crest 2,
rifle 28), windowed minimized isolated load of hh_d12.blv: 0 'load failed', 45/45 actors textured
(`output/hesper_hive/V-C2/court/load8_hh_d12/game.log`). The muzzle socket `Muzzle_Xith` is a child of Grip_R, so it
follows the re-seated rifle.

Pass table court9 (LOD0; exceptions = gsumb waivers, ruling 3 sunk mounts, ruling 5 kinds, ruling 12):

| Clip set | court8 | court9 |
|---|---|---|
| Xith_* | c17: 0/8 (crest crossing, rifle through the R upper arm, thumb web 7.15, hands in the legs) | **c27: 5/8 outright, 8/8 with the listed library-roll exceptions; installed 02:00** |

Open questions (court9): **C9-1. The rifle points 20-25 deg lower in Flight/Hit** (the v8 seat; it aims as before in
AttackRanged and level in ChargedShot). Option taken: kept (cheapest; the seat is one polish key in
`court_specs.py` POLMAP; v5 is still there). **C9-2. AttackMelee's chop sweeps out to his right** instead of down
through the chest (the only clear path for a 1 m rifle with the flexion-type edits), and his free L arm holds Flight's
pose through the attack (as Mraal's). **C9-3. AttackMelee R upper-arm roll 98.6** is partly the edit (authored 75.5),
listed with the library rolls. **C9-4. The corpse wings and head** (Dead/Death) are turned by a fitted set (L wing
52/20, R 45/5, head 22, neck 15 deg) so the crest clears the membranes with the head inside the gate.

Next (court9): nothing open for Lord Xith; the trace sheets are point views, not the HTML review viewer: a viewer
pass at 48 fps and an in-game look at the six bosses (rows 10184-10189) remain for the lead/orchestrator.

## Lease (kept claimed for the next agent)

Identity `hesper:hh_nobles`, owner `V-C2-noble`, token `0861d85506dd44d6975abea92443474e` (also `work/LEASE.txt`; `work/claim.json`).

## Log

- 2026-11-25: project, leases, body/head carry-over, plate layout and paint (10), part masters, Smart Topology for 9
  parts (45), clip edits, LOD repair, kc_apply, Noble A-C installed and bound; parts queue (`scripts/master_queue.sh`).
- 2026-11-25 21:55: gk_horns painted (gate: atlas 69.1 %, stretch 1.12, spread 1.21, fragments 0.0) and fitted
  (`fit_court.json`: rotate 180 so they sweep back, centre [0, 1.38, 0.06], size 0.78; `export/hh_gk_horns.glb`,
  `review/silhouette_gatekeeper_horns.png`); not installed until the halberd and gorget exist. Stopped at the
  context limit with the queue running (Next above).
- 2026-11-26 16:30-17:25 (V-C2b-court3): Ssekh fists web-relaxed (`web_relax.py`), Cast L elbow plane by
  `elbow_plane_fix.py`, Dive L swivel; Ssekh installed 17:14 (hh_noble.glb c10, tail-cloth); GK horns refit to h12,
  ruling-7 close-ups show the horns through the wing (shortened variants fitted, not gated); bosses installed 17:06.
- 2026-11-26 17:20-18:40 (V-C2b-court4): Hierarch mantle fix installed 18:34 (bosses README); GK horn variants
  (shortened, upright) all fail ruling 7 (C4-1); halberd/arm probes; Mraal c11 (v5 fists, PHI25 arms) 0/10, not installed.
- 2026-11-26 18:40-19:30 (V-C2b-court5): ruling 9 horn fits (tips back and up, n10-n50) and 15 deg wing-root bumps
  do not clear the wings (C5-1); GK halberd wrist turns (AttackMelee, Cast, Flight) fixed; GK L arm open; Mraal cleaver
  grip is the thumb web (no rigid shift or relax fixes it); nothing installed.
- 2026-11-26 19:15-20:20 (V-C2b-court6): ruling 11's compact horns cannot clear the cloak wings at any useful size
  (C6-1); the Gatekeeper installed 19:44 without horns (c15: L wing turn for the L forearm); Mraal ruling-12 thumb web
  listed, Cast/Running L arm bumps (c16); Xith PHI25 arms solved on the v5 fist (c17); thumb_open.py.
- 2026-11-26 20:30-20:53 (V-C2b-court7): ruling 14 wing drops/head damps/Cast R root fold (c19) clear the 0.45 m horns
  (fit 3-4 cm off the skull, C7-1); GK reinstalled with horns 21:00, D11 load clean; the seated pair needs five clips; Xith crest ring and rifle
  wrist-turn findings (C7-2); motion_fix_court `damp`, `bone_bump` ramp; Mraal posture rows.
- 2026-11-26 21:10-23:00 (V-C2b-court8): Xith crest crossing measured (C8-1: ruling 18 cannot clear it; the back-arc
  cut does), rifle seat/thumb-web scans (C8-2); Mraal L arms rebuilt from library poses (`pose_from`), wrist and arm
  turns, `Mraal_Cleave` posture row; Mraal 10/10 (c24), installed 22:57, D12 load clean.
- 2026-11-26 23:10-11-27 02:00 (V-C2b-court9): Xith's crest back arc cut (ruling 20, `crest_backcut.py`), rifle
  re-seated (v8 fist: seat2 scans, hand off the comb bar, re-polish), clip edits from clipscan/crestfit/armfit scans,
  `local_bump_after`; Xith 8/8 with library-roll exceptions (c27), installed 02:00, D12 load clean.
- 2026-11-25 23:40 (V-C2-noble2 resumes): copied scripts switched to `tools/vc2_heavy.sh`. `scripts/fault_fix.json`
  (clip_edit on `work/hh_noble_prefix.glb` = the installed export -> `work/hh_noble_fixed.glb`): Mraal Standing/
  Walking/Running/Hit L upper arm x+38, forearm x+12 (the left hand leaves the haft in those clips), R upper arm
  x-25; Xith_Hit R upper arm x-10, R thigh x+30. Numpy proxy of the gates' depth checks
  (`output/hesper_hive/V-C2/noble2/probe.py`, matches the gate within 1-4 mm): Mraal arms 54.9/36 -> 0, cleaver
  walking 44 -> 0, Xith_Hit rifle 48.5 -> 7.6. Pauldrons now carried on `B_*_Clavicle` (size 0.36, centre
  [0.23, 1.17, 0.03]: on the upper arm they twisted with Mraal's 178 deg arm roll); gorget centre [0, 1.15, 0.07].
  `prep_uv.py` cuts `xi_crest` into band/spikes x 8 sectors (old 44 % layout in `work/xi_crest/v1_fail44/`).
