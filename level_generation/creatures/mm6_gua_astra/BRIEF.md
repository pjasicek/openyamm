# Astra brief: the MM6 New Sorpigal guard (gua), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and
textured 3D model of MM6's New Sorpigal halberd guard (`Guard A/B/C`, the town guards, lieutenants and captains) for
OpenYAMM, a Might and Magic 6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between
stages. User request (2026-12-18): build the guard the way the peasant woman `mm6_pfem_astra/` was built (user verdict
"very good"); the rig and clips are the MM9 GUARD skeleton and its animation set, as the installed guard already uses.
Make it as good as you can: it replaces a Meshy-modelled guard that is in the game now.

Your folder: `level_generation/creatures/mm6_gua_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md` (repository rules: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start,
   no commits, no edits outside `<P>`).
2. **Your own previous project, the template:** `level_generation/creatures/mm6_pfem_astra/` (`README.md`, `BRIEF.md`,
   `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`). Reuse your scripts and methods freely (copy them
   into `<P>/scripts/` and adapt); read the lead reviews there, because their gates apply here from the start (see
   "Gates carried over" below). Research: `mm6_pfem_astra/research/AGENT_BLENDER_HUMANOID_PIPELINES.md`.
3. The house playbooks: `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (this route),
   `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand gate, feet, timing), `CLAUDE_CREATURE_TEXTURES.md`
   (one shared texture set + region mask + per-tier ramps from the native palettes, separate 1K head set),
   `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. **The installed guard and its history** (what to keep, what to beat):
   `level_generation/creatures/mm6_gua_rebuild_claude/README.md` — read all of it, including Follow-up 5. It is a Meshy
   Smart Topology body put on the MM9 GUARD skeleton with MM9's clips, MPFB hands grafted on, and a long list of
   post-fixes. Its clip chain (`scripts/clips_mm9.py`, `finger_keys.py`, `skirt_keys.py`, `helper_keys.py`,
   `hand_rest.py`, `pole_clear.py`, `dead_hold.py`, `followup5/hem_follow.py`, `followup5/attack_grip.py`,
   `followup5/halberd_roll.py`, `followup5/band_seat.py`) solves the halberd grip, the hem and the wrist; read them for
   the solved problems and reuse what fits, but do not reuse its meshes. Also `mm9_guard_claude/README.md` (the MM9
   guard: skeleton, clip list, handedness, skirt hinges, half-joint helpers).

## Inputs

- **HD masters (design authority), in `<P>/references_hd/`:** body `00_three_quarter.png` (A-pose, about 35° arms),
  `01_front.png`, `02_back.png`, `03_left.png` (camera on HIS left: he faces image-left), `04_right.png`; head
  turnaround 1254² `06_head_front.png`, `07_head_three_quarter.png`, `08_head_left.png`, `09_head_back.png`,
  `10_head_right.png`. Transparent backgrounds; use the alpha as silhouettes. These are the gated masters of the
  earlier guard projects (`CODEX_BRIEF_body_and_head.md` records how they were made). The masters show **closed
  fists** gripping an invisible pole: model the hands relaxed and slightly curled as in pfem (fingers are rigged), and
  use the masters' fists only as a reference for knuckle and thumb shape when the hand is closed.
- **Original sprites (identity authority):** `level_generation/creatures/mm6_gua/native/` (`guasta*` standing front …
  back, `guawal*` walk, `guaatk*` attack, `guafid*` fidget, `guawin*` hit, `guadth*` death) and
  `mm6_gua/native_variants/*_748|749|750.png` (the three tiers; palettes `assets_dev/worlds/mm6/textures/pal748.act`
  etc.; the installed binding uses 748/749/750 for A/B/C — confirm per the playbook, quick start step 1).
  Note what the sprites show that the masters soften: the mail is a short-sleeved hauberk to mid-thigh with a split at
  the front, the sleeve cloth shows as a coloured band at mid upper arm, bare forearms, the right hand carries the
  halberd low at his side, the left hand hangs open.
- **Halberd:** keep the approved MM6 halberd `assets_source/worlds/mm6/models/mm6_gua_halberd.glb` (read only; copy it
  into `<P>/work/` for your scenes). It attaches to the skeleton's `Xbase` joint; the installed binding and the
  rebuild's `place_halberd.py` / `halberd_roll.py` tell you its frame (crescent blade leads the blows, not the back
  spike).
- **Rig and clips:** the MM9 GUARD body and clips, handedness-corrected:
  `level_generation/creatures/mm9_guard_claude/source/g1/guard1_true.glb` (35 joints `Bip01 *`, weapon chain
  `Xbase` > `Xmid`, clips stand, walk, run, fidget1, Hattack1, Hattack2, wince1, die1, and more). The installed guard
  kept MM9's joint names and rest rotations and only translated the joints to its body, so MM9's local rotations play
  unchanged; do the same unless you find and justify something better. Add 15 finger bones per hand (3 per digit),
  hinge chains for the mail skirt (front split: left/right front, sides, back; at least six chains as the rebuild,
  more joints per chain if the hem needs them) and the half-joint helpers (`UpperArm_H`, `Forearm_H`, `Thigh_H`,
  `Calf_H`) if you keep them. Never commit library clips; the export carries only our role clips.

## Deliverables and engine contract

The runtime is already bound to this contract by `assets_dev/worlds/mm6/models/actors.yml` (Guard A/B/C) and the
regression case `mm6_gua_actor_models_bind_new_sorpigal_guards` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`
(read it). Keep it, so the install is a drop-in:

- `export/mm6_gua_astra.glb`: one skinned body mesh node named `Guard` (plus its separate head material set), metres,
  +Z up in Blender, facing −Y, feet on z = 0, armature at rest = bind pose, clips start at t = 0 at 30 fps, the
  `Xbase` joint present, three LODs below LOD0 plus shadow LODs (`lod_repair_claude` chain, as pfem stage 4).
- Clips (exact names and durations, ±0.01 s): `Standing` 1.7 (loop), `Walking` 1.0 (loop), `Walk2` 32/30 (loop: MM9
  walk with leg amplitude ×1.3 — the game walk), `Jog` 0.6 (loop: MM9 run ×0.83 — the game run), `Running` 0.5
  (loop: MM9 run, the sprint), `Fidget` 2.0, `Attack` 25/30 (Hattack1 slowed ×1.3; impact time reported), `Attack2`
  29/30 (Hattack2 ×1.25), `Hit` 0.9 (wince1), `Death` 1.9 (die1), `Dead` 1.0 (corpse hold). If you find that one of
  these should change (a better source, a timing fault), report it to the lead instead of changing it. Report stride
  lengths (Walk2, Jog, Running) measured from planted feet; the lead re-measures with `gait_gate.py`.
- The halberd in his RIGHT hand in every clip, held as the installed guard holds it (standing: upright, butt on the
  ground, fist round the shaft; attacks: both hands on the shaft in the grip windows). Fists closed ON the shaft: no
  finger through the shaft, no gap of air between palm and shaft (the rebuild's `grip_gate.py`).
- Material variants `gua_a`, `gua_b`, `gua_c` via `KHR_materials_variants` on every primitive, made from ONE shared
  body texture set and ONE head set, each with a region mask and per-tier ramps measured from each tier's native
  pixels: six recoloured materials in all (body and head × three tiers). What changes per tier (look at the native
  variants yourself): the sleeve cloth (blue / green / red), the trousers (teal / green / dark red-brown), the mail
  tint (bright copper / darker); skin, helmet steel and brass, belt and shoes stay. The installed ramps
  (`mm6_gua_rebuild_claude/textures/gua_ramps.json`) were approved; start from them.
- Budgets: LOD0 ≤ 12,000 triangles (a ceiling: reduce while eyes, hands and silhouette survive), ≤ 110 bones incl.
  fingers, chains and helpers, ≤ 4 influences per vertex. Textures: body 2K colour + 1K normal/ORM + 1K region mask;
  head set 1K.
- `work/gua_astra.blend` (editable master), `scripts/` (everything rebuilds from scripts; `rebuild.sh` replays the
  chain), `review/` (pictures and gate reports), `NOTES.md`. **Do not install** into `assets_dev/` or `assets_source/`
  and do not edit `actors.yml`: the lead installs.

## The character

A sturdy town guard about 1.80 m (measure the masters and the installed guard's standing height; report both):
- **Helmet:** rounded iron spangenhelm with brass rim band, brass crest and cross strips, brass rivets, a nasal bar.
  Clean metal geometry: rim and strips as raised bands, rivets as small domes (or normal-map detail if the budget
  needs it), the nasal bar a real bar standing off the face.
- **Mail coif / aventail:** bronze mail hanging from the helmet rim all round, covering chin, mouth and neck; only the
  eyes, brows and nose bridge show through the face opening. It drapes onto the shoulders over the hauberk collar.
  Mail is a texture and normal detail on a smooth shell with a little thickness at its rims, not modelled rings.
- **Face window:** the only skin of the head. Eyes with lids and a brow ridge under the helmet rim, the nose bridge
  under the nasal bar, cheekbone tops. It is small in game but it is what the player reads: do it to the standard of
  the pfem face (eye loops, real eyeballs or convex eye surfaces under lids). No hidden face under the coif beyond a
  thin margin.
- **Hauberk:** bronze/copper riveted mail shirt, short sleeves to mid upper arm, hem at mid-thigh with a front split
  (and side splits if the masters show them), a V/round collar under the coif. Belted at the waist; below the belt it
  is a skirt that must move with the legs (see stage 2).
- **Sleeves:** coloured cloth tubes (tier colour) showing below the mail sleeves to just above the elbow, seated on the
  arm (the installed guard's cuffs stood off the arm).
- **Arms and hands:** bare muscular forearms, real male hands (knuckles, nails, thenar pad, five separate fingers),
  wrists with a clean loop, no cut or sliver where hand meets forearm.
- **Belt:** wide brown leather belt with a brass buckle, rigid on the pelvis.
- **Trousers:** loose cloth trousers (tier colour) to the ankle, a few large folds; cloth reads behind the front split.
- **Shoes:** brown leather ankle shoes with a sole and a heel.

## Stages (stop at the end of each stage and report; the lead reviews before you continue)

### Stage 1 — Model (no rig, no textures yet)
Model him in Blender to match the masters, in an A-pose (arms about 35° as `00`), fingers relaxed and slightly
curled, legs slightly apart, facing −Y. Your method (pfem's scripted modelling, MPFB2 for body, hands and feet then
reshaped, sculpt by script, a mix). Clean, animation-ready topology: quads where it deforms (loops at shoulders,
elbows, wrists, knuckles, knees, hips, waist, neck, eyelids), one closed skin shell for what skin shows, garments as
their own shells with no hidden geometry beyond a thin margin (legs under the trousers are not needed; the torso under
the hauberk is not needed except as the garment's own thickness), no non-manifold edges, no interior faces.
- **Gate S1 (numbers):** body silhouette IoU against each master's alpha (front, back, left, right; bounding-box
  aligned) ≥ 0.90 per view; head IoU against 06/07/08/10 ≥ 0.93; landmarks per head view ≥ 20 (helmet rim corners,
  crest top, nasal bar tip and width, eye corners, lid apices, brow peaks, coif lower edge front and sides, coif
  shoulder line) with max error ≤ 2.5 % of head height, and a feature-line overlay (master edges drawn over the clay at
  the same camera); triangle count by part; non-manifold / zero-area / inside-face counts; symmetry error.
- **Hands gate:** the finger-separation test (each of the ten tips in its own component after cutting the base rings);
  finger length ratios against a real male hand; close-ups of back, palm and side of each hand. Also a **trial fist**:
  pose the hand round a 3.8 cm cylinder at the halberd's shaft diameter (measure it from the halberd GLB) with a
  temporary armature and render it: knuckles, thumb over the index, no finger through the cylinder. The guard's hands
  spend most of the game closed on the shaft, so the closed hand must look good, not only the open one.
- **Look:** clay renders (neutral grey, soft key + fill) front, back, both sides, three-quarter; head close-ups front,
  three-quarter, profile, back; both hands close-up open and in the trial fist; the halberd placed in the right fist
  in a quick standing pose; an overlay of each master at 50 % over the matching render. Inspect them yourself at full
  size and fix what is wrong before reporting. Also a side-by-side of your clay against a render of the installed
  `assets_source/worlds/mm6/models/mm6_gua.glb` at the same camera.

### Stage 2 — Rig and animate
- Skeleton: MM9 GUARD (joint names and rest rotations as `guard1_true.glb`, joints moved to your body) + fingers placed
  from your knuckle lines + skirt chains + helpers; deform-only bones in the export, `Xbase`/`Xmid` kept.
- Weights: label parts first (skin, helmet, coif, hauberk, sleeves, belt, skirt, trousers, shoes), then rules per part
  (helmet rigid on the head, coif on head/neck/upper spine without tearing at the shoulders, belt rigid on the pelvis,
  skirt by its chains blended to the thighs, sleeves follow the upper arm, trousers by legs with clean knees).
  Forearm twist.
- Clips: the contract list above from MM9's clips. Then the solved problems of the installed guard, each re-solved on
  your body: fist closed on the shaft in every clip; the left hand onto the shaft in the attack grip windows
  (Attack 0.20–0.54 s, Attack2 0.27–0.49 s, eased; rebuild's `attack_grip.py`); wrist turn shared with a forearm roll
  where Hattack1 twists the hand (no candy-wrapper); the crescent leads the blows; in Standing and Fidget the left hand
  hangs beside the hem, not in it; the hem follows the thighs in the gaits (no bell, rebuild's `hem_follow.py`).
- **Gates:** the playbook's arm and hand gate on every clip (G4 stretch, G5 fingers, G6 contacts: hands never inside
  body, skirt or shaft; floor ±2 cm; jerk); `grip_gate.py` (inside shaft ≤ 0.2 cm, wrap); skirt gate (no leg outside
  the mail skirt in any frame of any clip, sampled at half frames); contacts sampled at half frames in every clip
  (hands, legs, garments, halberd vs body: zero penetrations, list any you accept with the reason); Death and Dead lay
  the skirt down without showing its lining or cut geometry from nine eye-level views at 3, 4 and 5 m; clip durations.
- **Look:** clay renders of each clip (6-frame contact strip front and side at the party's eye height, halberd
  attached) and a turntable of Standing; inspect them yourself.

### Stage 3 — UVs and textures (Meshy)
- Geometry and weights final first. Clay close-up of head, helmet and hands before UVs (removing parts must stay
  cheap). UVs with `uv_atlas.unwrap` (head set separate and denser); `texture_quality.py` (atlas ≥ 65 %, stretch p90
  ≤ 1.5, fragments ≤ 3 %); freeze the layout.
- Meshy: claim the workspace first —
  `python3 tools/creature_workspace.py claim --project <P> --identity mm6:gua_astra --owner astra --state
  creature_3d_progress.json --budget 60` — and use `./tools/run_creature_meshy.sh --project <P> --state
  creature_3d_progress.json --token <T> submit|poll|download ...` with request JSONs in `<P>/requests/` (templates in
  `mm6_pfem_astra/requests/`). Body retexture and head retexture: `ai_model: meshy-7`, `enable_original_uv: true`,
  `enable_pbr: true`, `texture_resolution: "4k"`, `multiview_image_urls` from the masters (body: 01, 03, 02, 04; head:
  06, 08, 09, 10). The mail must read as riveted rings (the installed coif came back as smooth leather: say "riveted
  bronze chain mail rings" in the prompt and check the result; a tiling mail normal/detail layer in the paint step is
  allowed if Meshy smears it). Credits: 60 at most; no other paid Meshy jobs without asking the lead. Release the
  claim at the end. HTTP 402 means the plan lapsed: stop and report.
- Post: 4K → 2K once, region mask and ramps for the three tiers, AO bake, gentle grade, `gutter_fill.py` last;
  `texture_quality.py` on body and head sets before export. ORM per the textures doc; helmet steel and brass may be
  metallic, mail moderately metallic.
- **Look:** lit renders of all three tiers (front, three-quarter, back), head and hands close-ups, compared with the
  masters and the native tier sprites side by side.

### Stage 4 — Runtime GLB and review
Export with the contract above, LODs (`lod_repair_claude`), variants, floor audit (`claude_shared/floor/floor_audit.py`
with a scratch binding), a review viewer with the halberd attached (pfem's `review/viewer/`; check with
`claude_shared/check_viewer.mjs`), `NOTES.md`. **No install.**

## Gates carried over from pfem (the lead had to add them there; they apply from the start here)

- Passing numbers do not mean a good model: look at every full-size render next to the master before reporting.
- Smooth closed shells, adjacent-face dihedral ≤ 35° on smooth surfaces (helmet dome, coif, trousers), sharp edges only
  at deliberate creases (helmet rim, strip edges, belt).
- Hands with whole digits in close-ups; finger-separation test.
- Every clip sampled at half frames for contacts.
- Trust the house stride measurement (`claude_shared/postprocess/gait_gate.py --candidate`) over your own.

## How to work

- Blender 5.3.1 is `/snap/bin/blender`. Script everything into `<P>/scripts/` and run headless:
  `tools/heavy.sh 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python
  <script> -- <args>`. MPFB2 is installed for Blender 5.2's extension path
  (`BLENDER_USER_EXTENSIONS=$HOME/.config/blender/5.2/extensions`, see `mm6_pfem_rebuild_claude/scripts/mpfb_arm.py`).
  Never start a GUI Blender on the MCP port 9876 and never close a Blender you did not start.
- Python venvs for the UV/texture tools: `level_generation/creatures/claude_shared/*venv/` (TEXTURE_QUALITY_PASS.md
  "Environments").
- Look at every review picture yourself at full size before you call a step done. Numbers first, pictures to confirm.
- Fix causes and replay the chain; never hand-patch an export.
- At the end of each stage write a short `review/STAGE<n>_REPORT.md` (what you did, the gate numbers, the review
  pictures, open problems) and stop.
