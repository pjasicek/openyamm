# hh_lancer_claude: Lancers A-C and the Forgemaster (lane V-C2, Hesper map 2)

H-4 rework of `../hes_lancer_codex/` (untouched; its accepted exports copied to `work/before_texpass/`). Rules:
`level_generation/projects/hesper_hive/lanes/V-C2_brief.md` (+ `K7b_brief.md`), lane record `lanes/V-C2.md`.
Lease `hesper:hh_lancer`, owner `V-C2-demon`, Meshy budget 160 (token in `work/LEASE.txt`).
Scratch: `output/hesper_hive/V-C2/demon/`.

Meshes, rig, clips, grips and event times are kept. Only UVs (with the vertex splits they need), images, region
masks, ramps, emission and the Forgemaster's new smoke-stack horn add-on change.

## Texture sets

| Set | Config | Source primitives | Route |
| --- | --- | --- | --- |
| body | `texpass_body_hes_lancer.json`, `texpass_body_hes_forgemaster.json` | LOD0 prims 0 (skin) + 3 (claws) | carried from `hh_kreegan_claude` (`work/uv_v1.npz`, Drudge export maps in `textures/body/`), no paint |
| Lancer plates | `texpass_plates.json` | hes_lancer prim 5 `Lancer_Plate` | new layout + one 4K paint |
| Forge apron | `texpass_forge.json` | hes_forgemaster prims 4 plate, 6 resin, 7 brass | new layout + one 4K paint |
| weapons | `texpass_weapons.json` (parts `texpass_w_*.json`) | ion lance 0+2, twin lance 0+2, graft 0+1+2, maul 0+2+3 | one shared atlas, one 4K paint (`merge_set.py`) |

