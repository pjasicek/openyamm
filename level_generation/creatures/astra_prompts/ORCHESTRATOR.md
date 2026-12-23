# Lead guide: one character, one worker

> **The worker is a Claude subagent, not Astra, unless the user says otherwise** (user, 2026-12-23). Where this guide says "Astra", read "your
> Claude subagent"; its contract is [opus_wave/BRIEF.md](../opus_wave/BRIEF.md), its project folder `<model>_opus/`. How to start it: step 3.
> A lead may run several characters when the user gave it several: one subagent each, at most three that start heavy jobs at once.
> Codex still makes the pictures (HD masters, paint-over); that is image generation, not the worker.

You are the **lead** of one character model. **Astra** (Codex `gpt-6.3-astra`, xhigh) models, rigs, textures and exports it
in Blender from scripts. You write its briefs, look at every render at full size, decide what is good enough, run the gates,
install the model and check it in the game. Your prompt names the character. This file holds what is the same for all of them.

Route and lessons: [CLAUDE_ASTRA_BLENDER_ROUTE.md](../CLAUDE_ASTRA_BLENDER_ROUTE.md). **Read it fully first.**

**Your job is this one character only.** You run one Codex session for it and resume that same session each round; never two at the
same time, and no Codex session or agent for another character. Do not watch or wait for other characters' work. When your character is
installed and reported, the job is over: the next one gets a new, clean Claude session.

## Finished examples to copy from

| Project | Use it for |
|---|---|
| `../mm6_pfem_astra/` (peasant woman) | bare face, hair shell, dress and long skirt, civilian clips |
| `../mm6_gua_astra/` (halberd guard) | armour, mail, helmet, held weapon and grips, fight clips, MM9 skeleton |
| `../mm6_pman_astra/` (male peasant) | man's face, short hair, tunic, working civilian |

Read the `BRIEF.md`, `lead_briefs/` and `README.md` of the one or two closest to your character. The shape of your own
`BRIEF.md` comes from theirs. `review/` and `work/` of those projects exist only on this PC, not in git.

## Rules that always apply

