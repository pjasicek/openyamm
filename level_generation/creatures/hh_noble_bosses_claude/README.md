# hh_noble_bosses_claude: the Conductor and the Hierarch (lane V-C2)

Hesper map 2 (`lanes/V-C2.md`, brief `lanes/V-C2_brief.md`). H-4 rework of `hes_noble_bosses_claude` (untouched;
`hes_conductor.glb`, `hes_hierarch.glb`, the baton and the D12 throne decoration copied to `work/before_texpass/`).
Owner V-C2-noble. Meshy lease `hesper:hh_noble_bosses` (budget 130, token `work/LEASE.txt`). Sister:
`../hh_nobles_claude/` (its README has the shared route, scripts and the silhouette method).

Rows (V-W): 10185 `HH Conductor` (D10, height 300: scale 167), 10184 `HH Hierarch` (D13, in person, height 520:
scale 289; the throne is a decoration/prop per D13's plan, not this model). Colours (H-77, H-81/H-82): the Conductor
pale lilac (violet glow), the Hierarch plum-black (`hierarch_dark` for the falter).

## Route and state

| Set | How | State |
| --- | --- | --- |
| Body, head | carried from `hh_overseer_claude` with `scripts/carry_layout.py` (the bosses' bodies are subsets: skin under the shell removed): `work/uv_<boss>_{body,head}.npz`, applied with `tp_apply.py` + `finish_noble.py` -> `work/<boss>_bodyhead.glb` | done. Atlas lower than the sister only because the removed triangles leave holes (texel density, stretch, spread equal): Conductor body 55.8 % / fragments 4.2 % / stretch 1.22 / spread 1.34, head 68.4 / 2.2 / 1.24 / 1.15; Hierarch body 59.6 / 4.2 / 1.23 / 1.33, head 67.9 / 1.6 / 1.24 / 1.15 |
| Shell + add-on palette (prims 2+3 merged) | new layout (`texpass_<boss>_shell.json`, 2048), Codex masters on guides (`references_hd/<boss>/CODEX_BRIEF.md`), one 4K retexture each | layout + guides queued (`scripts/prep_shells.sh` in hh_nobles' `master_queue.sh`), masters by `scripts/shell_masters.sh` after the guides |
| Conductor staff | new part `cd_staff` (K7a kit: Smart Topology done, paint queued), replaces the short baton; held on `Weapon_R` upright | ST done (5) |
| Conductor rod collar | new part `cd_collar` (rods fanning behind the head), rigid on `B_Spine2` | ST done (5) |
| Hierarch mantle | new part `hi_mantle` (floor-length, open front), rigid on `B_Spine2` | ST done (5) |
| Clip edits | Conductor wings folded tight (`clip_edit.py`: B_Wing_*_Arm y 80, z -40, damped 0.9) -> `work/conductor_clips.glb` | done |

Part masters: `meshy/<part>/references_hd/` (reviewed: the staff's coil ring is smaller than asked but reads; collar
nine rods; mantle plum scales with gold trims). Remaining per boss: shell paint, compose (classes: gold/plum/bone/ember),
fit the parts (`scripts/fit_parts.py`, spec as hh_kreegan_lords' `fit_*.json`), add a KHR variant (`conductor`;
the Hierarch keeps `hierarch`/`hierarch_dark`), kc_apply SKINS entries, LOD repair, gates, binding, captures.

## V-C2b-court (2026-11-26, sub-agent) - clips of the Conductor and the Hierarch (resume here)

Shared route and tools in `../hh_nobles_claude/README.md` "V-C2b-court". Here: `gates_conductor.json`,
`gates_hierarch.json` (as the nobles' config; props: staff on Weapon_R with a grip box on the haft at the hand,
collar and mantle as unheld props), `grip_polish_conductor.json` / `_v2.json` (staff fist), specs
`motion_fix_court_conductor.json`, `motion_fix_court_hierarch.json` (solved directly on each boss export, same
Noble_* fixes as the nobles' group: polished staff fist, free arms in AttackMelee/AttackRanged/Cast, no channel copy
needed), corpse heads `court/motion_fix_corpse_<boss>.npz` (`../hh_nobles_claude/scripts/corpse_head.py`: Conductor
roll 5, Hierarch pitch -30 forced equal on Dead and Death so the death ends in the corpse pose). Pre-fix copies
`work/pre_motionfix/`; built `court/hh_<boss>_c2.glb` (apply boss npz, then corpse npz). NOT installed.

Gate (LOD0; before `output/hesper_hive/V-C2/court/b0_<boss>`, after `c2_<boss>`): Conductor 0/7 -> 0/7 (staff
grip gap 44.4 -> within 0.4 mm on every digit, pen 6.2 -> 5.0), Hierarch 0/7 -> 0/7 (Dead/Death head 15.9/17.3 ->
2.9). Both bosses' specs still carry the Cast L free arm that flipped the Noble's forearm twist and the AttackMelee
wrist-in-wing issue: copy the Noble group's c5 choices (`../hh_nobles_claude/scripts/court_specs.py` 'noble') into
`motion_fix_court_<boss>.json` before the next solve. What blocks them:
- Hierarch body mesh: arm_stretch_max R 81-223x in EVERY clip (Flight too) and L 6-9x: degenerate (near zero
  length) edges in the arm-weighted shell/skin of the export, a mesh fault of `export/hh_hierarch.glb`, not of a
  clip (the Conductor has L 4.7-5.7x in three clips). Needs a weld/cleanup of those edges before LODs, lead's chain.
- Hierarch head into shoulders 14-15 mm in AttackMelee/Hit, 12.4 Cast (his own shell plates); mantle 48-63 mm
  into the body in every clip (rigid floor-length mantle on B_Spine2: sunk mount by design, but the legs swing
  through it in Flight/Hit: judge in the viewer).
- Conductor staff fist: thumb/palm 4.98 mm into the staff (v2 polish did not clear it; next: slide the fist along
  the haft with `align_from` onto a box 3 cm higher, or a 2-3 mm thumb lift); staff 29.8 mm into the body in
  AttackMelee (the 2.1 m staff in the Noble's sword swing: needs a clip edit or a release); collar 5-17 mm (rods
  sunk into the shoulders by the fit: sunk mount).

## V-C2b-court2 (2026-11-26 15:40-, sub-agent) - resume here

Lead ruling 6 (shell mesh, not clips): `scripts/weld_shell.py <in> <out> <Prefix> [--fix-weights clip@t ...]
[--max-dist m]` welds every LOD's `<Prefix>_Shell*` vertices closer than 0.1 mm (members take the representative's
position and skin; normals/UVs per vertex) and drops the triangles that become zero-area (index accessor shortened
in place; nothing else in the file changes). Counts: Conductor LOD0 3,967 vertices onto 1,887 representatives,
triangles 4,897 -> 4,890 (LOD1 2,692 -> 2,687, LOD2/3 none dropped); Hierarch LOD0 3,686 onto 1,877, 4,728 -> 4,718
(LOD1 2,599 -> 2,595). The real 3-20x stretches left:
- Conductor: `--fix-weights Noble_Flight@0.5 Noble_AttackMelee@0.6 Noble_Cast@0.5` (82 LOD0 shell vertices copy the
  nearest body vertex's skin) -> `work/weld/hh_conductor.glb`: gate (LOD0, existing c2 clip fixes on top,
  `output/hesper_hive/V-C2/court/w1_conductor`): **no arm_stretch row left** (was L 4.7-5.7).
- Hierarch: the nearest-body copy made it worse (max 26x: the shell sits over several bones), so weld only
  (`work/weld/hh_hierarch_w.glb`: R 81-223x -> 5.5 in AttackMelee only, L 5.9-8.9 unchanged), then
  `scripts/smooth_shell_weights.py` (each round every LOD0 shell triangle over 3x at 15 sample poses pulls its
  corners' skins halfway to the triangle mean; 9 rounds; positions/normals/UVs unchanged) ->
  `work/weld/hh_hierarch_ws.glb`: sampled shell triangles over 3x 32-72 -> 0-3 per pose, max 4.6.
Winding/kc_apply build to be re-checked on the welded exports before install.

Conductor clips: `motion_fix_court_conductor.json` (old copy `work/motion_fix_court_conductor.c2.json`) now on the
welded body, polish `grip_polish_conductor_v3.json` (16 global rounds; v2 left the palm/thenar 4.98-5.6 mm inside
the staff, `tools/gpen.py`: B_R_Hand), and `local_bump` B_R_Hand z+ 25 deg over 0.9-1.8 s in Noble_AttackMelee:
the staff lay 29.8 mm into the R forearm at 1.29 s (`tools/gwhere.py`); `tools/bumpscan.py` z+ 20 deg clears it
(28.6 -> 0.2 mm proxy; x+ 10.3, others worse). Hierarch: `motion_fix_court_hierarch.json` (old copy
`work/motion_fix_court_hierarch.c2.json`) on `hh_hierarch_ws.glb`, head_fix on AttackMelee/Cast/Hit (gate: head
15.4/12.4/14.0 mm into his shell plates, limit 10).

Polish v3 (16 global rounds) is worse than v2 (palm/thenar 5.48 mm, `gpen.py` proxy 7.0 vs 5.6): the global push
moves the fist out and the thumb re-curl brings its root back.

Built and gated (LOD0, `output/hesper_hive/V-C2/court/c3_<boss>.sum`; `court/chain3.sh`):
- Conductor `court/hh_conductor_c3.glb` (weld + v3 fist + wrist bump + corpse): staff into the R forearm 29.8 ->
  12.7 mm (AttackMelee; the bump helps, needs more or a wider window), grip 5.48 (palm) in every clip, collar 5-17
  (sunk mount, ruling 3). No arm-stretch, arm, head or roll rows.
- Hierarch `court/hh_hierarch_c3.glb` (weld + smoothed shell skin + head_fix AttackMelee/Cast/Hit + corpse): **every
  arm_stretch row gone** (was R 81-223x, L 5.9-8.9x), AttackMelee head 15.4 -> pass; left: head 12.4 (Cast) and
  11.6 (Hit) (limit 10), mantle 48-63 mm in every clip (sunk mount, ruling 3; the legs through it in Flight/Hit to
  judge in the viewer). Close: one more head_fix round with target 5 mm, or the neck pitch from corpse_head.py's
  grid search applied over those windows.

Pass table (LOD0; exceptions = ruling 3 sunk mounts):

| Boss | b0 | c2 | w1 (weld) | c3 (now) |
|---|---|---|---|---|
| Conductor | 0/7 | 0/7 | 0/7 (staff grip 4.98, staff in forearm 29.8) | 0/7 (grip 5.48, forearm 12.7) |
| Hierarch | 0/7 | 0/7 | 0/7 (stretch L 5.9-8.9, R 5.5, head 12-15) | 0/7; 5/7 with the mantle as sunk mount (Cast, Hit head 12.4/11.6) |

Next (resume here): Hierarch: head_fix target 5 on Cast/Hit (`motion_fix_court_hierarch.json`), re-solve, gate;
then judge the mantle in the 48 fps viewer and install (copy `court/hh_hierarch_cN.glb` over `export/hh_hierarch.glb`,
old copy to `work/before_court2/`; the welded export is winding 0; kc_apply build + install, `scripts/make_binding.py`,
stand-ins, build.py, windowed load of hh_d13.blv). Conductor: polish back to `work/grip_polish_conductor_v2.json` and
lower the palm (polish with `fingers` [1,2,3,4,5], thumb left authored, or slide the grip box 3 cm up the haft), and
widen the B_R_Hand bump (z+ 30 deg, 0.8-1.9 s; `tools/bumpscan.py` on c3 first); then the same install with
hh_d10.blv.

## V-C2b-court3 (2026-11-26 16:30-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court3") - resume here

Lead ruling 7 (Gatekeeper horns) recorded in `../hh_nobles_claude/README.md`. Incremental solves now go on top of the
last build (motion_fix_court.py `apply` writes absolute channels, so a spec whose `body` is the previous build and whose
clips are only the ones to change is enough; minutes instead of the 13 min full solve with free arms).

Hierarch: `motion_fix_court_hierarch_h4.json` (body `court/hh_hierarch_c3.glb`, head_fix target 5 mm, 5 rounds on
Cast and Hit) -> `court/hh_hierarch_c4.glb`: Hit head 11.6 -> pass, Cast 12.4 -> 10.6; `motion_fix_court_hierarch_h5.json`
(on c4, Cast only, target 4, 6 rounds; chin up to 10.5 deg, neck turn 6) -> `court/hh_hierarch_c5.glb`: Cast head pass.
Gate (LOD0, `output/hesper_hive/V-C2/court/c4_hierarch.sum`, `c5_hierarch.sum`): the only row left in every clip is
the mantle sunk at its mount (48-63 mm, ruling 3). Viewer look (numpy z-buffer sheets, `review/court3_trace/`,
`output/hesper_hive/V-C2/court/tools/bonecol.py` colours by bone group): from the front the mantle is clean; from
behind, the spine-weighted back ridge pokes through the mantle's upper back at rest and a foot pokes through the
lower back while the legs swing in Flight (`hierarch_bones_back.png`). Measured with `tools/pokescan.py` (body pixels
below the neck that win the z-buffer inside the mantle's own silhouette, every clip, four views) for mantle scale
variants.

Conductor: polish variants `grip_polish_conductor_v4.json` (v2 with the thumb left as authored, `fingers` [1-5],
10 global rounds) and `_v5.json` (v4 + palm pull 2 mm); the staff's 12.7 mm row in AttackMelee at 0.81 s is in the
folded R wing (`tools/gwhere.py`: B_Wing_R_Finger3/Arm), before the c3 wrist bump window: variants `work/bump_{A,B,C}.json`
(A wrist z+ 25 deg 0.55-1.15 s, B/C R wing about -y/+y 15 deg 0.5-1.1 s) on c3, gated on AttackMelee.

Conductor result: `web_relax.py` (`../hh_nobles_claude/scripts/`, spec `web_relax_conductor_v7.json`, thumb included,
`palm_gap` and `move_x` on: the fist also slides in prop space) on v4 -> `work/grip_polish_conductor_v7.json`: every
digit and the palm pen <= 1.43 mm, gap <= 1.92 (v2: palm 4.98 inside; v3 5.48; v4 palm gap 6.8, thumb 3.4; v5 palm
gap 10.9). The staff tip ran into the folded R wing (0.81 s and 2.0 s; `tools/propscan.py` = the gate's prop-in-body
test with the held hand removed, per variant): the wrist turns further, `local_bump` B_R_Hand z+ 25 deg over
0.55-1.15 s and z+ 30 over 1.3-2.375 s on top of c3's 0.9-1.8 s (proxy 14.9 -> 0). Spec
`motion_fix_court_conductor_c4.json` (on c3, no free arms, Noble_WingSpread now included so the script clip holds the
staff with the solved fist) -> `court/hh_conductor_c4.glb`.

Gates (LOD0, now with the script clip Noble_WingSpread; `output/hesper_hive/V-C2/court/c4_conductor.sum`,
`c5all_hierarch.sum`, `c6_hierarch.sum`):

| Boss | b0 | c3 | court3 (installed) |
|---|---|---|---|
| Conductor (8 clips) | 0/7 | 0/7 (grip 5.48, staff in wing 12.7) | **8/8 with the collar as a sunk mount** (5-17 mm, ruling 3) |
| Hierarch (8 clips) | 0/7 | 0/7; 5/7 with mantle | **8/8 with the mantle as a sunk mount** (48-63 mm, ruling 3); WingSpread head 10.7 fixed by `motion_fix_court_hierarch_h6.json` (c6) |

Remaining waived rows (gsumb kinds): AttackMelee angular acceleration R arm/hand 21-23k deg/s2, Hit L arm 20.8k (the
library swing). Viewer look (z-buffer sheets, `review/court3_trace/`): Conductor collar (`conductor_collar_views.png`,
Cast/Death/WingSpread front/back/side): no body part pokes out of the collar and no rod out of the body; the head sits
inside the collar dome as on the H-73 sheet. Hierarch mantle: clean from the front and sides; from behind the
spine-weighted back ridge shows through the mantle's upper back and a swinging foot through its lower back in Flight
(`hierarch_bones_back.png`, `mantle_variants_back.png`: moving the mantle 6-10 cm back and enlarging it to 1.45-1.5 m
still shows both, so it is not a few-mm fit issue): Open question C3-1 below.

**Installed 2026-11-26 17:06-17:07** (old exports `work/before_court3/`): `export/hh_hierarch.glb` = `court/hh_hierarch_c6.glb`,
`export/hh_conductor.glb` = `court/hh_conductor_c4.glb` (winding 0 both; the parts 0), kc_apply build + install
(`output/hesper_hive/root/worlds/hesper/models/hh_conductor.glb`, `hh_hierarch.glb`), `install_model.py` of
`hh_conductor_staff`, `hh_conductor_collar`, `hh_hierarch_mantle`; `scripts/make_binding.py` (HOLD empty now: both rows
bound), stand-ins make_binding (35 stand-ins, 40 bound by lanes), build.py (22 tables, 4 changed, no warnings). Every
installed material with region ramps also has its region mask (`output/hesper_hive/V-C2/court/tools/rampcheck.py`).
Windowed minimized isolated loads (build-hesper binary, the shared root) 17:11: hh_d13.blv 0 'load failed', 47/47 actors textured; hh_d10.blv 0 'load failed', 118/118 (`output/hesper_hive/V-C2/court/load2_<map>/game.log`).

Next (bosses): the lead's call on C3-1 (Hierarch mantle from behind); a textured in-game look at both bosses (headless isolated spawn of rows 10184/10185 with `render hud off`) when the court three are in.

Open questions (court3): C3-1. Hierarch mantle from behind: (a, taken: cheapest to undo) installed with the mantle as a
ruling-3 sunk mount and the back pokes listed; (b) a deeper mantle part (its back panel further out / thicker, a
`hi_mantle` fit or mesh change by the lead) plus a Flight leg edit (thighs forward 10-15 deg while hovering); (c) drop
the back ridge from the Hierarch's shell under the mantle (mesh change).

## V-C2b-court4 (2026-11-26 17:20-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court4") - resume here

Lead ruling 8 (C3-1, Hierarch mantle from behind): the spine ridge and a swinging foot show through the mantle; it is a
visible fault (ruling 3 does not cover it): delete the Hierarch's shell/body triangles that lie fully under the mantle
on the back ridge (hidden surface only; counts; winding 0) and damp the leg swing under the mantle, re-gate, reinstall.

Hierarch (work files `work/mantle_cull/`; old export `work/before_court4/hh_hierarch.glb`):
- `scripts/mantle_cull.py scan|apply|show`: a triangle is cut when its corners are weighted > 0.6 to B_Spine*/B_Pelvis,
  lie behind the spine chain (rest), and in every frame of the eight bound clips (8 Hz), in the mantle node's frame,
  project inside the mantle's own back-view silhouette (eroded 1 px) below the neck + 5 cm. What poked through was
  mostly the old hes_* back "pipe" column (`Hierarch_AddOn` tubes with `Hierarch_AddGlow` tips, spine-weighted,
  hanging from mid-back to the knees; in Noble_Flight 5-10 cm proud of the mantle's back). Side/45 deg views are not
  required (the column leaves the mantle outline there: that is the poke). `sel_v5.npz` -> `court/hh_hierarch_c7.glb`.
  Triangles cut (LOD0/1/2/3): Body 32/20/13/3, Head 0, Shell 91/37/12/7, AddOn 540/344/274/154, AddGlow 180/98/54/28
  (843/499/353/192 of 14,237/7,827/4,261/2,249). Winding 0.
- `scripts/leg_tuck.py` (numpy; mantle-frame depth buffers, views back and 45 deg back-left/right): per frame (12 Hz)
  and leg the smallest thigh swing (mantle-frame lateral/forward axes, 5 deg grid, +-50/+-30) and knee flexion (0-40)
  that keeps the leg behind the mantle; candidates checked lazily for no new penetration (> 2 mm) of the leg into the
  other leg or an arm, or of the gate's hand/forearm samples into the leg (exact signed, `gatesdf.ExactSigned`);
  angles widened (+-0.1 s), low-passed (sigma 0.06 s), Noble_Flight wrapped (loop: first = last), put on 24 Hz keys,
  then a separation pass scales the corrections down where the smoothed legs met (adduction first, then all).
  `court/legtuck_hierarch_c8.npz` applied with `../hh_nobles_claude/scripts/motion_fix_court.py apply` ->
  `court/hh_hierarch_c8.glb` (only B_*_Thigh/B_*_Calf rotation channels; Death end = Dead within 0.06 deg).
  Thigh swings up to 50 deg forward (Dead: L 50, R 35, a hovering slump), 30 deg in.
- Measured (`output/hesper_hive/V-C2/court/tools/pokeback.py`, body pixels through the mantle from behind and 45 deg
  behind, 6 fps, all eight clips): torso 61,865 -> 14,628 (worst frame 400 -> 88 px), legs 61,921 -> 11,957
  (`work/mantle_cull/pb_c6.txt`, `pb_c8.txt`). Leg exposure per clip `measure48_c6.txt` / `measure48_c8.txt`.
- Gate LOD0 (`output/hesper_hive/V-C2/court/c8_hierarch.sum`): **8/8 with the mantle sunk at its mount** (ruling 3,
  now 38-58 mm, was 48-63); every other row passes (an R finger in the calf in Death, 25.5, came from the first leg
  solve and is gone with the arm-into-leg check).
- Viewer sheets (12 fps, back / 45 deg back-left / side, legs green): `review/court4_trace/<clip>.png`. Flight (the
  standing/walking/fidget loop): clean but for thin thigh-top slivers at the waist. Left visible: Cast and WingSpread
  (the R leg's kick, 0.25-1.1 s, shows through the mantle's back-right / side: its forward swing is blocked by the L
  leg), AttackMelee L leg at 0.6-0.8 s (back-left), Death's first 0.3 s (the R hand rests on the R calf; no
  correction allowed there), Hit's foot at the hem 0.4-0.5 s. Open question C4-2.
- **Installed 2026-11-26 18:34** (`output/hesper_hive/V-C2/court/install3.sh`, `.log`): `export/hh_hierarch.glb` =
  `court/hh_hierarch_c8.glb`, kc_apply build + install, bosses make_binding (binding unchanged), stand-ins make_binding,
  build.py (0 tables changed), rampcheck 0 (hierarch 30 materials, mantle 6), windowed minimized isolated load of
  hh_d13.blv: 0 'load failed', 118/118 actors textured (`load4_hh_d13/game.log`).
- `leg_tuck.py` now also counts the two side views (legs behind the pelvis's frontal plane only); the installed npz was
  solved before that change (measure with it: Cast 8,686, WingSpread 13,902, Death 8,935 leg-vertex frames at 24 Hz).

Open questions (court4): C4-2. Residual leg show-through in Cast/WingSpread/AttackMelee/Death-start (above): (a, taken)
installed as is, an improvement on c6 everywhere; (b) a joint solve of both legs (pairs of candidates) so the kicking
leg may come forward past the other, or a knee fold allowed against the other leg; (c) a deeper mantle back panel (a
`hi_mantle` fit/mesh change, lead's call).

Next (bosses): C4-2 if the lead wants it; the in-game spawn look at both bosses (headless isolated, `render hud off`).

## V-C2b-court5 (2026-11-26 18:40-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court5")

Lead ruling 10 (C4-2): the Hierarch's leg remnants are accepted as installed (he faces the party; they show from behind
only in Cast, WingSpread, AttackMelee and the first 0.3 s of Death): listed exception, no further work. Nothing changed
on the Conductor or the Hierarch this session (installed 17:06 and 18:34). The `local_bump` items in
`../hh_nobles_claude/scripts/motion_fix_court.py` may now carry a 6th value (plateau ramp, s); 5-item specs behave as
before. Court work continues in `../hh_nobles_claude/README.md` ("V-C2b-court5").

Next (bosses): the in-game spawn look at both bosses (headless isolated, `render hud off`) if the lead wants it.

## V-C2b-court6 (2026-11-26 19:15-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court6")

Nothing changed on the Conductor or the Hierarch (installed 17:06 and 18:34). The shared `hh_noble.glb` was
reinstalled at 19:44 with the Gatekeeper's clips (c15; `../hh_nobles_claude/README.md` "V-C2b-court6"); the bosses'
own GLBs are separate exports and were not rebuilt. Court work continues in the sister README.

## V-C2b-court7 (2026-11-26 20:30-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court7")

Nothing changes on the Conductor or the Hierarch (their own GLBs). court7 works on the Gatekeeper's horns (ruling 14),
Lord Xith's crest (ruling 15), Mraal and Xith in the shared `hh_noble.glb`; see `../hh_nobles_claude/README.md`
"V-C2b-court7". `scripts/motion_fix_court.py` (sister project) gained `damp` and a plateau ramp on `bone_bump`; the
bosses' clips were copied earlier and are not rebuilt.

## V-C2b-court8 (2026-11-26 21:10-, sub-agent; brief `projects/hesper_hive/lanes/V-C2b_court2_brief.md` "Update for V-C2b-court8")

Nothing changes on the Conductor or the Hierarch. court8 works on Lord Xith (crest ruling 18, rifle) and Lord Mraal
in the shared `hh_noble.glb`; see `../hh_nobles_claude/README.md` "V-C2b-court8". `scripts/motion_fix_court.py`
(sister project) gained `pose_from`; the bosses' clips are not rebuilt.
Result: Lord Mraal passed (c24, 10/10 with the listed exceptions) and was installed 22:57 (D12 load clean); Lord Xith
stays in HOLD (open questions C8-1 crest, C8-2 rifle seat in the sister README).

## V-C2b state (2026-11-26 09:10)

- Shells: `scripts/tp_uv.py` nudge_degenerate now also unwelds repeated corners (PartUV ran, but the crumpled shells
  leave 15-30 % fragments on every route); layouts taken: xatlas + `tp_fix_collapsed.py` -> `work/uv_<boss>_shell_final.npz`
  (Conductor 68.2 % / 17.5 % / 1.16 / 1.06; Hierarch 68.8 / 15.4 / 1.21 / 1.06; fragments accepted outside the gate,
  lanes/V-C2.md Open question 1). Paints `meshy/hh_<boss>_shell_retex_v1` (20 credits), `textures/<boss>_shell/`
  (AO, compose classes gold/chitin/bone/ember, gutter fill, `ramps.json`).
- Chain: `tp_apply` -> `finish_noble.py <Boss>_Shell=textures/<boss>_shell/ramps.json` -> Conductor
  `scripts/add_variant.py ... conductor`; Hierarch `scripts/hierarch_masks.py` (his old export had no region masks;
  `hierarch_dark` gets its own materials) -> `scripts/glow_uvs.py` (factor-only glow had collapsed UVs; lod_repair
  crashed on it) -> `work/<boss>_lodsrc*.glb` -> `lod_repair_claude` (`work/lods.sh`, `lods2.sh`; Conductor r35_20,
  Hierarch r30_16) -> `export/hh_conductor.glb`, `export/hh_hierarch.glb` (winding 0; kc_apply build OK).
- Parts: `scripts/fit_bosses.json` (collar centre 1.46 m, size 0.9, tilt -8: rods fan above and behind the head;
  mantle tint variants `hierarch`/`hierarch_dark`). Previews `review/conductor_tex_v3.png`, `review/hierarch_tex_*.png`.
- Next: gates + clip fixes (sub-agent V-C2b-court, brief `lanes/V-C2b_court_brief.md`), then kc_apply install,
  `scripts/make_binding.py` (written, not run), stand-ins, build.py, captures (D10, D13).

## Lease (kept claimed for the next agent)

Identity `hesper:hh_noble_bosses`, owner `V-C2-noble`, token `54dc1118a25643ffbc6029dd9bf1202a` (also `work/LEASE.txt`; `work/claim.json`).

## Next (resume here)

State 2026-11-26 00:50 (V-C2-noble2). Done: rest-pose guides (`references_hd/<boss>/guides/`), Codex shell masters
for the Conductor (`references_hd/conductor/0[0-4]_*.png`; the Hierarch's run after it, `scripts/shell_masters.sh`),
the parts' prep_uv (`work/prep_all.sh`, one heavy slot: shells' tp_uv + guides + `prep_uv` of cd_staff, cd_collar,
hi_mantle). The first shell layouts fell back to xatlas (PartUV failed on 22/29 zero-area triangles: 800+ islands,
fragments 18.0 % / 15.5 %, kept in `work/xatlas_fallback/`); `scripts/tp_uv.py` got `nudge_degenerate` (0.2 mm
jitter on the unwrap mesh only), set in both `texpass_<boss>_shell.json`; `work/relayout.sh` re-runs both (queued).
Fit spec: `scripts/fit_bosses.json` (staff on Weapon_R upright from Noble_Flight t=0, grip 0.32 of 2.1 m so the butt
clears the floor; collar on B_Spine2 behind the head; mantle on B_Spine2 to the floor). Copied scripts call
`tools/vc2_heavy.sh`.

Remaining: shell layout gate (`scripts/tp_layout_stats.py`: atlas >= 65, fragments <= 3) -> retexture request with the
masters (as hh_nobles' plate: `tp_upload.py`, 10 each) -> `tp_bake_ao`, `tp_resample`, `compose_new`, `gutter_fill`,
`tier_ramps`, `tp_apply`; parts: layout gates, `../hh_nobles_claude/work/paint_chain.sh`-style paint + finish;
`fit_parts.py scripts/fit_bosses.json`; kc_apply SOURCES/SKINS (`conductor`, `hierarch`, `hierarch_dark`); LOD
repair; gates (lead 2026-11-26: arm/hand gate before install, pass counts before/after); binding; captures.

## Log

- 2026-11-25: project, lease, body/head carry-over, clip edit, part masters and Smart Topology (15 credits).
- 2026-11-26 17:20-18:40 (V-C2b-court4): ruling 8: Hierarch back-column cull (`mantle_cull.py`) and leg tuck
  (`leg_tuck.py`), c8 gated 8/8 with the mantle mount, installed 18:34, D13 load clean.
