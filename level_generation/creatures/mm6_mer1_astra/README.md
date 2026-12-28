# mm6_mer1_astra: MM6 merchant (Merchant A, B, C), rebuilt by hand in Blender

Lead F with one Astra worker (Codex `gpt-6.3-astra`, xhigh), started 2026-12-26. Rules: `../opus_wave/BATCH6_NOTES.md`. Task and reviews: `../opus_wave/lead_messages/mm6_mer1.md`. Installed 27 December 2026 and committed 28 December on the user's word.

| Step | State | Files |
|---|---|---|
| Set-up, task | done 26 Dec | `lead_briefs/S1.md`, `review/lead_native/` |
| STOP A (shape, rig, clips) | Claude round: first final review by three 26 Dec, all "not yet, but close"; merged list with 18 points (`review/final/merged_1.md`); points 1 to 14 done in grey, see STOP C1; not installed | `review/stopA/report.md` |
| STOP A2 | Reviewed, retain clips and shoulders | `lead_briefs/S2.md`, `review/stopA2/report.md` |
| STOP A3 | Reviewed, arms and clips accepted | `lead_briefs/S3.md`, `review/stopA3/report.md` |
| STOP B (textures, LODs, game pictures) | Reviewed, retained as the comparison baseline | `lead_briefs/S4.md`, `review/stopB/` |
| STOP B2 | Reviewed, paint follow-up in B3 | `lead_briefs/S5.md`, `review/stopB2/` |
| STOP B3 | Stopped for lead review on 26 December | `lead_briefs/S6.md`, `review/stopB3/` |
| Claude round, STOP A | reviewed 26 December: clips, hem, trims and cloth accepted | `CLAUDE_FIXES.md`, `review/claude/stopA/` |
| Claude round, STOP A2 | accepted 26 December with six corrections | `review/claude/stopA2/` |
| Claude round, STOP B (painted near model) | stopped for lead review on 26 December | `review/claude/stopB/` |
| Claude round, STOP C1 (final review round 1, points 1 to 14, grey) | accepted 27 December with six corrections (`review/final/lead_answer_C1.md`) | `review/claude/stopC1/`, F54 to F74 |
| Claude round, STOP C2 (six corrections, points 15 to 18, painted near model) | stopped for lead review on 27 December | `review/claude/stopC2/`, F75 and on |
| Claude round, STOP E (review round 2, must points 1 to 5, far levels, shadows) | stopped for lead F on 27 December, full package in `ready/`, not installed | `review/claude/stopE/`, F89 to F95 |
| Shown to the user | open | |

Session id: `01a2b070-7e25-7c92-9068-ab05cc1f72df` (also in `work/session_id`). Rounds: `../opus_wave/leadf_run.sh mm6_mer1 <round> <brief>`; log `astra_run_s<round>.log`, PID `astra_s<round>.pid`, last answer `astra_last_message_s<round>.md`.

## Claude round (since 26 December 2026), state: STOP E (full package), waits for lead F

STOP E (27 December): `ready/` holds body, club, rows patch and `sha256.txt`.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| Body | 11,944 | 4,004 | 1,678 | 997 |
| Body, shadow | 1,187 | 987 | 592 | 337 |
| Club | 380 | 190 | 94 | 46 |
| Club, shadow | 190 | 190 | 94 | 46 |

Build order from the mesh on: `assemble.py`, `work/tmp/clips.sh` (all clips in the right order, then the export), `gates_c3.py`, `newplaces.py` (new places of the vertices into the frozen UVs), `palms.py`, `bake2.py Head`, `bake2.py Body`, `compose2.py`, `uvcheck.py`, `pack2.py` (near model alone, `work/near/`), `far.sh` (levels, charts, maps into `work/lod/`), `FAR=1 pack2.py $P/work/maps2 $P/work/reduce/pack` (whole package). After `far.sh` delete `work/lod/backs.json`, pack, run `st4.sh <glb> <out> _LOD1 LOD1` (2, 3 too), `backs.py`, and pack again: that closes the slits of the far levels.
Gates: `gates_e.sh` (export), `gates_final.sh`, `gates_c3.py <glb>`, `far_gate.py <body> <club>` (the package), `same.py ready`. Boards: `boards_e.py`. Game: `game.sh day tomb faces hit death jog attack sw0 sw1 sw2 sw3 lat3 shadow ...`.