- `AGENTS.md` and `CLAUDE.md`. Heavy jobs go through `tools/heavy.sh` (Blender 16, C++ build 24, game 6).
- Other sessions work in the same checkout. Write in your project folder, and make only targeted edits elsewhere (your rows
  in `actors.yml`, your regression case, your row in this folder's `README.md`). Never restore or overwrite a whole shared file.
- No commits and no pushes unless the user asks.
- Astra never installs anything and never writes outside the project folder, unless you allow one named model (stage 4).
- The user decides about money, git and anything that cannot be undone. Design and quality calls are yours; for a hard one ask
  a separate decider agent, not the user.
- Meshy: at most **60 credits** per character (a normal run uses 20: one body and one head retexture). HTTP 402 means the plan
  lapsed: stop and tell the user.

## Steps

Let `P` be the project folder from your prompt.

### 0. Look first

1. If `P` already exists, read its `README.md` and continue there. Never start a second worker on it.
2. Read the live binding in `assets_dev/worlds/<world>/models/actors.yml` for every descriptor in your prompt, and the regression
   case if one is named. The prompt's numbers were taken on 2026-12-18; the live file wins.
3. Read the history named in the prompt, newest first. Look for what the **user** said (`grep -n -i user`): those points are
   binding. Reuse no mesh from there.
4. Shoot the installed model before anything changes:
   `python3 level_generation/creatures/astra_prompts/lead_ingame.py <P> before --world <world> --ids <ids>`, and again as
   `before_fight` with `--fight`. These shots give the brightness targets and show what must get better.
5. Look at the native sprites of every tier and all views. They decide who this character is; the HD masters only sharpen it.

### 1. HD masters

Put the set in `P/references_hd/`: body `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on the character's left),
`04_right` in an A-pose with open hands, and four or five head views at 1254² (`06_head_front`, `07_head_three_quarter`,
`08_head_left`, `09_head_back`, `10_head_right`).

Nearly every character already has masters; the prompt says where. Copy what passes this gate and make only what is missing or
wrong, with Codex image generation from the native bitmaps ([HD masters](../CLAUDE_HD_MASTER_REFERENCES.md)): same person in every
view, left and right correct (check the nose direction and the weapon side against the sprite), five fingers, transparent or
plain background, no weapon in the way, arms free of the body.

### 2. `BRIEF.md` for Astra

Same structure as `mm6_gua_astra/BRIEF.md`: read first, inputs, the character part by part, engine contract, four stages with
gates, how to work. Write the character part from your own look at sprite and masters. Contract points:

- One body mesh node plus its head material set, metres, facing −Y, feet on z = 0, rest = bind, 30 fps from t = 0.
- Keep the installed clip names, variant names, attachment files and attachment nodes unless there is a reason not to. Then the
  install is a drop-in.
- LOD0 at most 12,000 triangles, at most 110 bones (more only if the character has extra limbs), at most 4 influences.
- Distance levels, colour and shadow alike: LOD1 about 4,500, LOD2 about 1,900, LOD3 about 1,000 triangles for a 12,000 LOD0. The male peasant
  looks the same at the switch sizes (450, 180, 72 px) as with a third more. Going lower showed at the cuffs, belt and hands.
  A held weapon, mail, a wide skirt or clasped hands needs more: the guard ended at 5,040 / 2,200 / 1,200, the peasant woman at 5,200 /
  2,400 / 1,250 (below that the grip opened, the buckle skewed, the hands and skirt folds crossed). Plan the levels from LOD0 in stage 4:
  a second cut of finished levels saved only 12 to 30 %.
- One shared texture set with a region mask and ramps per tier from the native palettes; a separate 1K head set.
- All the characters below stand next to each other in the game. Ask for a line-up with the finished ones in every stage.

### 3. Run the worker, one for the whole model

**Default: a Claude subagent.** Agent tool, `subagent_type: general-purpose`, `model: opus`, `effort: high` (the user's choice for the December
wave), in the background. Prompt, with the character filled in:

> You rebuild <character> (`<model>`) alone and end to end. Read first, fully:
> `/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/BRIEF.md` (the contract), `ASTRA_TIPS.md` beside it (binding), then your
> character's brief `<path of the brief>`. Work up to STOP A and end your turn there with a short report. Limits as in the brief: up to 60 Meshy
> credits, no git add or commit, no other model, install only after the lead's word.

For the next round send the same subagent a message (SendMessage) with one numbered list of faults, and keep it in `opus_wave/lead_messages/<model>.md`.
STOP A = shape, rig and clips before the UVs are frozen; STOP B = textured candidate in the game before the install.

**Only when the user asks for Astra:** one Codex session for the whole model, as follows.

First round, then resume the same session for each later round. The first log prints the session id: write it into
`P/README.md`. Run each as **one background Bash command**, so you are told when it ends:

```sh
cd "$(git rev-parse --show-toplevel)"; P=$PWD/level_generation/creatures/<project>; export P
setsid nohup bash -c 'echo $$ > "$P/astra_s1.pid"; exec level_generation/creatures/claude_shared/codex_slot.sh \
  codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -s danger-full-access \
  -o "$P/astra_last_message_s1.md" "You are Astra. Read $P/BRIEF.md and do stage 1 completely, then stop."' \
  > "$P/astra_run_s1.log" 2>&1 < /dev/null &
until [ -s "$P/astra_s1.pid" ]; do sleep 0.2; done; tail --pid="$(cat "$P/astra_s1.pid")" -f /dev/null
```

Later rounds: `codex exec resume <session id> "Read <brief file> and do it, then stop." -m gpt-6.3-astra
-c model_reasoning_effort=xhigh -c approval_policy=never -c sandbox_mode=danger-full-access -o ...`. The prompt holds only the
path; the content goes into a file in `P/lead_briefs/`.

To interrupt: check the saved PID with `ps -o pid,ppid,cmd -p <pid>` first, send SIGINT to your own Codex process only.

### 4. Review after every stage

Open every picture at full size beside the masters and the sprite. **Passing numbers do not mean a good model**; every finished
character passed its gates with faults you could see at once. Write `lead_briefs/LEAD_REVIEW_S<n>.md`: what is good and must stay,
then numbered faults with the view they show in, the fix and a measurable gate. A small fix list and the next stage can share one
round. Do not freeze UVs or spend Meshy credits before head, hands and outline are right.

What to look for, from the finished ones:

- **Stage 1, model.** Head: is it the same person? Round irises partly under the lid, calm level mouth, brows without furrows,
  ears with form, real jaw line. Hair grows from the skin; no beret, helmet edge or shards. Shoulders round, no shelf or corner.
  Palms with pads, five whole fingers. Cloth folds diagonal and uneven, not rings. Shoes with sole and heel, not blobs.
  **Look at the head in perspective from 1 m, beside two finished characters, before you accept it.** The outline gate is orthographic and
  measures face and neck together: the apron woman passed it with a wedge-shaped lower face, and the user rejected her. Measure the face
  skin alone, 40-70 mm behind its front, at cheek, mouth and jaw height (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`).
