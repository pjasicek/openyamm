# L8 worker brief: Plague Zombie (Rise of Baa 774, Maestro xm1231), V route

You build the Plague Zombie for lane L8. You report to L8 (not the user, not the orchestrator). L8 installs, writes the
binding and the composite viewer row; you build, gate and document. Read this whole file first.

## Rules (all from the user, none optional)

- Never run git commands. Install nothing (`tools/install_model.py` is L8's). Never edit `assets_dev`, `assets_source`
  or another project's files; read them only. Every file you write stays in the repo, in
  `level_generation/creatures/rob_zombie_claude/tier_c/` (never /tmp; the scratchpad only for throwaway command files).
- Shell: one simple command per call with absolute paths; no `cd X && ...`; multi-step work and all Python in script
  files you write first (`tier_c/scripts/`), run as `python3 /abs/script.py` or `bash /abs/script.sh`; no `rm` on
  relative paths or globs; kill only PIDs you started and checked with `ps -o pid,ppid,cmd -p <pid>`.
- Heavy jobs (every Blender run, any big numpy bake) through
  `/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 <command...>`.
  Blender only headless through `tools/run_creature_blender.sh`; never the Blender MCP.
- Meshy: only through `tools/run_creature_meshy.sh`, `python3 tools/creature_meshy.py balance` before each job, each
  job with a request JSON in `tier_c/requests/` and its receipt kept. Approved spend: the body retexture (10 credits)
  and at most 20 credits for helmet and boot paint. Anything more (a second body draw, a Smart Topology) needs L8's OK:
  stop and report instead. Project lease: identity `engine:rob_zombie`, owner `rob_L8`, token
  `4c153d8fe8f944efa1fd11a404328a7b` (pass as `--token` / `CREATURE_3D_TOKEN` where a tool asks).

## Read first

- `rise_of_baa/ORCHESTRATOR.md` §4.3 (V), §4.4 (R retexture settings), §4.6 (UVs and paint), §4.7 (gates).
- `claude_shared/TEXTURE_QUALITY_PASS.md`; `CLAUDE_CREATURE_TEXTURES.md`; `CLAUDE_HUMANOID_NPC_PLAYBOOK.md`, its
  "Arm and hand gate"; `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md`.
- **Reference route: `rob_soldier_claude/README.md` and its `scripts/`** (lane L6, same job kind on an installed
  base): body UV re-lay, Meshy retexture request, `compose_tier.py` (4K→2K once, grade), regions from the new paint,
  `finalize_maps.py` (gutter fill last), `apply.py` (LOD1 projection, far-LOD map transfer), `build_glaive.py` (a prop
  built from its own master image, 0 credits), `grip_gate.py`, `arm_hand_gate.py`. Reuse by copying into
  `tier_c/scripts/` (never edit theirs).
- **The base: `mm7_m438_claude/README.md`** (MM7 zombie): rig (B_* bones), the right-arm stump (the right forearm ends
  9 cm below the elbow; `B_R_Hand` and the right finger bones exist at full forearm length and carry no weight), the
  stump bone shafts, `make_forearm.py` (the left forearm + hand mirrored: the same geometry you need), the left fist
  grip solve (`grip_solve.py`, `apply_grip.py`), `prop_clear.py`, `arm_clear.py`, `g6_prop.py`, clips and their
  sources. Its `work/` blends are gone: start from the GLB.
- `rob_zombie_claude/README.md` (tiers A/B, installed) and the masters' reviews
  `rob_zombie_claude/references_hd/reviews/round2/r1.md`, `r2.md`, `r3.md`.

## Inputs

- Base: `assets_source/worlds/mm7/models/mm7_m438.glb` (sha256 a375a76f…6677), read only. Copy it to `tier_c/base/`.
  Its LOD0 is 7,407 triangles; LOD1-3 and shadow meshes; one 2080x1024 merged atlas (body + 1K head set); LOD2/3 own
  maps; socket node `Sword` under `B_L_Hand` (the held forearm, which tier C drops).
- Body masters (PASSED, 3 of 3 reviewers): `rob_zombie_claude/references_hd/00_three_quarter.png`, `01_front.png`,
  `02_back.png`, `03_left.png`, `04_right.png`. They paint the shirt on the body; helmet, boot and pickaxe are not in
  them.
- Part masters (look and paint reference only; their placement failed): `references_hd/part_helmet/`,
  `part_boot/` (use `raw/preplace/` for the unscaled proportions), `part_shirt/`, `prop_pickaxe/` (`01_face.png`,
  `00_three_quarter.png`). Maestro: `rise_of_baa/native/xm1231/` (`standing_views.png`,
  `attack_front.png`, per-action frame folders), also in the first row of `references_hd/gate_sheet.png`.

## Decisions already made (by L8; do not reopen, note problems in the report)

1. **A separate model, `export/rob_plague_zombie.glb`**, one skin `rob_zombie_c` (KHR variant name), plus
   `export/rob_plague_zombie_pickaxe.glb` (attachment with LODs). The installed `rob_zombie.glb` (A/B) is not touched.
2. **Helmet: Blender build**, not Smart Topology: a shallow steel skull cap, crown on the skull top, a narrow brim on
   the brow line above the eyes and the ear tops, a band with goggles (two round lenses, rims, strap) on the front, as
   `part_helmet/00`. Fit it to the head geometry by crown and brim width; never by overlaying the part master (its
   lining is drawn from below; that misfit is why the masters failed). Rigid on `B_Head`.
3. **Boot: Blender build**: one tall LEFT boot covering the whole left foot and sole, its top on the trouser seam
   (in `00_three_quarter.png` the fill seam is at y ≈ 1118; find that height on the 3D shin), wide enough to take the
   trouser hem inside, proportions from `part_boot/raw/preplace/` at their own aspect (one uniform scale; sole length
   = foot length). Weights copied from the nearest calf/foot/toe vertices so it follows the ankle. The masters' 04 view
   still paints boot leather on that shin; the 3D boot must hide all of it.
4. **Shirt: a shell from the body**, not a separate model: after the body paint, take the torso and upper-arm faces
   whose new paint is shirt (classify by colour, smooth the selection), copy them, offset outward (a few mm on the
   chest, flaring 1-2 cm at the sleeve ends and the hem), ragged edges, a short inward lip at every edge, the V opening
   lined dark (`part_shirt/01_front.png`). The shell keeps the body's UVs (it shows the body's new shirt paint; the lip
   takes a dark texel patch) and copies the body's weights. The torso under it may stay.
