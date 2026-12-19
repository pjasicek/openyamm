# Astra brief: the MM6 chain fighter (figc) with axe and shield, built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D
model of MM6's chain fighter (`FighterChain A/B/C`: Fighter, Soldier, Veteran, monsters 535–537) for OpenYAMM, a Might and Magic
6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. It replaces a Meshy-modelled fighter
that is in the game now: solid but blocky, with smooth grey limbs and a flat tabard. Build him the way you built the New Sorpigal
guard (`mm6_gua_astra/`) and the peasant woman (`mm6_pfem_astra/`). In the game he can stand beside both.

Your folder: `level_generation/creatures/mm6_figc_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md` (repository rules: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, kill your own
   helpers on every exit path, no commits, no edits outside `<P>`).
2. **Your guard project, the template:** `level_generation/creatures/mm6_gua_astra/` (`README.md`, `BRIEF.md`, `NOTES.md`, all four
   `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`). Copy and adapt your scripts. Every fault listed in those lead reviews
   counts as a gate here from the start: do not make them again. For the face also `mm6_pfem_astra/` (head reviews).
3. House playbooks in `level_generation/creatures/`: `CLAUDE_ASTRA_BLENDER_ROUTE.md`, `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates
   G1–G7, arm and hand gate, feet, timing), `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. The installed fighter's history, for solved problems only, **no mesh from there**: `mm6_figc_codex/README.md`, `ANIMATION_STUDY.md`
   and `integration/playbook_notes.md` (grips, gear drops, contact tests), `gait_rollout_20261031/h01/README.md` (Jog and Sprint).

## Inputs