### Known, not worked on or not solved

- **In dark rooms violet and red are nearly black** (chest .30 and .44 of the sprite's brightness, the same as before this round). Two tries with the ramps did not help; the cause is the shader (F93).
- By day the skirt of the green one is 1.32, the chest of the violet one 1.33 times as bright as the sprite (aim 1.3).
- Hair ends in pointed cuts over the ears (point 8).
- Corner in the right flank over the belt at Attack 16 to 23 (10). The shaft passes through the belt loop when drawn and put back (12).
- Left hem sticks out at Death 16 to 21, a pointed fold inside the right sleeve (13).
- Corpse: inner blue edge of the collar, step in the cloth of 10 to 15 mm under the right armhole (14).
- Brown fleck, green gaps and dark jags at the armhole in Attack 17 to 23 (16). Pale steps on the sides of the fingers (17).
- Tab of the purse, fingers on its flap in Fidget (rest of 19). Dark faces at the inner hem, Death 16 to 20 (rest of 20).
- The end of the belt lies up to 4.4 mm under the floor at Death 40 and 3.1 on the corpse.
- Mouth, brows and lids do not move: the sprite opens its mouth in Hit and Death.
- Shadow meshes stand outside the body by 9 to 16 mm for 99 % of the surface, 24 to 73 at the worst place. No spots seen in the game at shadow quality 3.

Done on the way from the low points: 11, 15, 18, the left palm of 19, the ends of 20.

## State at STOP C2

STOP C2 (27 December): the six corrections of STOP C1 (skirt over the knee, inner elbow, corpse, boots in the skirt, cuffs, spot at the head) and new UVs and paint for the changed mesh. What is new in the chain:

- `scripts/elbow.py` moves the rows of the sleeves so that none overtakes another in any clip (`work/elbow.npz`, read by `assemble.py`). Run it again after any change of the sleeve or of the arms' motion.
- `scripts/freeze2.py`: the head is cut by hand (`face_first`): face, neck, ears, cap band, crown and hair each one chart, so no seam crosses brows or mouth. `ROUNDS=Head=0` is part of the frozen layout.
- `scripts/weave.py` lays the thread of the wool out in millimetres on the cloth; `compose2.py` takes the threads from one painted swatch (`references_repaint/wool_swatch.png`) and only folds and mottling from the views.
- Order of the paint: `freeze2.py`, `weave.py`, `palms.py`, `bake2.py`, `views2.py`, `codex_repaint.sh` (face and trunk first, the others match them), `project2.py`, `compose2.py`, `pack2.py`, `round.sh`.
- Gates: `scripts/gates_c2.sh` (into `review/claude/stopC2/`, see-through in four parts at once). Boards: `scripts/c2paint.py head hands weave corpse side attack`, `scripts/c2game.py`. Pairs: `OLDSTATE=stopC1_state CULL=1 posedpics.py fixd [n75 ...]`. `work/stopC1_state/` is the state before.

STOP C1 (27 December): neckline, collar, jowls, hair, cap, hands of 190 mm, open cuffs, armhole ring, club, way after the hit, upright blow, skirt, loop, Death and corpse after the first final review. Clean build: `scripts/rebuild.sh [head|cloth|garment|hands|mesh|clips]` (from the named step on; without a word everything, about 14 minutes). All gates: `scripts/gates_c1.sh`. Boards: `scripts/c1boards.py attack corpse death hands`, `scripts/c1views.py head arms cuffs skirt hit`, `scripts/outline.py`. Pairs before and after: `OLDSTATE=stopB_state CULL=1 posedpics.py fixc [n54 ...]`.

State at STOP B:

New head, hair, cap, cloth, trims, belt, buckle, boots and club relief; new attack; Death, Dead, Standing, Hit and all skirts repaired. STOP A2 added: head and neck lower and fuller, calmer face, new hands (MakeHuman, CC0), belt on the cloth, loop for the club, purse, closed collar, folds in the game mesh, thumbs, back and chest by the sprite's outline. STOP B added: six corrections (belt at the back, brows and lips, chin, ankles, corpse, skirt), an even blow, new UVs, 52 painted pictures, three tiers. Every fix: `CLAUDE_FIXES.md` (F1 to F53, traps T1 to T18). Pictures and numbers: `review/claude/stopB/` (grey: `stopA2/`). `work/stopA_state/` is the state of STOP A for the before pictures. `ready/` holds the new near model with the proposed rows (`impact: 0.567`, not installed); Astra's painted pair (S6) is in `work/ready_astra/`, `work/before_claude/` and `work/astra_last/` the state before.

| | now | Astra |
|---|---|---|
| Body, near level | 11,944 triangles (limit 12,000), club 380 | 11,872 |
| Attack | 1.467 s, hit .567 s | 2.033 s, hit .767 s |
| Standing | 4.0 s | 2.0 s |
| Walk and run stride | 1.35 and 1.65 m | the same |

The export holds the near level only (`ONLY0=1`): far levels and shadows are built after the final review. The installed game model is a third one (impact .321).

Build order (`P` = this folder): `facefit.py`, `sections.py`, `head.py`, `headlow.py`, `hair.py` (head) / `plain.py`, `cloth.py` in Blender for tunic and skirt, `garment.py`, `gear.py` (cloth and things) / `hands.py`, `handlow.py` (hands) / `assemble.py` (writes `work/mesh.json`, `work/sculpt.npz`) / `ONLY0=1 export.py` / `blow.py C work/attack_claude.npz`, `fixclips.py` (writes `work/clips_claude.npz`, source is `work/approved.npz`, also `work/club_hang.npy`, which `blow.py` reads: run `fixclips.py` once more after `blow.py`) / `ONLY0=1 export.py`. The whole chain: `work/tmp/all.sh cloth`, about 8 minutes. Checks: `outline.py`, `headboard.py`, `thumbtest.py`, `look_check.py` (with `--turns "0,-12;25,-12;-25,-12;25,12"`, the limits of the game), `grasp.py`, `thickness.py`, `gaits_claude.sh`, `touch.py <clip>`, `fist.py`, `blow_numbers.py`, `scan.py`, `see_through.py`; pictures: `boards.py compare`, `films_claude.py`, `deathfilm.py`, `posedpics.py`, `stopa2_pics.py`, `fixpics.py`, `fixpics2.py`.

Paint, in this order: `freeze2.py` (UVs into `work/uv2/`), `bake2.py` (normal, fine relief, hidden places; hands in the pose of the stand, `palms.py`), `views2.py` (13 sets in 4 views, `work/repaint/`), `codex_repaint.sh <set>` (one picture per view into `references_repaint/`, brief `references_repaint/CODEX_BRIEF.md`), `project2.py`, `compose2.py` (merge and grade by `tune2.json`, writes `work/maps2/`), `pack2.py` (writes `work/near/`), `rows2.py` (proposed rows). From `compose2.py` on: `bash scripts/round.sh day faces tomb` with the game runs of `game.sh`. Judge colours in the game only: `scripts/gm.py` prints the brightness against the original sprite. More checks: `bump2.py` (direction of the normal map), `openings.py`, `turned.py`, `wax_probe.py`, `scripts/{legs,under,gapb}.py`; pictures: `look2.py`, ``scripts/{gb,pnt}.py`.

## Recognising the merchant at ten metres

1. A straight back and a large low belly, furthest forward just above the belt.
2. Both sides of the belly hang over the sloping grey belt.
3. Thick sleeves arc out and then hang almost vertically.
4. Brown-gold shoulder bands frame the shallow V and blue upright collar.
5. The flat grey cap sits low over short hair and exposed ears.
6. Round cheeks run into a stubbled second chin and wide neck.
7. Relaxed heavy hands hang open below small gold cuffs.
8. A little purse hangs by two tabs at his right front beside the loose belt end.
9. A club with a long thin handle hangs knob down at his right hip until the blow.
10. A broad rippling hem stops at mid-shin over turned-out soft boots.

## For the lead — regression case

The temple case summons 577–579 on 6d07.blv and requires three valid posed bounds.
A must measure 160–195 units high, B and C each within 1 unit of A. Target 177.1,
common scale 101.55 at 1.744 m, B/C referencing A. No clip names or timings in that assertion.
Live look ±25° yaw, ±12° pitch. Original impact .321 s on all three attack roles.

## S6 candidate (Astra, superseded)

The GLB pair and proposed binding of S6 are in work/ready_astra/. The B2 pair in
work/beforeB3/ supplies the frozen texels and the comparison. Read the
four-point review in ../opus_wave/lead_messages/mm6_mer1.md and the new
report, colour table and proof in review/stopB3/. The three daylight cheeks
measure 172.0–176.9 with R/G 1.30–1.31. Red wool measures 29.1. The GLB and
checksum checks passed, including all 2,121 frozen accessors. The four private
tours produced 12 pictures. The temporary game copy was removed. Nothing was
installed or staged.

Only the head skin colour and its normal map at LOD0 through LOD3, plus
the C wool ramp at each level, changed in the GLB. The saved paintovers
remain the source. Keep work/beforeB3/ for repeat builds. Use Head first,
then Far1 through Far3. The B2 two-sided preview flipped the normal on the
underside of a lip fold. stored.jpg now honours the single-sided materials
on all four levels. See mouth.jpg for both renderings of both GLBs and
game_lip.jpg for the in-game check at forced LOD2.

| File in ready/ | SHA-256 |
|---|---|
| mm6_mer1.glb | 4170ae4fedfb550a67c96867608668bd3de52bd49ecf47f369ec9a2e96812057 |
| mm6_mer1_club_astra.glb | a00af98674f908fa979d04dfb61a682bb75a5f17e213b73bda9429c8af645b9d |
| actors_rows.patch | ce3c6ae5fc89fc744b8eff952905c9a7547bede62ca2df3be46f625f40ddac4f |

## S5 archive

The B2 pair is in work/beforeB3/. The B pair for comparison is in work/beforeB2/.
The review tables and boards are in review/stopB2/. Start with colour.md for the
paired samples, grey_before.jpg and grey.jpg for the thumbs, and stored.jpg for
the appearance of the reduced heads with the normals in the GLB. report.md
lists the pictures and remaining faults. The checks confirmed the frozen UVs
and all 2,060 approved channel outputs. The shared visibility check found no
holes. The all-key sweep matched B, including three depth changes in folded
cloth with no background showing. LOD2 and LOD3 switch p99 are 1.9% and 15.1%
above installed. Only LOD3 exceeds the 10% comparison band.
The final private game runs produced 109 candidate pictures. The temporary
game copy was removed. Nothing was installed or staged.

| File in work/beforeB3/ | SHA-256 |
|---|---|
| mm6_mer1.glb | d75f5c23f0f8eecdef5ad97ac3bce2c4f8caef8725a1ae8d64c75d368e685141 |
| mm6_mer1_club_astra.glb | a00af98674f908fa979d04dfb61a682bb75a5f17e213b73bda9429c8af645b9d |
| actors_rows.patch | ce3c6ae5fc89fc744b8eff952905c9a7547bede62ca2df3be46f625f40ddac4f |

touchup.py applies the upper-lid and thumb edits in bind space. It checks the
thumb web in both the open hand and the grip. package.py carries those positions
and their shading normals through the original UV splits. It softens only the
head normals at the three far levels. The original bind input and UV files stay
unchanged. compose.py shades the same generated paint inputs as S4. Build Head
before Far1, Far2 and Far3. Each reduced head samples the first visible surface
from the corresponding side of the revised LOD0. Use the existing relief bakes.

## S4 archive

Stopped at STOP B on 26 December. Start with review/stopB/report.md for the faults
and picture index, reduction.md for level differences and runs.tsv for private captures.
All four levels passed the shared visibility check. The stricter all-key sweep found
three depth changes in folded cloth during Death and no exposed background.
The LOD2 and LOD3 switch p99 values exceed the installed baseline by 14.4% and 20.2%.

| File in work/beforeB2/ | SHA-256 |
|---|---|
| mm6_mer1.glb | 4bc0f2b7c349340ca67c4ab04491e33a30b4f2bc903d610c64e2a27d67bd19b2 |
| mm6_mer1_club_astra.glb | e3707aba9c213e14aff7c361c1eb23c3c6f4a2aec948e3e8ac18455a39d66cf3 |
| actors_rows.patch | ce3c6ae5fc89fc744b8eff952905c9a7547bede62ca2df3be46f625f40ddac4f |

The reviewed A3 skeleton has 103 joints including Club. The animation archive in
work/approved.npz holds all 2,060 translation and rotation outputs. The bind pose
Merchant_A4_bind is in millimetres, feet at z = 0, facing −Y. Use export/ as the
pre-paint geometry input. Use work/beforeB2/ for the S4 textured source pair and proposed rows.
Nothing has been installed. The native A/B/C palettes are 252, 253 and 770.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Merchant | 11872 | 3980 | 1580 | 886 |
| Shadow | 1190 | 990 | 596 | 346 |
| Club | 380 | 190 | 94 | 46 |

The armhole moves as one roll, with the bend below the last gold row. The lower
cheek narrows into a wider neck. Both edges of the blue collar now follow the nape.
The wood narrows before the cut knob. The accepted motion and hand geometry stay
fixed. The underside of the knob follows the ground contacts saved in work/ground.npy.
The post-paint visibility check led to one correction under the gold V. In package.py
the inner return ends above its base. This keeps every painted corner and face index.

## Round 3 construction archive

The A2 export reached 385.86 mm between left elbow and wrist on Hit 7. The bind length is
219.203 mm. See review/stopA3/wrists_A2.tsv. Elbow constraints after the two-link solve
stretched the bones. The old hand also ended 13 mm above the wrist. The new fit takes the
continuous MPFB forearm into the sleeve and blends from hand to forearm twist. Reproject
both links after elbow placement and again after the grip clears the keeper. The hand
and sleeve now settle together in Death. Compare wrists.tsv with the baseline.
Keep wrists_A2.tsv as a record of the previous export. It is not regenerated by review.sh.

A3 has 103 joints including the socket. Body levels use 11856 / 3980 / 1580 / 886 triangles.
The sculpt has 675874 vertices. The higher brim, revised face, sloping hair edge and
rounded collar appear beside the native views in review/stopA3/head.png. The doublet
and elbows have larger folds in the game mesh. The club hangs closer to vertical.
See recovery.tsv for the earlier front knee extension and hem.tsv for the back panel in Jog.

All 439 exported keys were checked on both sides. Forearm lengths span 219.20308 to
219.20312 mm. No sampled ray escaped from either hidden end on any colour level.
Both GLB and gait checks passed. The separate whole-body test flagged shoulder folds
at LOD2 and LOD3. See review/stopA3/report.md for the count and remaining visual faults.
shoulder_folds.jpg is a separate close-up from the final visibility investigation.
The lead film stays in work/film/lead/. No UV freeze or installation.

## Round 2 construction archive

S2 keeps the 16 first-round camera samples in work/tmp. The Doublet now contains both sleeves.
The labels R_Sleeve and L_Sleeve in the probes divide the one cloth at its two 14-edge openings.
The first five rows on each side form the raised binding. The wearer has a cheek control under Head,
a narrower neck trim, a belt return over the handle, a shorter lining and thinner boots.
The weapon is drawn at 5, contacts at 23 and returns at 55. The 1.65 m jog takes
20 intervals and the staggered fall takes 60. The weight transfer to the simplified levels
uses the part retained on each face by the reducer. In a first trial 12 rays found exposed
back faces at the neck in Death. Preserving the part during weight transfer fixed all
12 in the Death check. The first all-clip run then showed that very close fingers
could pick up weights from an adjacent finger. Reduced hands now take the influences
interpolated by the actual edge collapses. See review/stopA2/guide.md for the index.

The S2 pair used 95 joints including the socket. Body levels are
11878 / 3980 / 1580 / 884 triangles and shadows 1190 / 992 / 596 / 346.
The club uses 380 / 190 / 94 / 46. The sculpt including the club has 663906
vertices. There are 439 exported keys. The candidate passed both gait checks
with strides 1.35 and 1.65. The new strike reaches 7.7 head heights/s, on
the line within 6.4° from key 20 through 23. The proposed impact is .766667 s.
These are review values only. Nothing was changed in the game.

All 439 samples passed the arm, belt and boot edge checks. The thumb contacts both
fingers across all 51 grip samples. Peak Death cloth reversal fell from 56% to 1%.
All four levels are clear in Death. One isolated ray remains on the right hand
in Attack at LOD3. The detailed findings and unresolved visual issues are recorded
in review/stopA2/report.md. Stopped at A2 for lead review.

## Rebuilding the current round

Keep work/film/lead/ and the A to A3 reviews intact. The saved inputs include the
one-time archives work/approved.npz and work/ground.npy, the construction meshes
work/merchant.blend, work/mesh.json, work/sculpt.blend and work/sculpt.npz, Blender's
collapse results in work/levels.npz and the pair in export/. See scripts/a4.sh for
the pre-freeze sequence. Do not recapture the motion or repack work/frozen/. Each
of its six NPZs holds the face IDs, original vertices, corner UVs and material regions.
The unwrap script refuses to overwrite a saved layout. The recorded fills are in
review/stopB/uv_*.json. Each level comes directly from the weighted cage in levels.py,
with a separate continuous hem and a return at the bottom. In bake.py outer_robe()
uses ring and angular coordinates to find the original outer wool. Nearest surface alone
can choose the lining under the gold. Use the same coordinates in compose.py.
The doublet and hand weights follow edge collapses. The other weights come from the same part at LOD0.

The four paint cameras, Codex paintovers, fibre sheet, prompts and hashes live in
work/paint/. The generated pixels are inputs. Reuse those files for a repeat build.
The bake samples the detailed mesh by part and combines 36 occlusion rays per vertex
with curvature and tangent-space relief. compose.py projects the paintovers with
depth tests, then fills obscured cloth and skin from the saved samples. The maps are
in work/maps/. The mask controls wool only. See review/stopB3/ramps.json for the
three 16-stop linear ramps, and package.py for gains and shadow lift.

Run from the repository root, one job at a time. For packaging alone begin at
package.py. The game checks create a temporary copy in work/private_game/.
Remove that copy by its full literal path after all game checks.

```bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra
merchant_job() {
    LOCAL=1 "$P/../opus_wave/leadf_heavy.sh" mm6_mer1 "$1" env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1 "${@:2}"
}
# Reuse S4 bakes and frozen UVs, the B2 Body and Club maps and the B2 source pair.
merchant_job 10 bash "$P/scripts/b3.sh" Head Far1 Far2 Far3
merchant_job 6 bash "$P/scripts/game.sh" faces day tomb lip
merchant_job 6 bash "$P/scripts/b3_review.sh"
```

The original private settings had shadows off. The daylight and tomb shots keep
those settings with the quality selector at 3. The earlier B2 shot in game/shadow explicitly turned on the underlying renderer.
The baseline files under review/ingame/before* are existing captures. The same
private setup without the candidate mount supplied installed1 through installed3 at B.
Comparison renders use a shared software rasterizer. See review/stopB2/distances.tsv
for camera choices based on engine/model bounds. The installed model differs in
shape and animation. Comparisons across the two use normalized clip time.

## First-round notes retained for comparison

Profile controls and weights in scripts/shape.py, portrait.py, fit.py, fit_hand.py and skin.py.
11956 triangles after reducing the MPFB face, hands and garment rings, 94 joints including
the club socket, new 380 triangle knotted club with a straight grip. A short
shaft butt leaves room at the cuff. No UVs.

## Motion selection

Two takes per role on this body. work/<role>.jpg shows the two donor arm paths from front and side
with the fitted trunk and legs. The ID key is work/takes.json. The selected take is first in each pair.
In the fit, measured torso rotation, translation, ankle lift and arm arcs drive the underlying motion,
with contact targets and the native action layered on top. The wrist never takes a donor orientation.

| Role | Source | Choice over alternate |
|---|---|---|
| Standing | MM9 nobleman | Low hands, quieter than the LoMM priest's raised left |
| Walk2, Walking | LoMM priest | Modest trunk turn in a gown, less shoulder swing than MM9 nobleman |
| Jog, Running | MM9 nobleman | Smaller rear kick and lower elbows than LoMM nobleman |
| Fidget | LoMM nobleman | Side glance, redirect to pouch instead of both hands at neck |
| Attack | LoMM bandit | Shoulder-height sweep with a long exit, more readable than MM9 highwayman |
| Hit | LoMM priest | Left hand thrown up and weight sinks, less open than LoMM nobleman |
| Death, Dead | LoMM priest | Forward collapse with a reach, less lateral sprawl than LoMM nobleman |

GLB pair in export/. Provisional body levels 11956 / 3980 / 1580 / 888,
shadows 1190 / 990 / 596 / 346. Club 380 / 190 / 94 / 46. Export, FK and contact checks in
scripts/export.py, play.py and probe.py. First pass found sleeve penetration under the armhole,
small grip gaps, clipping boots and ungrounded death props. Second shell and clearance
pass done. At 24% from the crown the front width is .390 against .381 on the bitmap.
The satchel and hanging belt end now have separate joints for the fall, bringing the count
to 94. All seven unique motions clear the belly on the current fit. The right wrist now turns with a transported forearm frame. Both gait gates
passed, 177.122 standing units at scale 101.55, and 1412 living head turns. The first
edge checks found no arm crossings below the armhole, but boot shafts crossing the hem.
The drape solver now fits the garment around the moving shafts, and the hem turns round
the shins before he lands. Preliminary edge count after refitting is zero. The club lags
the elbow until key 23. The first LOD trials lost panels of the hem, so all provisional
levels now keep continuous rings. On receipt of the 05:30 addendum to Batch 6 the first form became a blocking study.
The final fit uses the CC0 MPFB adult male body (macro.json and dump_body.py, adapted from
mm6_natm_opus). fit.py starts from the weighted body and changes the cheeks, jaw, neck and eyes.
fit_hand.py uses MPFB finger joints and weights for the closed hands. skin.py closes cuts inside
the sleeves and coat. The rest of the anatomy is covered and omitted from export. The cut of the
clothes, boots and whole-body rig remain custom. grip_fit.py solved the bends used in motion.py
and grasp.py checks them in wrist coordinates. sculpt.py works from the same fitted MPFB control
skin and the garment quads. It adds relief on the forehead and cheeks, on the hand, at loaded seams,
elbows and boot tops, and at intervals down the robe. The sculpt has 666088 points with the club.
The new fall takes 45 intervals, the new film eight cells to a row. All 430 frames clear the doublet and the keeper, minimum 8.836 mm to the doublet.
The replacement hand brought finger joints ahead of the pelvis in construction order. The
scene and skeleton now select the actual pelvis (30). A hierarchy assertion and a byte comparison
confirmed all samples matched, and both gait gates and GLB checks passed. Visibility test flagged 2 / 4 / 1 / 2 rays at levels 0 through 3, all in Death at the robe fold.
The STOP A fault list, measured gates and absolute picture paths are in review/stopA/report.md.
The detailed per-clip tables are numbers.md, clearance.md and choices.md in the same folder.
S1 review received. See the 18 changes requested in the lead message.

S1 input review complete. Keep the native details above where the masters omit them.
The user's earlier instruction includes both head and hands. No installed body geometry as input.