5. **Right hand: restore the right forearm and hand** by mirroring the LEFT forearm + hand (as `make_forearm.py` did)
   and joining it at the stump: cut at the stump's end ring, weights mirrored L→R (forearm, twist, hand, fingers),
   UVs kept (it shares the left arm's paint). Delete the stump bone shafts in this model; the stump's wound paint under
   and next to the joint is regraded to skin. The fingers grip the pickaxe haft: solve the right finger channels in
   every clip around the haft (as the base solved the left fist), not a rigid posed fist, unless the solve fails.
6. **Pickaxe: by script**, as `rob_soldier_claude/scripts/build_glaive.py`: from `prop_pickaxe/01_face.png` (shape and
   texture), broad blade, short back spike, wooden haft, length from Maestro's frames against the body height. Socket:
   add a node under `B_R_Hand` (name it `Sword_R`), the haft along the fist's grip axis. The held forearm attachment
   and the left `Sword` node stay unused (the left fist may relax: author a light relax only if the empty fist reads
   wrong).
7. **Attack for the right hand**: the base Attack is a slash mirrored onto the LEFT arm (Mixamo Sword And Shield
   Slash (2), `retarget_mixamo.py :mirror`). Tier C swings the pickaxe with the RIGHT arm: retarget the same source
   un-mirrored (it is right-handed) or mirror the existing clip; keep its timing (blow 0.95 s, planted legs). The
   other clips stay the base's apart from grip, prop clearance and arm fixes.
8. **Paint**: one 4K Meshy retexture of the body from the five body masters (`meshy-7`, PBR, 4k, front/left/back/right
   as §4.4; first run `texture_quality.py` on the base layout and re-lay with `uv_atlas.py` if it fails §4.6, as L6
   did; a new layout needs the LOD map transfer). Before upload, copy the masters to `tier_c/requests/masters/`, remove
   the red fleck on the shirt in `02_back.png` (x ≈ 610-632, y ≈ 465-495, paint it from the surrounding shirt), zero
   RGB under alpha 0. The body is uploaded WITHOUT the new right forearm, shell or parts. No head job: the head set
   is graded to the masters' pale lavender-grey face (no head masters exist), keeping its detail.
   Helmet and boot: Meshy retexture each with its part master as the image reference (10 credits each), or a Blender
   bake if that reads as well. Either way: UVs from `uv_atlas.py`, 4K→2K (or the part's size) once, gutter fill last.

## Gates (all before reporting)

- Triangles: LOD0 ≤ 12k with parts (memory "triangle budget": clothed humanoid 5-8k body; parts kept lean); far LODs
  with parts reduced and maps transferred.
- `check_winding.py` (`level_generation/decorations/mm8_3d/animated/scripts/`): 0 inverted, body and pickaxe.
- `texture_quality.py` on every new layout (atlas ≥ 65 %, stretch p90 ≤ 1.5, density spread ≤ 1.3, fragments ≤ 3 %).
- Arm and hand gate on every clip (playbook), with the pickaxe: hand stretch, finger chains, pickaxe and both forearms
  clear of the body, legs and floor (`g6_prop.py`-style, half frames); shirt shell, boot and helmet: no body vertex
  pokes through in any clip (half frames); soles grounded as the base's.
- Shots for every clip (Standing, Walking, Attack at the blow, Hit, Death, Dead, Fidget, Rise if you keep it) at
  three-quarter, front and side, plus head and boot close-ups, and a sheet next to Maestro's frames
  (`tier_c/review/vs_maestro.png`). Read every shot yourself before reporting.

## Report to L8 (short)

Files, triangle counts, Meshy jobs (task ids, credits), each gate's numbers, the shots and sheet paths, what differs
from Maestro, and anything you could not do. Write the same into a "Tier C (Plague Zombie)" section of
`rob_zombie_claude/README.md` (append; do not rewrite the A/B sections).