- **HD masters, `<P>/references_hd/`:** body `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HIS left: he faces
  image-left), `04_right` (he faces image-right); head `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`,
  `10_head_right`. Use the alpha as silhouettes. `references_hd/inputs/` holds older material: do not use it, its side views are mirrored.
- **Original sprites, identity authority:** `level_generation/creatures/mm6_figc/native/` (`figcsta0–4` standing front to back,
  `figcwa*` walk, `figcat*` attack, `figcfi*` fidget, `figcwi*` hit, `figcde*` death) and `native_variants/*_212|211|210.png` for tiers
  A, B, C. Where master and sprite disagree, ask yourself what the sprite shows and report it.
- **Axe and shield, approved by the user, unchanged:** `assets_source/worlds/mm6/models/mm6_figc_axe.glb` and `mm6_figc_shield.glb`
  (read only; copy into `<P>/work/`). They mount on the joints `Axe` and `Shield`. Another monster uses the same two files, so their
  frames and files stay as they are; you place the joints.
- **Installed model** `assets_source/worlds/mm6/models/mm6_figc.glb` (read only): joints, clips, grips, height and timing.
- **Motion library** `anim_library/` (Mixamo and the humanoid set, local only, never commit or copy clips out of it into a tracked file).
- **The game today:** `review/ingame/before/` and `before_fight/`.

## Deliverables and engine contract

Bound by `assets_dev/worlds/mm6/models/actors.yml` (FighterChain A/B/C). Keep it, so the install is a drop-in:

- `export/mm6_figc_astra.glb`: one skinned body mesh node named `FighterChain` plus its head material set, metres, facing −Y in Blender,
  feet on z = 0, rest = bind, clips from t = 0 at 30 fps, three LODs below LOD0 plus shadow LODs (as your guard export).
- **Joint names of the installed skeleton** (`B_Pelvis`, `B_Spine`, `B_Spine1`, `B_Spine2`, `B_Neck`, `B_Head`, `B_L_*`, `B_R_*`, fingers,
  twist joints, `Axe` under the right hand, `Shield` under the left). Add what you need: half-joint helpers, tabard chains, one or two
  joints for the sword. At most 110 joints, at most 4 influences.
- Standing height from floor to the top of the helmet dome (without horns) as installed: the binding scale is 126.027899, offset
  −1.512415. Measure the installed Standing the same way and match it within 0.5 %.
- Clips, exact names and durations ±0.01 s: `Standing` 3.0 (loop), `Walking` 0.8 (loop), `Jog` 0.78 (loop), `Sprint` 0.6 (loop),
  `Running` 0.733 (loop), `Attack` 1.5 with the blow landing at **0.85 s**, `Hit` 0.5, `Fidget` 2.833, `Death` 3.633, `Dead` 1.0.
  Strides in the binding: walk 1.783 m, Jog 3.0072 m, Sprint 3.798 m. Keep them (the lead measures with `gait_gate.py`).
- Material variants `figc_a`, `figc_b`, `figc_c` on every primitive, from ONE body texture set and ONE head set, each with a region
  mask and per-tier ramps. `Axe` and `Shield` pick up the same variant names.
- Budgets: LOD0 ≤ 12,000 triangles, body 2K colour + 1K normal and ORM + 1K mask, head set 1K. The axe and shield add 1,152.
- `work/figc_astra.blend`, `scripts/` with a `rebuild.sh` that replays everything, `review/`, `NOTES.md`. **Do not install** and do not
  edit `actors.yml`: the lead does that.

## The character

A tall, broad professional soldier, about 1.76 m to the dome: heavy shoulders, real waist, long legs. Not a barrel and not a toy.

- **Helmet:** iron, rounded dome slightly higher at the back, cheek plates down to the jaw, the opening spectacle-shaped round the eyes and
  open down the middle over nose, mouth and chin. A ridge strip from the nape over the crown into a nasal bar that stands off the face. Two
  horns on round sockets at the temples, out and then up, round in section, tapering to a point. Rim with thickness; the inside is dark.
- **Face:** visible from brow to chin, so it carries the model. Standard of the pfem and pman faces: eye loops, convex eyes with round irises
  partly under the upper lid, calm level brows and mouth, nose with wings, lips with volume, cheeks going back under the plates, real jaw and
  chin. Looks ahead, alert, not angry. No hidden head beyond a thin margin.
- **Mail collar:** high round the neck under the chin, dropping to the chest between the shoulder plates and onto the upper back. It hangs and
  lies on the body.
- **Shoulder plates:** two large sloping steel plates that reach out past the arms, higher at the neck, with an uneven lower line as in the
  sprite. They have thickness, a border band of dark leather all round (a tier colour) and a thin cloth edge below. Curved in both directions,
  not a flat roof and not a cape.
- **Mail sleeves** to the elbow, with the arm's form under them and a few soft sags. Mail hose on the legs with the same mail, seen at the hips,
  inner thighs, behind the knees and at the backs of the thighs.
- **Tabard:** sleeveless cloth over the mail, HIS right half ochre and left half red, front and back. Fitted at chest and waist, gathered at
  the belt, then a front and a back panel to just above the knee, open at both sides. Real cloth: folds start at the belt and at the armholes,
  run diagonally and unevenly and fade out; hems are whole, with a little thickness and a narrow dark binding. A flat embroidered grey serpent
  on the chest, centred over the colour split (texture only).
- **Belt** of dark leather with a small iron buckle, and below it a narrow lilac-grey **sash**, lower on his left.
- **Sword** at his left hip: pommel, grip, cross-guard, slim pale scabbard with brass tip, slanting down and back. Its own joint, with a small
  lagging swing; it never passes through the legs, tabard, shield or floor.
- **Arm and leg plates:** bracers from wrist to elbow, thigh plates on the front, knee cops with a ridge and a point, greaves with a shin ridge,
  articulated sabatons with sole and heel. All with rolled or dark-banded edges (tier colour), straps and buckles behind, small round
  rivets. Plates are rigid and sit on the limb without floating. This is where the old model looked blocky: give each plate its curvature,
  a clear edge and a shadow gap to the mail behind it.
- **Hands:** bare, real male hands: knuckles, nails, palm pads, five separate fingers. The right one closes on the axe handle (radius about
  11.5 mm), the left one on the shield grip (about 11 mm).

**Tiers** (check each against the native variants): A ochre and red, trims dark olive-brown. B both halves red (right slightly lighter),
trims deep maroon. C orange and purple, trims dull old gold. The shoulder plates' thin cloth edge: red, dark red, purple. **Steel is the same dull
mid-grey on all three tiers: the user decided that; never bright, never tinted.** Skin, mail, belt, horns stay the same.

## Stages (stop at the end of each and report; the lead reviews before you go on)

### Stage 1 — Model (no rig, no textures)
A-pose as master `00`/`01`. Clean, animation-ready topology; quads where it bends; garments and plates are their own closed shells with no hidden
geometry beyond a thin margin; no non-manifold edges, no interior faces. Plate backs that nobody sees stay out, plate rims have thickness.
- **Numbers:** silhouette IoU ≥ 0.90 per body view and ≥ 0.93 per head view; at least 25 head landmarks per view (opening corners, nasal bar tip and
  width, horn base and tip, eye corners, lid apices, brows, nose wings, mouth corners, chin, cheek plate corners), largest error ≤ 2.5 % of head
  height, feature-line overlays; triangles by part; non-manifold, zero-area and inside-face counts.
- **Hands gate:** finger-separation test, finger length ratios, close-ups of back, palm and side; trial grips on the real axe handle and the
  real shield grip with a temporary armature: fingers wrap, none inside the shaft, no air under the palm, thumb over the index finger.
- **Look:** clay renders of all ten master views, each with a 50 % overlay; head close-ups; both hands open and closed; knee, sabaton, shoulder
  plate and sword close-ups; a quick standing pose with axe and shield placed as in `figcsta0`; a line-up at the same scale with
  `mm6_gua.glb`, `mm6_pfem.glb` and the installed `mm6_figc.glb`. Look at each at full size and fix what is wrong before you report.

### Stage 2 — Rig and animation
- Weights by labelled part: helmet rigid on the head; collar on neck and upper spine, sliding, not tearing; shoulder plates on the clavicle
  with a share of the upper arm, never through the neck, helmet or arm and not riding up to the ears; plates rigid on one segment; mail
  bends between them; belt rigid on the pelvis; tabard panels on chains that follow the thighs.
- **Clips.** Take the installed motion as the start and improve where it is weak:
  - `Standing`: like `figcsta0`. Weight on both feet, feet about hip width, not a wide stance. Shield in front of his left side, upper arm near
    the body, elbow bent, face of the shield forward. Today the arm swings out straight to the side: wrong. Axe low in the right hand, head
    forward, as `figcsta1`/`2`; from the front the blade must be readable. Small breath and weight shift.
  - `Attack`: like `figcat*`: the axe goes up beside his right shoulder, then a chop down and across in front, the shield stays up at his
    left and opens just enough. Today it is a flat slash that goes through his own shield. Candidates: `mixamo/Standing Melee Attack Downward`,
    the `Sword And Shield Slash` and `Attack` clips, `humanoid_set/Armed-Shield`. Cutting edge leads, fastest towards the target at 0.85 s.
  - `Hit`: like `figcwi*`: he ducks behind the shield. `Fidget`: a guard's small business (looks round, resettles shield and axe).
  - `Death`: falls backward as in `figcde*` and lies on his back; axe and shield leave the hands and come to rest flat beside him within about
    1 m, on the floor, not through him. `Dead` holds the last pose: a body that lies heavily, knees and arms down, tabard laid over the thighs.
  - `Walking`, `Jog`, `Sprint`, `Running`: today's legs and strides; shield carried in front of the left side, axe clear of leg and tabard.
    Never use the clip `RelaxRunForward` (user).
- **Gates:** the playbook's arm and hand gate on every clip; zero penetrations at half frames among axe, shield, sword, arms, body, tabard
  and legs (list any you accept, with the reason); both grips in every clip until the drop; blade test (edge leads, speed, direction); floor
  ±2 cm; head turned 60° and tilted 35° on top of Standing; Death and Dead from nine eye-level views without a view into empty cloth;
  no pops between Standing and the one-shots.
- **Look:** contact strips of every clip, front and side at the party's eye height with axe and shield, a turntable of Standing, close-ups of
  shoulders, elbows, knees and hands in pose, seen from behind too.

### Stage 3 — UVs and textures (Meshy)
- Geometry and weights final first. UVs as for the guard (`uv_atlas.unwrap`, atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 %), then frozen.
- Meshy: claim with `python3 tools/creature_workspace.py claim --project <P> --identity mm6:figc_astra --owner astra --state
  creature_3d_progress.json --budget 60`, then `./tools/run_creature_meshy.sh` as for the guard: one body and one head retexture, meshy-7, 4K,
  original UVs, PBR, body views 01, 03, 02, 04, head views 06, 08, 09, 10. A second draw only for a clearly broken paint. 60 credits at most.
  HTTP 402: stop and report. Release the claim at the end.
- Paint step: reuse your mail (`mail.py`, `far_mail.py`) as a neutral dark steel mail, the same rings on collar, sleeves and hose. Steel dull,
  worn, with fine scratches and darker recesses, no mirror, no smooth plastic. Cloth with weave and fold shading. Skin one colour on face and
  hands, no painted frown, light stubble. Horns with growth rings. Serpent emblem crisp and centred.
- Masks and ramps: right cloth, left cloth, trims, thin cloth edge. Steel outside the tier masks. Check that tier colours also cover hem insides.
- **Game light is darker than your renders.** Values of the installed model in the game (Rec.709 luma, `before/01-close.png`): shoulder steel
  about 96, sleeve mail 46–64, ochre 82, red A 28, red B 37 right and 19 left, orange 86. Aim there or slightly above, never below.
- **Look:** Standing with gear, three tiers, front, three-quarter and back, close-ups of head, hands, knee, tabard and shoulder, and a row at 3, 6
  and 12 m beside the installed fighter and the guard in the same light.

### Stage 4 — Runtime GLB
As the guard's stage 4: LODs with `lod_repair_claude`, area-averaged mail in LOD2 and LOD3 with LOD0's mean kept, variants, winding check, floor
audit on scratch bindings, `gait_gate.py --candidate`, reimport check, a viewer with axe and shield on their joints, `NOTES.md`, and a list of
binding values that must change (best: none). **No install.**

## How to work

- Blender 5.3.1: `tools/heavy.sh 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python <script> -- <args>`.
  Never start a GUI Blender and never close one you did not start. Run independent renders and checks side by side where the memory cap allows.
- Passing numbers do not mean a good model. Open every review picture yourself at full size beside the master and the sprite.
- Fix causes and replay the chain; never hand-patch an export.
- End each stage with `review/STAGE<n>_REPORT.md` (what you did, gate numbers, pictures, open problems) and stop.