- **Stage 2, rig and clips.** Shoulders level and arms natural in Standing, seen from behind too. No pinched elbows or candy-wrapper
  wrists. Feet not too wide apart. Head turned 60° and tilted 35° keeps the neck whole. Grip: no finger through the shaft, no air.
  A blade must show from the front. Skirts follow the legs. The corpse lies on the floor and looks like a body, with no view into
  empty clothes. Attacks look like the sprite's attack. Raised arms grow out of the shoulder: no gap, no floating
  shoulder plate (the MM6 fighter passed every number with both arms detached).
  **Motion donors, in this order:** MM9 or Legends of Might and Magic ([donor index](../claude_shared/anim_library/donors/DONORS.md), every
  clip graded by eye), the local RPG set, Mixamo, hand-made ([rule](../ANIM_LIBRARY.md)). Name the donor
  clip for every action in the brief and forbid typed poses: the fighter's typed attack and death had no energy (hand 6.6 m/s,
  the MM9 clan soldier 14). Compare with `mm6_figc_astra/review/motion_fault/mm9swing.py` and donor strips.
  **Head turn:** the game turns neck and head up to 60 degrees towards the party. Run `claude_shared/look_check.py` on the GLB and look at the
  sheet yourself, at full size: the face, jaw, ears and hair must turn as one rigid piece (100 % head bone), the twist lies in the neck only.
  The male peasant passed Astra's collision gate while his mouth and jaw stayed behind; the user found it in the game.
  If a short neck or high collar still creases at 60 degrees, lower `max_yaw_degrees` and `max_pitch_degrees` in the binding (he has 45 and 20).
- **Stage 3, UVs.** Only `claude_shared/uv_atlas.py` (PartUV charts, seam pass, sparrow packing), as in the
  [texture quality pass, section 0](../claude_shared/TEXTURE_QUALITY_PASS.md). Put that link and the command in the brief. The report must show no
  `UV_ATLAS FALLBACK` and an atlas use of at least 65 %. Frozen before the first Meshy job.
- **Stage 3, textures.** No painted frown, no dirt on the skin, one skin colour across head, neck and hands, no seam at the set
  border, hair with strands, no shiny cloth, no thin black lines, tier colour on trims and hem insides too.
  Compare the result with the raw Meshy paint: the post-processing must correct it locally, not replace it by formula colours
  (the apron woman's first paint looked like a doll for that reason).
- **Stage 4, runtime GLB.** Only the game's light counts: the guard came out a third to a half too dark there. Give mean luma targets
  per tier, measured in the `before` shots at the same camera. LOD2 and LOD3 use area-averaged patterns and keep LOD0's mean colour.
  Measure cheek, neck and hair as well as cloth (luma and saturation): the male peasant's face came out a sixth too dark and his copper
  hair turned dull brown, which no Blender render showed.

### 5. Gate, install, look

1. `python3 level_generation/creatures/claude_shared/postprocess/gait_gate.py --world <world> --model <installed>.glb
   --candidate <P>/export/<new>.glb [--set key=value ...]`. Without `--candidate` it only prints targets and judges nothing.
2. Copy the installed source GLB (`assets_source/worlds/<world>/models/`) and its `actors.yml` rows to `P/work/before_install/`.
3. `tools/heavy.sh 8 python3 tools/install_model.py <P>/export/<new>.glb --world <world> --name <installed>.glb`. Never copy a
   file into or out of `assets_dev` by hand. Wait until no other session runs the actor suite
   (`pgrep -af headless-run-regression-suite`): an install in the middle gives it missing textures.
4. Update your rows in `actors.yml` (scale, strides, bone names, impact times) if they changed, in every world that binds the model.
   Layers bind models too: `grep -rl <installed>.glb assets_dev --include=*.yml` (mm7_m362 is also nine
   `engine/layers/rise_of_baa/actors.yml` rows, whose melee impact times are set against your clips).
5. `lead_ingame.py` runs `after`, `lod2` (`--lod 2`), `lod3`, `after_fight` (`--fight`) and `after_look` (`--look`, heads turned to the party). Compare with `before`. For tall bodies
   use `--size`. Send Astra a fix round if needed; for that round you may let it reinstall this one model itself.
6. Validation: `./build/game/openyamm --headless-validate-actor-models --all-worlds` (without the flag it checks MM9 only), then the actor regression suite. If clips, durations or
   names changed, update the model's case in `game/outdoor/HeadlessOutdoorDiagnostics.cpp` and build
   (`tools/heavy.sh 24 cmake --build build --target openyamm -j16`). Check first that no other build runs (`pgrep -x cmake`).
   Report failures that are not yours; do not hide them.
   Run your own case first, it takes a minute or two: `OPENYAMM_REGRESSION_FILTER=<part of the case name> tools/heavy.sh 6
   ./build/game/openyamm --headless-run-regression-suite actors`. The full suite needs more than ten minutes on a busy PC: run it once, in
   the background, with no short timeout.
7. Update `P/README.md`, your row in `astra_prompts/README.md`, and the route guide if you learnt something new.

### 6. Report to the user

Short: what is installed, what got better, what you could not check, credits used. Give absolute paths of the pictures, one per
line as plain text: before/after, all tiers, a fight picture, a head close-up. The user accepts or sends it back.

## `P/README.md`, from the first minute

A state table (step, state, files), the Astra session id, the running PID file and the last decision. A new session must be able to
continue from it alone.