Body carry-over: `scripts/map_layout_follow.py` maps 5,264 of 6,154 Lancer body triangles exactly (same old UV
corners as the Drudge) and follows the other 890 (the old project's restored/bulked skin) through old UV space into the
same charts (187 that straddle a new seam take their centroid's chart). Forge: 5,271 exact, 934 followed.

## Forgemaster silhouette (H-73)

Line: the broadest and lowest boss, square hull-plate apron to the knees, two-handed maul with a block head as wide as
his shoulders, no wings, a smoke-stack horn pair. The old model had all but the stacks (native curved horns). Added
`hh_forgemaster_stacks.glb` (node `B_Head`): two banded iron stacks with a flared crown and a glowing throat, built
procedurally (`scripts/make_stacks.py work/before_texpass/hes_forgemaster.glb <out> 0 0.7 -5 1.72 0.4`) and painted
in the weapons atlas. The right stack is a broken stub (0.4 of the left's height): the accepted maul windup passes
4.8 cm over the native right horn's tip, so a full right stack is always hit (`scripts/stack_clearance.py`: every lean,
tilt and height tried cut it 3-15 cm). Final numbers: maul >= 2.0 cm clear in every Forge clip; body skin at most
0.9 cm inside a stack base (hidden inside the skull); corpse (Forge_Dead) stacks lowest -1.6 cm vs body +6.6 cm.
Not built: a hunched posture (clips kept; cheaper to undo: DECIDE).

## Gates and numbers

- Layouts (`tp_layout_stats.py`): plates 81.6 % / frag 0.2 % / stretch 1.11 / spread 1.13; forge 76.2 % / 0.8 % /
  1.23 / 1.16; weapons 78.2 % / 2.5 % / 1.47 / 1.16 (all pass). Body carry-over: as the sister's Trooper carry
  (cut body): 54.9 % (skin under the plates removed), stretch 2.41 on the 890 followed triangles' bulk.
- KC mask (H-81): the built `hh_lancer.glb` body mask equals KC's renormalised `hh_drudge.glb` mask byte for byte.
- Meshy: plates, forge, weapons retextures, 10 credits each (30 of 160).

## Build

`scripts/assemble.py [model]` (tp_apply per set -> far_project -> finish_materials -> emission -> export/), then
`python3 level_generation/projects/hesper_hive/tools/kc_apply.py build|install hh_lancer.glb hh_forgemaster.glb
hh_ion_lance.glb hh_ion_lance_twin.glb hh_lancer_graft.glb hh_thunder_maul.glb hh_forgemaster_stacks.glb`.
Compose per set: `raster.py` -> `compose_new.py` (TP_CONFIG) -> `tier_fit.py` (AO: `scripts/run_ao.sh`; until the
bakes land the maps used a flat AO). Previews without Blender: `scripts/texview.py` (ramps per variant applied).

## State

2026-11-25: installed through kc_apply into `output/hesper_hive/root` (hh_lancer, hh_forgemaster, hh_ion_lance,
hh_ion_lance_twin, hh_lancer_graft, hh_thunder_maul, hh_forgemaster_stacks; sources in
`assets_source/worlds/hesper/models/`); `binding.yml` merged by build.py (the map-2 stand-ins skip these descriptors).
Winding 0 inverted closed parts on all seven exports. Sheets: `review/lancer_family_v1.png` (tiers, software
preview with the bound ramps), `review/silhouette_forgemaster.png` (H-73 before/after next to Lancer A). In-game
captures: `output/hesper_hive/KC/ingame/{outside,inside}/` (kc_capture.py family `lancers`). Row heights for V-W:
`proposal_monsters.yml`. Meshy 30 of 160 credits.

## In-game (Kreegfall, kc_capture.py outside lancers)

`output/hesper_hive/KC/ingame/outside/01-lancers.png`: A/B/C read as brass caste with stepped value, the
Forgemaster the broadest figure with the stack crown and the molten maul. Indoors (D04): `.../inside/01-lancers.png`, same reading under the hive light.

## Next

- (demonfix) Remaining real faults and the method: section "Gates (V-C2 demonfix)" below. Installed through
  kc_apply 2026-11-26 01:00 with the motion fix (hh_lancer, hh_forgemaster); make_binding + build.py re-run.

0. (done) Lease released after the Lancer AO bakes; AO maps in `textures/{plates,forge,weapons}/ao.png` (recompose: lead)
1. AO bakes (`scripts/run_ao.sh`, queued) -> recompose with AO -> assemble -> kc build/install (look only).
2. Shared gates (helper run; see its section below when present).
3. LOD2/3: geometry kept from the accepted old far LODs; far maps re-transferred (tp_apply) or far UVs projected
   onto the new atlas (`far_project.py`); a `lod_repair_claude` re-run was not done.

## Gates (V-C2b forge3, 2026-11-27, sub-agent V-C2b-forge3): Forge_Attack regrip

STATE: Forge_Attack solved with the regrip (candidate r6q = full solve full1), NOT INSTALLED: its full LOD0 gate
(`forge3/gates/full1`, all nine clips; first try 08:13 expired in court mg.sh's 50 min queue timeout, restarted 09:35
with nohup through `forge3/tools/mg3.sh`, 6 h queue timeout) waits in heavy.sh for 40 GB free memory (24-36 GB free
all morning: the desktop Chrome holds ~85 GB; Xeen bakes are queued too). Summary lands in `forge3/gates/full1.sum`. Installed build unchanged (forge2, 05:03: 8/9). Scratch `output/hesper_hive/V-C2/forge3/` (`tools/`: `mkspec3.py`, `solve_probe.sh`, `gate3.sh`,
`mkgate.py`, `palmslide3.py`, `cliparm3.py`, `whereprobe.py`, `rollprof.py`, `compose_final3.py`). New
`scripts/support_arm3.py` (SupportArmRegrip: grip index g, turned-over fist, blended regrip; docstring), opt-in
support cfg keys `regrip` and `limb_extra` (support_arm2), motion_fix2 opens the fingers on regrip frames.
Spec patches `forge3/work/p_r<n>.py` on top of forge's `a9.spec.json` (`mkspec3.py`); probe `solve_probe.sh <run>`
(solve ~33 min, then cliparm3 + armmet); gate `gate3.sh <run>` after `mkgate.py work/<run>.json
work/gates_forge.<run>.json`.

- The regrip removes the 172 deg pop: L grip `0..0 1..1 0..0`, changes at ~1.5 s (downswing, before the 1.75 s
  impact) and ~3.29 s (recovery), each blended over 4 frames (hand roll steps <= 46 deg per 48 Hz frame, twist bone
  0.7 of it, no wrap); L/R twist steps 32/32 deg (gate limit 35).
- Runs: r1 (regrip; the turned-over L index met the R fist 15-17 mm, and the first change crossed the +-180 wrap:
  fixed by a wrap-aware turn direction and rho' = -rho across a change), r2 (gap_extra 0.05), r3 (+ grip-fit cost:
  the haft's bands leave a digit 4-5 mm off the bare core at some stations; + polished fingers in the L body term:
  SupportArmRegrip did not pass finger_rot on in r1/r2), r4 (gap_extra 0.10: in r3 the L index still met the R thumb
  10-15 mm at 1.65-2.6 s; the R arm is at full reach there and does not give way; r4's L path equals r3's: the
  second R pass, not L, closed the gap). r5: R solved once (before L), L then sees R's final fist: arms 0.0/0.0 mm.
- Regrip blend (replays of r4's cached L path, `use_cache`): a lift that turns with the hand, a sideways lift and a
  radial lift with open fingers all leave the maul 9-19 mm in the L hand on the blend frames: the claws reach ~30 cm
  from the wrist (Finger1 knuckle 13 cm), so an open hand cannot turn over near the haft (r5s-r5w: wrist 30 cm off the
  axis, the open fingertips still on it). r6: per blend frame the finger curl (0 rest .. 1 polished .. 1.8 clenched)
  and the lift along the turn axis are searched for the least depth of the hand in the maul (`curl_search`), then
  the elbow swivel over the blend by a small DP (wrist flexion/roll limits, hand-roll step): r6q. Result on the blend
  frames: hand 0.4 mm at most in the maul, curl 1.0-1.8 (the fist clenches off the haft), lift 60-80 mm along the
  forearm line for 4 frames (a quick flick in the fast swing), L wrist flexion 60.9, twist step 31.5 (limit 35).
- Candidate **r6q** probes (numpy, gate-like): arms L/R 0.0 mm (gauntlets in the limb), maul in the body 0.0, L
  fit gap <= 3.4 / pen <= 2.9 on held frames (fit table), palms: fixed-point <= 53.5 outside the slide frames, haft-axis
  <= 49.3 on them (`palmslide3.py`: release frames left out, slide measured from the gate's grip point). Trace sheets
  of both regrips: `forge3/work/regrip1_r6q.png`, `regrip2_r6q.png`.
- **Fold** (`forge3/tools/compose_final3.py r6final`): the round-1 fold of forge2 plus the r6 Attack hands (R once,
  then L with `regrip`, `limb_extra`, `fit`, `curl_search`); the L regrip path is cached in
  `work/motion_fix_forge_attack_L.path.pkl` (r4's Viterbi path; deleting it re-solves the same path, ~30 min). Full
  solve `forge3/work/full1.npz`: the 8 accepted clips equal the installed npz channel for channel (504 channels),
  Forge_Attack equals r6q (84 channels). Not yet written into `motion_fix_forge.json` (backup of the current spec and
  npz: `forge3/work/motion_fix_forge.before_forge3.json`, `motion_fix_hh_forgemaster.before_forge3.npz`).
- Gate config (`forge3/work/gates_forge.full1.json`, from `mkgate.py`): the lead's Q5 ruling as `limb_L`/`limb_R`
  regions holding `B_ForgeGauntlet_<s>*` (picture `review/forge_attack_gauntlet_a6.png`: the fingers lie against
  their own gauntlet plate, a curved plate on the back of the wrist, child of the forearm, 100 % weighted), and the Q1
  ruling as Forge_Attack L hold intervals with the two blend windows released ([0, 1.469], [1.552, 3.24],
  [3.3225, end]).
- Full LOD0 gate of full1: queued (heavy.sh waits for 40 GB free; the desktop's Chrome holds ~85 GB, 24-36 GB free).
- Trace sheets (48 fps, full1 = the build to install): `review/trace_forge3/trace_Forge_Attack_{front,lside}.png`
  (continuous; no pop at 1.646 / 3.06 s).
- Exceptions to expect in the gate (to list when it runs): the slam's own rolls (accepted slam), library angular
  acceleration / rotation steps, plus the regrip's own rotation steps on the blend frames (hand world rotation ~36-46
  deg per frame, the finger curl change in one frame at each blend edge): ruling Q1, not library motion.

Next (resume here): (1) read `forge3/gates/full1.sum` when the gate has run (or re-run
`forge3/tools/gate3.sh full1 <nine clips>` if the job was lost); compare Forge_Attack with round 1 (arms L 15.5 /
R 17.2, R grip pen 5.22, L gap 17.1, L pen 20.9, palms 92/84) and check the eight other clips still pass with the
new config; (2) if nothing is worse: `forge3/tools/install_forge3.sh` (spec + gate config into the project, the
verified npz, assemble, kc_apply build + install), then the windowed minimized `--isolated` hh_d08.blv load with
`--set debug.actor_models=true` and `grep 'load failed'`, `hh_standins_map2/make_binding.py`, `build.py`, trace
sheets of the installed export; (3) if the gate finds held-frame grip faults in the slam, raise the `fit` weight or
lower `ok_mm` (cost per (g, s, rho) station) and re-solve (delete the path cache, ~45 min); blend-only changes replay
the cached path (`use_cache`, ~6-11 min).

## Gates (V-C2b forge2, 2026-11-27, sub-agent V-C2b-forge2): the Forgemaster, continued

Same scratch (`output/hesper_hive/V-C2/forge/`: specs `work/<run>.spec.json`, patches `work/p_<run>.py`, gate
summaries `gates/<run>.sum`); new probes in `output/hesper_hive/V-C2/forge2/tools/`: `platecombo.py` (constant
apron-plate bumps -> arm depth L/R over a clip + legs inside the plates), `solve_probe.sh` (solve + apply + cliparm,
no heavy slot), `armmet.py` (the gate's arm metrics and roll steps, exact), `propbody.py` (maul inside the body, the
gate's prop_body rule, at 48 Hz: the gate samples Cast at 24 Hz and misses 0.146 s), `compose_final.py` (folds the
accepted runs into `motion_fix_forge.json`).

**Build now** (2026-11-27): `motion_fix_forge.json` is one motion_fix2 spec (per-clip differences in
`support_by_clip`, a `grid_only` clip list, `only_clips`); `python3 scripts/motion_fix2.py solve motion_fix_forge.json`
-> `work/motion_fix_hh_forgemaster.npz` (8 clips solved; checked channel for channel equal to the gated runs i1, g1,
c14, c2) + Forge_Attack's **round-1 channels kept** (`keep_npz`: `work/motion_fix_forge_attack_round1.npz`, the 21
Attack channels of the installed round-1 GLB that differ from the pre-fix export) -> `scripts/assemble.py
hh_forgemaster` (apply unchanged) -> kc_apply build/install. Previous spec/npz: `work/motion_fix_forge.d.json`,
`work/motion_fix_hh_forgemaster.d.npz`; gate config unchanged (copy `work/gates_forge.m1.json`).

- Walking/Running (run g1 = i3 + `local_bump` constant over the whole clip, loops stay continuous): Walking
  B_ForgeApron_Front_1 local z +8 deg; Running Front_1 local x +8, z +18 (the library run swings that plate x -16 /
  z -15 against the standing x +13 / z +5, so the bump brings it back toward the standing hang). Legs inside the plates
  13.4 -> 14.0 mm (library run already 13.4; not gated). LOD0 gate g1: Walking and Running pass.
- Cast (run c14, LOD0 gate pass): `clear_prop` now measured with CandSigned (ExactSigned missed the haft strip, so
  the old push aimed wrong) and repeated (`prop_rounds` 4, `radial: centroid`: the curled L index tip reaches past the
  haft axis at 0.125 s, its own radial flipped); then `clear_body` rounds (the smoothed push carried the forearm 5.7
  mm into the body at 0.042); `local_bump_after` B_L_Hand local y +20 deg from 0.05 s (ramp 0.15): L twist 97.7 ->
  83.6, wrist roll 34.6; maul in the L fingers 0 at 48 Hz. Dropped: opening the L fingers toward their 0.3 s pose (c12).
- assemble.py: the masked-material check in `emission()` (added 2026-11-26 00:27) dropped the ember seams of the
  apron resin and brass that the installed round 1 has; `EMIT_UNMASKED` restores them for hh_forgemaster only
  (KC build materials now equal round 1's; no region ramps without a mask). Old copy:
  `output/hesper_hive/V-C2/forge2/work/assemble.before_forge2.py`.

**Forge_Attack: not solved, round 1 kept** (runs a3-a9, `forge2/work/a<n>.txt`). New in the solver: support cfg
`s_add` (the L target moved down the haft over the windup), quadratic transition costs `t_s2`/`t_rho2`/`t_phi2`/
`t_wr2` (support_arm.py), `avoid` on both hands. What they fixed: the head and the windup (L rho +-90: the library's
windup L hand is turned 50-70 deg further about the haft than the idle fist; with +-30 every windup state paid
penalties and the path jumped to the haft butt), the hands' claws meeting (min gap 0.24 m), the R arm flip (t_wr2 2).
What is left and why: (1) the L arm flips between its rest and slam configurations in one frame at 1.646 and 3.06 s
(twist step 172, elbow swivel 90-100 deg): with a true elbow hinge the library's slam L hand needs a hand roll past
180 deg relative to the forearm (the library itself carries twist 113 + wrist 123), so every continuous path crosses
the twist wrap; a6-a9 with every transition cost still flip. Fix options for the lead: a regrip (L releases and
re-takes the haft with the fist turned 180 deg about the forearm during the downswing and the recovery), or keep the
library L arm with only the fist placed (round 1's L route plus a fist). (2) Fingers into their own forearm gauntlet
(B_ForgeGauntlet_L/R, children of the forearms, a curved plate over the back of the wrist) 8-10 mm through the slam
hold (`review/forge_attack_gauntlet_a6.png`); the gate counts the gauntlet as body. A config fix (gauntlets in the
limb regions of `gates_forge.json`) would be an OUTSIDE call: not taken. Best Attack candidate: a9 (arms 8.5 / 8.4
mm, all gauntlet; L flip). Round 1 kept because a9's flips are worse than round 1 (no flips; arms 15.5 / 17.2 mm, L
fist through the haft 16-21 mm).

**Result, full gate f5** (`output/hesper_hive/V-C2/demonfix2/gates/hh_forgemaster/f5/`, summary
`output/hesper_hive/V-C2/forge/gates/f5.sum`, gsumf.py): **8/9 pass on LOD0 with only the allowed kinds** (base m0
0/9, round 1 1/9, m1 5/9): Standing, Fidget, Walking, Running, Hit, Cast, Death, Dead. Exceptions in force: stance
(R foot yaw 69.8, rest sole tilt 4.9), gait (walk lift/knee, run contact 48.3 % / flight 47 mm, run foot yaw 127),
library motion (angular acceleration 20,000-43,000 deg/s2; Forge_Death R finger rotation steps 25-82 deg at t 0 = the
accepted release at t 0, the fist opens to the library hand in one frame), the sunk stacks (7.2 mm). No exception
outside the four kinds in those eight (the death sprawl and the arm stretch p99 no longer fail). Forge_Attack = round 1
unchanged (arms L 15.5 / R 17.2 mm, L fist 20.9 mm through the haft, gaps, palms). Death clips: only hand/arm
channels changed, timing unchanged: KS death_rate kept.

**Installed 2026-11-27 05:03** (assemble.py -> kc_apply build -> kc_apply install): `hh_forgemaster.glb` into
`output/hesper_hive/root` (source `assets_source/worlds/hesper/models/hh_forgemaster.glb`); winding 0 inverted closed
parts; KC materials equal round 1's (no ramps without a mask); windowed minimized `--isolated` hh_d08.blv load with
`debug.actor_models=true`: 0 'load failed' (`output/hesper_hive/V-C2/forge2/load_d08/game.log`); make_binding (31
stand-ins) + build.py (no warnings). Trace sheets (48 fps, every bound clip): `review/trace_f5/` (front; lside for
Walking, Running, Cast, Attack); fist close-ups `review/fist_L_f5.png`, `review/fist_R_f5.png`.

Open questions (cheaper-to-undo calls taken): (1) Forge_Attack kept at round 1 (above; lead: regrip or library L arm
with a placed fist); (2) apron plate Front_1 re-hung in Walking/Running (constant bumps 8-18 deg); (3) Cast: L hand
rolled 20 deg back about its own axis from 0.05 s, pushed up to 48 mm off the haft at 0.10-0.15 s; (4) assemble.py
`EMIT_UNMASKED` (resin/brass ember seams as in round 1); (5) not taken: gauntlets into the limb regions of the gate.

Next (resume here): Forge_Attack only. Start from `forge/work/p_a9.py` (best candidate: arms 8.5/8.4 mm, all
fingers into the own gauntlet; R flip fixed by t_wr2 2; L flips at 1.646/3.06 s remain), decide the regrip/library-arm
route with the lead, then fold Attack into `motion_fix_forge.json` (drop `keep_npz`, `compose_final.py a<n>`), full
gate with `forge/tools/palmslide.py <glb> Forge_Attack 40 <json>` passed to gsumf.py (palm rows waived only inside
the slide windows), install as above.

## Gates (V-C2b forge, 2026-11-27, sub-agent V-C2b-forge): the Forgemaster

Brief `level_generation/projects/hesper_hive/lanes/V-C2b_forge_brief.md`. Scratch `output/hesper_hive/V-C2/forge/`
(`tools/`: `mkspec.py` spec variants, `solve_gate.sh` solve + apply + LOD0 gate (court `mg.sh`), `gsumf.py` summary
with every exception tagged ALLOWED/OUTSIDE, `palmslide.py` per-frame palm check for the slam, `fist_slide.py` /
`fist_at.py` fist-on-haft probes; `gates/<run>.sum`, `logs/`, `work/<run>.spec.json|npz|glb`).

Baseline (round-1 export still installed; current `export/hh_forgemaster.glb` = demonfix3 solve d): LOD0 gate m0
with the base config: 0/9 (Dead fails only on the death sprawl). Status: IN PROGRESS (see Next below).

Findings and changes so far:
- **Grip surface config fix** (`gates_forge.json`, picture `review/forge_grip_surface_fix.png`): the maul's haft is a
  23 mm core cylinder (one face strip from z -0.58 to 0.88, into the head) wearing thin 25.5/29 mm bands every
  6-7 cm. The grip selector's bounds stopped at z 0.73, and the gate keeps only faces with every vertex inside, so the
  core was never grip surface: digits on the bare haft between bands read as 5-20 mm "gaps" (the f1-f4 L gaps, the
  slam's sliding gaps). Bounds z max 0.73 -> 0.89 adds exactly the 28 core faces. This is the lead's ruling (grip
  gap/pen against the whole haft) made concrete; old config `work/gates_forge.f4.json`.
- **Hold interval** (`gates_forge.json` and motion_fix): Forge_Death R holds at t 0 only and lets go by the next
  48 Hz frame (the 0-0.02 s hold left a one-frame half-blend with R fingers 12.5 mm in the apron and the maul 10 mm
  in the R hand; the library frames before and after are clean). Tried and dropped (run c1): L holding at Death t 0
  and L re-gripping at Cast 0.92-1.0 (worse: arm 11.4 mm in the body, twist 99-110).
- **Body-aware support arm** (`scripts/support_arm2.py`, used by `scripts/motion_fix2.py` = court's
  `motion_fix_court.py` copy): every (slide, roll, swivel) state of the support solve also gets the gate's
  arm-into-body depth (hand + forearm samples skinned per state, exact signed rule against everything but the limb),
  so the Viterbi path keeps the forearms off the head, apron plates and the other hand. A hand listed twice in the
  spec is solved twice (R, L, R). New `prop_offset` (maul world path moved a constant offset over a clip).
- Idle L fist: slide pinned to the polished station +-5 mm (v5 fist at z 0.365); run i1 (body term): Standing,
  Fidget, Hit pass; Walking/Running L forearm on the apron front plates (6.5 / 13.8 mm; the plates swing with the
  thighs).
- **Probe bug (affects every numpy probe built on `gatesdf.ExactSigned`)**: its nearest triangle is searched among
  the 32 triangles with the nearest centroids, which misses big triangles (the apron plates; the maul's core haft is
  one 1.46 m face strip). Depths and signs near them were wrong (gate 14.0 mm vs probe 1.3 mm on the same sample).
  `support_arm2.subdivide` 4-splits every triangle longer than 2 cm before the exact test; with it the probe
  (`forge/tools/armdepth.py`) reproduces the gate's arm_body rows exactly (14.0 / 11.5 / 9.5 mm, same samples). The
  grip-polish pen numbers on the maul (`grip_polish.py`, `fist_slide.py`) carry the same error; trust the gate.
- The probe fix in code: `support_arm2.CandSigned` (ExactSigned whose nearest triangle comes from 1.5 cm surface
  samples; the subdivision tried first was exact but 8 s per frame). Probes: `forge/tools/armdepth.py`,
  `cliparm.py` (whole clip), `bonetry.py` (apron-plate bumps).
- Cast (run c9, LOD0 gate): L free arm carried 6/-5/0.5 cm (new free_arm `offset`) from 0.04 s, apron plates eased
  out of its way (`local_bump` B_ForgeApron_Front_1 local y +6 / z +16 deg, Front_0 z +8 deg, plateau ramps 0.12 s;
  the plates hang over the chest/belly and the cast hand crosses in front of them), L forearm/hand held at their
  0.85 s pose to the end: arms clear (L 0.4, R 0); left: maul in the releasing L fingers 4.6 mm at 0.125 s and L
  twist 97.7 at 1.0 s.

**Merged run m1** (`forge/work/m1.npz` = i1 Standing/Fidget/Hit, i3 Walking/Running, c9 Cast, c2 Death/Dead,
a2 Attack; `forge/tools/mergenpz.py`; specs `forge/work/<run>.spec.json`, patches `forge/work/p_<run>.py`), LOD0
gate `forge/gates/m1.sum`: **5/9 pass with only allowed exceptions** (Standing, Fidget, Hit, Death, Dead; base m0
0/9). Fails: Walking L arm on the apron plates 5.6 mm; Running L 12.2 / R 13.7 (apron plates; the body-aware swivel
alone cannot clear them; `bonetry.py` shows Front_1 local x +6 clears R, the L needs Front_1/Front_2 bumps, not yet
found); Cast as above; Attack L forearm into the head 20.5 at 1.02 (windup) and head 11.2 at 1.17, R 11.3 at 2.88,
L grip gap 4.9 at 1.71, L forearm-twist flip 173 at 3.06, L wrist flex 77.9 at 1.0. Slam palm (ruling):
`palmslide.py` on m1: outside the slide windows the fixed-point palm angle is <= 59.9 (passes), on the slide frames
(R 1.15-3.5 s in four windows, L 0.56-3.25 s) the palm faces the haft axis within 49.3 deg; the gate's palm_grip rows
(82.9 / 84.8) lie in those windows.
**NOT INSTALLED**: m1's Attack regresses the L arm (round 1 L 15.5 mm, m1 20.5 plus the head 11.2), so the lead's
rule (install only when no fault regresses) holds it back; `export/` and the root keep round 1 / solve d.
`motion_fix_forge.json` is unchanged (still solve d); m1's specs live in the scratch.

Superseded by "Gates (V-C2b forge2)" above. Old next: (1) Running/Walking: add apron-plate `local_bump`s (whole clip, loops stay continuous) found
with `bonetry.py` on `work/i3.glb`, re-solve i3 with them, `cliparm.py` to 0; (2) Attack windup: the L forearm
crosses behind the head at 0.9-1.25 s with the maul overhead; try the body term with a wider L slide on the windup
(the hand slides away from the head along the haft) or a neck/head `head_fix` lean away, plus `rebake_twist`
continuity at 3.06 s; (3) Cast leftovers (maul in L fingers at 0.125: `clear_prop` margin; twist 97.7 at 1.0:
`twist_share` or end the `pose_from` hold with the hand rolled back); (4) write the winning patches into
`motion_fix_forge.json`, switch `assemble.py`'s solve to `motion_fix2.py` (apply is unchanged), full gate
(`demonfix3/tools/gate_all.sh f5 forge`, then `forge/tools/gsumf.py`), traces (`demonfix3/tools/trace_all.sh`),
install (assemble -> kc_apply build/install), windowed hh_d08.blv load, make_binding + build.py.

- Cast/Death/Dead (run c2): R lets go at Death t 0 (hold [0, 0]); L free arm rebuilt (body-aware swivel) in Death and
  Dead: the death-sprawl rolls are gone, **Death and Dead pass with no exception outside the four kinds**. Cast: L
  forearm/hand/twist eased to its 0.85 s pose to the end (`pose_from`; the library flipped the forearm 180 deg at
  0.94 s), so the twist flip is gone; left: L forearm on the apron 13.5 mm, R fingers in the releasing L fingers 11.6
  at 0.167, maul in the L fingers 4.2 at 0.125.

## Installed 2026-11-27 10:10 (lead, after V-C2b-forge3)

The lead ran `output/hesper_hive/V-C2/forge3/tools/install_forge3.sh` after the full gate (`forge3/gates/full1`): 8/9 with
only allowed exceptions; Forge_Attack fails only on maul-in-body 3.41 mm at 3.27 s and L grip gap 3.38 mm at 0.10 s
(installed as is, lanes/V-C2.md Open question 6). Windowed D08 load clean; make_binding + build.py clean.

## Gates (V-C2b demonfix3, 2026-11-26, sub-agent V-C2b-demon)

Brief `level_generation/projects/hesper_hive/lanes/V-C2b_demon_brief.md`. Scratch `output/hesper_hive/V-C2/demonfix3/`
(logs, probe and trace tools: `tools/handshot.py` hand-in-prop renders, `tools/tracesheet.py` 48 fps contact sheets,
`tools/rast.py` numpy rasteriser). Gate runs still go through `output/hesper_hive/V-C2/demonfix2/tools/gate_all.sh`.

Installed 2026-11-26 09:54 (assemble.py -> kc_apply build -> kc_apply install): `hh_lancer.glb` (r6) into
`output/hesper_hive/root`; winding 0 inverted closed parts; make_binding + build.py re-run (no warnings); windowed
`hh_vharakesh.odm` load with actor_models: no 'load failed' (`output/hesper_hive/V-C2/demonfix3/load1/game.log`).
Death clips unchanged in timing (only hand channels): KS death_rate kept. No in-game capture taken (kc_capture would
overwrite KC's family shots; lead to recapture).

Open questions (cheaper-to-undo calls taken): (1) Lancer L grip moved from the round-1 Standing fist to a second fist
solved from the library's attack hand for Attack/Hit/Walking/Running (same rail, config unchanged); (2) clavicle
reach up to 12 deg in Attack/Hit/Walking (playbook says <= ~8; no arm or head fault, judge in the viewer);
(3) Death R hold cut to the lance's release 0-0.02 s (gate interval changed with it); (4) Forgemaster L grip point
moved to z 0.365 between two haft rings (config fix; 0.47 was on a ring).

Lancer, done (gate run r6: 8/8):
- L support fist: the demonfix2 fist (polished from round 1's Standing fist) sat 45 deg / 92 mm from the library hand,
  so in Attack/Hit/Walking (shoulder-wrist 600-700 mm of a 716 mm arm) its station was out of reach (wrist 74-93).
  Second fist polished from the library's own Attack hand (t 0.5, the hand under the barrel wrapping the side rod):
  `grip_polish_lancer_attack_v2.json` -> `work/grip_polish_hh_lancer_attack_v2.json` (palm pushed 30 mm out of the
  lance, max_push 35: pen 14.5 -> 1.5, every digit <= 0.6 mm). motion_fix.py `polish_clips` uses it in Attack, Hit,
  Walking and Running (`support_by_clip`: slide s 0..0.12 m, never below the station: lower, the thumb left the rail
  end, 38-46 mm gaps in r3); Standing/Fidget keep the demonfix2 fist.
- Reach: the 30 mm push moved the wrist out of the extended library arm's reach (+13..+16 mm in Attack/Hit). New
  motion_fix `reach` step: the L clavicle swings the shoulder toward the station by the deficit + 30 mm (elbow left
  bent), max-filtered and smoothed, capped at 12 deg (reached in Attack, Hit, Walking). No arm-into-body or head
  fault followed (gate).
- Sparse keys: Carbine_Hit has keys every 1/6 s, so the solved arm drifted 5 mm off the lance between keys (gap 5.6,
  pen 6.0 in r5). New spec `min_hz` (48): solves on a 48 Hz grid.
- Carbine_Death: R hold shortened to the lance's own release (0-0.02 s, fade 0.025; `gates.json` R interval matches);
  the 0.09 s hold + 0.12 s fade froze the fist where the falling lance then passed through (8.2 mm; r5 with fade 0.05
  still 3.3 at 0.04 s). Old configs: `work/motion_fix_lancer.r2.json`, `work/gates.r2.json`.

| Model | round 1 | demonfix2 | demonfix3 |
|---|---|---|---|
| hh_lancer | 1/8 | 4/8 (r2) | r3 3/8, r4 3/8, r5 7/8, **r6 8/8** |

Lancer exceptions still in force (r6, LOD0): stance (R foot turned out 70 deg, sole tilt 5), gait (walk knee 93, lift
61-149 mm, run contact 48 %, flight 47 mm, run foot yaw 127 = in-place inference), library motion (angular
acceleration 32,000-42,000 deg/s2 in Attack/Hit/Walking/Death arms, as in the library clips before any fix; rotation
step 80 on a R finger in Death = the release). Outside the four allowed kinds: the death sprawl (Carbine_Death L
wrist roll 81, L upper-arm roll 80.5: the library death's free arm, untouched). Trace sheets: `review/trace_r6/`
(48 fps, every bound clip; `attack_L_side.png` the support arm close-up), fist close-ups `review/fist_L_r6.png`,
`review/fist_R_r6.png` (hand + lance in lance space, four views).
Forgemaster, NOT finished, NOT installed (root keeps the round-1 export of 2026-11-26 00:59/01:00). Continued in
"Gates (V-C2b forge)" above (resume there).
Gate runs (`output/hesper_hive/V-C2/demonfix2/gates/forge_f*.sum`): round 1 1/9 -> f1 1/9 -> f2 3/9 (Hit, Walking,
Dead) -> f4 (solve d, current `export/hh_forgemaster.glb`, 13:00).
- f4 read WITHOUT the slam-window artefact (see below): Standing, Walking, Hit fail only on one L digit gap 3.07 mm
  (limit 3) -> nearly done; Dead passes; Fidget L gap 18 / palm 3.5 (t 1.42); Running L gap 15 and arm into body L
  10.8 / R 11; Attack arm into body L 20.5 / R 19.4, head 11.2 (limit 10), maul into body 6.4 at 1.71, R gap 13, L gaps
  up to 22 while sliding, L wrist flex 78, L forearm-twist roll step 171 (a flip at 3.06 s); Cast arm into body L 13.9
  / R 11.6, maul 8.2 into the free L hand at 0.146 (clear_prop moved the wrist 17 mm, not enough), L twist roll 91,
  roll step 170 at 0.96; Death R arm 12.8 and maul 8.6 at 0.02 (the release), L twist roll 119 at t 0.
- The slam-window gate config (`gripwin.py`, kept as `work/gates_forge.f4windows.json`) is WRONG as built: each extra
  prop entry is "not held" outside its window, so the gate counts the held fist as the body and reports the maul 5.5 mm
  "into the body" in every clip. `gates_forge.json` is back to the single-station base (L grip point z 0.365). A slam
  window config needs a gate option to skip prop_body on such duplicate entries (gate change: ask the lead), or the
  slam keeps its hands at fixed stations (unreachable without moving the maul path).
- Why not installed: f4 fixes the L fist that went 16-21 mm through the haft in every round-1 clip, but the slam's
  arm-into-body got worse (round 1 L 15.5 / R 17.2) and a head fault appeared; install only when no fault regresses.
- Next: (1) the 3.07 mm digit: re-polish v5 with the digit's extend rounds or a 1 mm finger pull (all idles then pass);
  (2) Fidget/Running L: check the s and reach choice at t 1.42 / 0.63 (the fist slides to the ring at z 0.46?);
  (3) Death/Cast release as on the Lancer (hold 0-0.02 is set; the R ARM into body 12.8 at 0.02 is the library pose:
  try `swivel`/`bone_bump` R upper arm); (4) Attack: arm/head clearances with `head_fix` + `swivel`, the forearm twist
  flip at 3.06 (rebake_twist continuity), then decide the slam grip config.
- f1: support solve on both hands with the canonical L fist (v2 polish) let the L fist slide 24 cm up to the collar
  (gaps 57-84 mm, pen 13). f2: L slide limited to -0.03..+0.06 m around its station, R -0.04..0.04 in the slam, `reach`
  clavicles: Standing/Fidget/Running still fail on the L fist (palm 8.7 mm off the haft, a digit 15-17 mm, wrist roll
  47.6-47.9: the canonical fist sits 45 deg turned from the library hand). A fist polished from the library L hand
  (`grip_polish_forge_v3.json`) failed: that hand wraps the haft 17.8 mm deep, no push clears it.
- The haft is banded: 29 mm rings (25.5 mm haft) every ~18 cm (z -0.6, -0.5, -0.31, -0.11, 0.09, 0.26, 0.46, 0.64).
  The configured L station (z 0.47) sat on a ring, so the canonical fist's palm could not reach the haft (v4, palm
  pulled with 1.8 mm depth allowed: still 5.8 mm off, 2.5 in the ring). Config fix: L station moved to the bare haft
  between rings, z 0.365 (`grip_polish_forge_v5.json` -> `work/grip_polish_hh_forgemaster_v5.json`: pen 2.3, palm
  0.35, digits <= 1.5 mm; `gates_forge.json` L grip_point [0, 0.365, 0]; base config before the slam windows:
  `work/gates_forge.f4base.json`). The library L hand sits at z 0.37-0.55 in the idles, so 0.365 is its lower end.
- Solve d (current export, 13:00) = everything below with the v5 L fist. Gate f3 (v2 L fist) was killed by the gate
  runner's 2400 s timeout: `output/hesper_hive/V-C2/demonfix3/tools/gate_all.sh` / `rungate.sh` = the same runner with
  6000 s (use it for the Forgemaster).
- Solve c/d (`motion_fix_forge.json`): twist share 0.7 (wrist roll), the
  slam's hands slide along the haft as the library does (`polish_clips`/`support_by_clip` Forge_Attack: R -0.52..0.06,
  L -0.72..0.08), Forge_Death R hold 0-0.02 s fade 0.025 (`gates_forge.json` matches), Forge_Cast `free_arm` L (arm
  rebuilt on its own wrist with a true hinge + `clear_prop`: the free L fingers went 10 mm through the haft at
  0.125-0.167 s). Previous specs: `work/motion_fix_forge.f1.json`, `.f2.json`, `work/gates_forge.f2.json`.
- The library slam slides both hands 50-60 cm along the haft (L 0.45 -> -0.18, R 0.03 -> -0.44 between 1.3 and
  1.75 s, back up 2.5-3.4 s) while the gate aims each palm at ONE grip point: `gripwin.py` tried one aim point per
  window (see the artefact above).

## Gates (V-C2 demonfix2, 2026-11-26)

Scratch and reports: `output/hesper_hive/V-C2/demonfix2/` (`tools/gate_all.sh <run> lancer|forge|harrower|vreth`,
`gates/<model>_<run>.sum` = LOD0 verdict per clip with the accepted exceptions below applied by `tools/gsum2.py`).

Step 0, gate configs checked against the old projects (no config changed): `gates.json` measures the lance's resin
pistol grip (R) and the left side rail (L, z 0.237-0.643) with the gate's hand region (hand + finger weights > 0.3);
`gates_forge.json` the maul haft (|x|,|y| < 3.5 cm along z) with grip points at the Standing contacts. The old
hes_lancer_codex grip/slam gates used their own contact fits; the shared gate's whole-prop triangle test is stricter
but physically right. One likely config issue is open: in Carbine_Attack/Hit/Walking the library's own L support
point lies below the rail's lower end (z < 0.237, on the lance body), so the L hand cannot stay on the configured rail
there (see Next).

New tools (all numpy, no Blender; `scripts/`):
- `gatesdf.py`: `ExactSigned` = the shared gate's inside rule exactly (closed: ray parity; open: behind the nearest face
  and odd crossings both ways in 2 of 3 directions, whole-mesh components), vectorised (7k points in 0.08 s); checked
  equal to the gate (Harrower 6.85/5.95 mm, head 25.4 mm). Round 1's sample-plane estimate called these fists 0 mm.
- `grip_polish.py <spec> [hand]`: one fist per hand measured on the gate's own samples (seven barycentric points per
  hand triangle): palm push (also over extra poses, for wrist skin that follows the forearm twist), every finger
  curled about the handle axis in its own frame (search extended past the edge; a finger that cannot reach is spread
  about the palm normal first), a global push when a knuckle stays inside. Specs `grip_polish_lancer.json`,
  `grip_polish_forge.json`; results `work/grip_polish_hh_*.json`.
- `support_arm.py` (motion_fix hand mode `support`): the support fist slides along the haft (s) and rolls about it
  (rho), the elbow swivels (phi); every state is scored with the gate's own arm metrics (`armkin.py`) and a Viterbi
  pass over the whole clip picks a continuous path; the arm is then set by construction (true hinge, twist bone at
  0.6 of the hand roll). Options `avoid` (keep a minimum gap to the other hand on the haft), `support_clips`.
- motion_fix.py: hand modes `polished` (move `prop` or `hand`) and `support`, `rebake_twist`, `bone_bump`,
  `head_fix` (scripts/head_fix.py), `prop_clear`, clip copies (`rename`); `armkin.py` = the gate's arm metrics.

Lancer (`motion_fix_lancer.json`): R rigid fist as round 1 (+ twist rebake in Walking: wrist roll 50.4 -> pass);
L fist polished from the round-1 Standing fist (3.06 -> 0.11 mm, every digit <= 1 mm) and held by the support solve
pinned at the rail station (s 0 to 0.18 m allowed, no roll: a roll of 10-30 deg lifted the fingers 23-31 mm off the
square rail). Carbine_Death's `prop_clear` (pushing the falling lance out of the opening R fist) did not converge
(14 -> 18 mm) and was dropped.

| Model | Clips passing (accepted exceptions applied) round 1 | demonfix2 |
|---|---|---|
| hh_lancer | 1/8 (Dead) | 4/8 (Standing, Fidget, Running, Dead); run r2 |

Lancer remaining (r2, LOD0): Carbine_Attack L grip gap 36.8 / pen 10.5, wrist 93.4, palm 60.7; Carbine_Hit L gap
38.3 / pen 17.2, wrist 80.3, palm 68.6; Carbine_Walking L gap 22.9 / pen 7.6, wrist 74.4 (the pinned station is out
of the arm's reach in those frames, so the hand stops short of it); Carbine_Death lance through the opening R fist
8.17 mm at 0.104 s.

Accepted exceptions (gsum2.py, with reasons): stance/gait style of the accepted clips (foot yaw, rest sole, walk/run
limits); library motion (angular acceleration, rotation step); blow-timing semantics and LOD ratios; the death
sprawl (Carbine_Death/Forge_Death/Forge_Dead L wrist roll 81, upper-arm roll 80.5); the smoke-stack mount (7.23 mm,
rigid, hidden); the accepted slam windup rolls in Forge_Attack; Forgemaster arm stretch p99 2.08-2.29 (weights kept
under H-4).

Next (Lancer): widen the L grip surface to the lance body below the rail (the library support point; check the mesh
there first and document it as a config fix), or polish a second fist on the lance body and let the support solve
switch station; then the wrist (Attack/Hit/Walking 74-93 deg) by rolling the fist with fists polished per roll.
Carbine_Death: shorten the R hold to the lance's own release (it leaves the hand from 0.02 s) and open the fingers
over 0.05 s.

## Gates (V-C2 demonfix, 2026-11-26)

Fix route (no Blender, animation channels only): `scripts/motion_fix.py` (numpy toolkit `scripts/fistkit.py`).
`motion_fix.py solve motion_fix_lancer.json|motion_fix_forge.json` reads the pre-fix export
(`work/pre_motionfix/<model>.glb`) and writes `work/motion_fix_<model>.npz`; `assemble.py` now ends with
`motion_fix.py apply` (so an AO recompose keeps the fix). Every prop keeps its authored WORLD path (aim, slam gate,
drop, floor); the hands move to it:
- **Solved fist** (playbook G5): the hand is turned the least so its knuckle line lies along the grip axis, the handle
  centre sits in front of the palm at the depth where the palm skin just clears it, then every finger curls from its
  bind rotation about the handle axis (grid search, contact on the grip surface, no skin inside the prop) and the
  thumb swings across. One fist per hand, applied in every held frame; the arm reaches the new wrist by a two-bone IK
  with a true elbow hinge (upper-arm local Z, no hyperextension), the hand's world rotation set exactly.
- Lancer L: pinned to one station on the left rail (prop z 0.30, gate grip point moved there) in Standing/Fidget;
  in Walking/Running/Attack/Hit it slides along the rail as authored (clamped to the rail) because the pinned
  station is out of reach there. Releases (Death) ease the hand back over 0.12 s.
- Feet: Carbine_Hit and Forge_Attack (0.9-1.6 s, before the 1.75 s slam) lift the pelvis by the sole's depth
  (sampled at 4x the key rate), eased; the maul world path and slam timing are untouched.
- Forgemaster: R hand rigid fist on the haft (Forge_Attack: the hands slide along the haft as authored, R placed by
  touch per frame). L support hand LEFT AS AUTHORED: the same canonical placement (run4) turned the L wrist roll to
  105-111 deg and still left the L fingers 13-21 mm off the haft (the authored L hand slides up to 23 cm along it).

Gate runs (bound clips, LOD0 rows; `output/hesper_hive/V-C2/demonfix/gates/<model>/runN/gates.md|json`, summaries
`.../gates/<model>_runN.txt`):

| Model | Clips passing before | after | Grip before | Grip after |
|---|---|---|---|---|
| hh_lancer | 1/8 | 1/8 (Standing/Fidget fail only on stance exceptions and L grip pen 3.06 mm; Hit floor fixed) | R thumb 85.9 mm off, R palm 16.4 mm in; L 15-77 mm off, 14-16 mm in | R: all digits and palm <= 3 mm, pen <= 3 mm in every held clip; L: Standing/Fidget pass gaps, pen 3.06 |
| hh_forgemaster | 0/9 | 0/9 (feet fixed; R grip passes in 8 of 9 clips) | R thumb 48-61 mm off, palm 21 mm in | R: passes except Forge_Attack (hands slide on the haft: gap 19.6, pen 5.2); L as authored (gap 14.7-26.9, pen 16.7-20.9) |

Accepted exceptions (not changed, with reasons):
- Stance and gait style of the accepted clips: R foot turned out 70 deg in Standing/Fidget (rest sole tilt 4.9-5.1),
  walking knee/lift limits, running contact 48 % and 47 mm flight, run foot yaw (in-place inference).
- Sharp library motion: angular acceleration 20,000-32,000 deg/s2 in Hit/Death/Walking (R/L arm), Carbine_Death's
  L wrist roll 81 and L upper-arm roll 80 (the death sprawl), Forge_Attack's slam windup (rolls, accelerations).
- The smoke-stack mount: stacks 7.23 mm inside the skull at their base (rigid, intentional; hidden).
- Blow-time semantics (peak head speed vs the 1.75 s floor slam) and the accepted LOD ratio ladder.
Remaining real faults (numbers in the runN reports): run5, LOD0.
  Lancer: L support hand in Walking/Running/Attack/Hit (gap 21-29 mm, pen 8-18.5 mm: the authored L hand slides and
  turns on the rail; pinning it was out of reach), L wrist flexion 77-95 deg in Walking/Hit/Attack and R wrist roll
  50.4 in Walking (both from the grip alignment), Carbine_Death lance through the opening R fist 8.2 mm at 0.10 s.
  Forgemaster: arm into body Forge_Attack L 15.5 / R 17.2 mm (the hands, not the elbows: an elbow swivel of +-30 deg
  changed nothing, `bl_contacts.py` probes), Forge_Cast R 18 / L 10 mm and the maul 10.2 mm through the released L
  fingers, Forge_Running R arm 12 mm, Forge_Death R 9.7 mm and maul 8.5 mm at the release; the whole L support hand
  (above); arm stretch p99 2.08-2.29 (authored). Next: author the L support grip per clip (station + roll budget)
  and a hand-clear pass for Forge_Attack/Cast.

## Shared gates (V-C2 helper, before the demonfix)

2026-11-25, `claude_shared/gates/run_gates.sh` on the bound clips only. The input is a copy of each export with the
unbound clips removed from the JSON chunk; its binary chunk is byte-identical. Source exports: hh_lancer `6fa6a2de…`,
hh_forgemaster `d7d53c52…`. Configs: `gates.json` (hh_lancer + `hh_ion_lance.glb` on `Rifle`) and
`gates_forge.json` (hh_forgemaster + `hh_thunder_maul.glb` on `Thunder_Maul` + `hh_forgemaster_stacks.glb` on `B_Head`,
not held). Reports: `output/hesper_hive/V-C2/demon/gates/hh_lancer/run3/gates.md|json`,
`.../hh_forgemaster/run3/gates.md|json`. Floor audit (claude_shared/floor rules on binding.yml, plus every attachment):
`.../gates/floor/lancer_floor.json`.

Grips come from the GLBs: the R hand holds the lance's resin pistol grip and the L hand its left side rail, both
selected by bounds. The maul's grip is its haft (|x|, |z| < 3.5 cm, y −0.61…0.73). Grip points sit at each hand's
Standing contact. The maul tip is `Socket_Maul_Impact` and its striking face is +X, impact 1.75 s. Releases: in
Carbine_Death R holds 0–0.09 s, L none; in Forge_Death R holds 0–0.03 s, L none; in Forge_Cast L is free; neither
hand holds in Dead. A head-obstacle region (spine, clavicles, arms) follows the hh_overseer pattern. Sole band and
thresholds keep their defaults. A trial 12 mm sole band was reverted because it only moved the locomotion numbers.

Columns are LOD0 worst values; "FAIL rows" counts all 8 colour/shadow LODs.

| Model | Clip | Verdict | FAIL rows | Arm p99 | Hand stretch max | Wrist flex deg | Arm-body mm | Prop-body mm | Grip gap mm | Grip pen mm | Sole floor mm |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hh_lancer | Carbine_Attack | FAIL | 92 | 1.500 | 2.24 | 43.6 | 0.0 | 0.0 | 85.9 | 16.4 | 0.9 |
| hh_lancer | Carbine_Dead | PASS | 0 | 1.472 | 2.24 | 14.1 | 0.0 | 0.0 | - | - | 0.0 |
| hh_lancer | Carbine_Death | FAIL | 98 | 1.538 | 2.58 | 39.5 | 0.0 | 0.0 | 137.7 | 16.9 | 0.0 |
| hh_lancer | Carbine_Fidget | FAIL | 109+1U | 1.513 | 2.24 | 54.8 | 0.0 | 0.0 | 85.9 | 16.4 | 0.9 |
| hh_lancer | Carbine_Hit | FAIL | 127 | 1.485 | 2.24 | 40.1 | 0.6 | 0.0 | 85.9 | 16.4 | 8.0 |
| hh_lancer | Carbine_Standing | FAIL | 109+1U | 1.513 | 2.24 | 54.8 | 0.0 | 0.0 | 85.9 | 16.4 | 0.9 |
| hh_lancer | Carbine_Walking | FAIL | 141 | 1.474 | 2.24 | 21.7 | 0.0 | 0.0 | 85.9 | 16.4 | 0.0 |
| hh_lancer | Lancer_Running | FAIL | 131 | 1.476 | 2.24 | 39.1 | 0.0 | 0.0 | 85.9 | 16.4 | 0.0 |
| hh_lancer | static (weights, LODs, ramps) | FAIL | 6 | | | | | | | | |
| hh_forgemaster | Forge_Attack | FAIL | 230 | 1.994 | 3.36 | 54.3 | 17.4 | 7.2 | 61.5 | 20.9 | 5.9 |
| hh_forgemaster | Forge_Cast | FAIL | 99 | 1.617 | 1.93 | 58.8 | 15.9 | 10.2 | 48.2 | 7.6 | 0.9 |
| hh_forgemaster | Forge_Dead | FAIL | 13 | 1.592 | 2.24 | 14.1 | 0.0 | 7.2 | - | - | 0.0 |
| hh_forgemaster | Forge_Death | FAIL | 96 | 1.636 | 2.58 | 39.5 | 0.1 | 7.2 | 116.7 | 0.0 | 0.0 |
| hh_forgemaster | Forge_Fidget | FAIL | 186+1U | 1.820 | 2.91 | 57.3 | 0.0 | 7.2 | 48.2 | 19.4 | 0.9 |
| hh_forgemaster | Forge_Hit | FAIL | 158 | 1.826 | 2.86 | 57.4 | 0.0 | 7.2 | 48.2 | 72.5 | 0.9 |
| hh_forgemaster | Forge_Running | FAIL | 174 | 1.815 | 2.78 | 55.7 | 1.4 | 7.2 | 48.2 | 18.9 | 0.0 |
| hh_forgemaster | Forge_Standing | FAIL | 150+1U | 1.815 | 2.85 | 56.0 | 0.0 | 7.2 | 48.2 | 19.9 | 0.9 |
| hh_forgemaster | Forge_Walking | FAIL | 160 | 1.636 | 2.42 | 49.8 | 0.0 | 7.2 | 48.2 | 16.7 | 0.0 |
| hh_forgemaster | static (weights, LODs, ramps) | FAIL | 8 | | | | | | | | |

Floor audit (world units, tolerance 2.5 / 2.86): every binding passes. Standing −0.1, walking −0.0…+0.34. Corpses
Lancer A/B/C −1.69/−1.77/−1.85 (slightly sunk, inside tolerance); Forgemaster 0.0. Attachments: the lance lowest
+0.2 in the corpse, the maul +0.6 (slam +2.5), stacks −2.5 in Forge_Death/Dead (inside the 2.86 tolerance).

Remaining FAILs (LOD0 unless noted; t in s):

- **Real, hands and grips (accepted old pose, not changed by H-4):** the fingers never close on either weapon. Lancer
  R thumb is 85.9 mm off the pistol grip; the other digits are 13–21 mm off (direct surface check: R F1–F4 21/18/13/21
  mm, L thumb 53 mm). The R hand sits 16.4 mm inside the grip (all clips) and the R palm faces 93.8° away from it.
  Forge R thumb is 48–61 mm off the haft (Attack t=3.31), and the haft runs up to 21 mm into the R palm and 13–17 mm
  into the L. Gate values: grip_penetration L 19.9 (Standing), 20.9 R (Attack t=1.54), 72.5 L (Hit t=0.146, the L
  hand near the head socket). R palm faces the haft at 100–105°.
- **Real, contacts (Forge):** Forge_Attack arm into body L 17.4 mm at t=1.396 (R 25.4 on LOD1); Forge_Cast arm into
  body R 15.9 mm at t=0.167. Forge_Cast maul through the released L hand's fingers 10.2 mm at t=0.167 (a brass collar
  at y 0.29 in B_L_Finger11). Arm samples use the open-surface sign estimate.
- **Real, rig motion:** Forge_Attack forearm roll 113.6° and L wrist roll 123.2° at t=1.396, R upper-arm roll 91.8°
  at 1.625, angular acceleration up to 43,300°/s² (L hand t=1.333), arm p99 2.29. Forge_Cast elbow out of plane
  41.7° (t=0.146) and L forearm roll 179° (t=0.958). The L wrist roll is 64–88° in every Forge clip and 81° in
  Carbine_Death (t=0). L upper-arm roll is 80.5° in the corpse. Angular acceleration is 20,700–45,900°/s² in
  Walking/Hit/Death/Fidget/Running.
- **Real, small floor dips (feet):** Carbine_Hit sole 8.0 mm under (t=0.292); Forge_Attack 5.9 mm (t=1.208,
  8.4 mm on LOD1). On LOD1 only, about 3.0 mm in Standing/Fidget/Attack/Hit/Cast.
- **Stance and gait style (accepted clips; batch human-gait limits):** the R foot is turned out 70–74° in
  Standing/Fidget (bone check: L 4°, R 73°). Walking knee 92.7°, lift 149 mm max and 61 mm min. Running has 48.3 %
  contact and 47 mm flight, and the run's foot yaw is 127° (in-place travel inference). Rest sole tilt is 4.9° R.
- **By design / semantics:** the stacks sit 7.23 mm inside the skull at their base in every Forge clip (rigid mount,
  README "0.9 cm"). The blow time error is 0.219 s because the gate takes peak head speed (t=1.53) as the blow; the
  slam lands at 1.75 at the floor. LOD ratios follow the accepted ladder: body LOD2 0.43 / 0.41, lance LOD1 0.64,
  maul 0.60, stacks 0.60. rest_sole_tilt is UNVERIFIED on LOD1 because its sole patch is degenerate.

No prop passes through the floor, and no corpse floats or sinks beyond tolerance.
