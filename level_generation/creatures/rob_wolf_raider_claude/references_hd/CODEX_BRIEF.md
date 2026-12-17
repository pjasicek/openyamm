# Codex brief: HD master references for the Wolf Raider (798) (`rob_wolf_raider`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N5, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_wolf_raider_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model).

## Tiers

One monster, one sprite set `xm1075`: one master set. Rider and mount are one model on one rig (MODELS_3D.md N5). The scimitar is a prop. ORCHESTRATOR.md §4.2: the mounted length is gated by L3 against the maps that place it before any modelling; these masters do not wait for that gate.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1075/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority** (not pose). In view 0 the creature faces the camera, so ITS right side
   is on the IMAGE LEFT. Views 1-3 turn its RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1075/attack_front.png`: view 0 of every attack frame (face and
   details again; any weapon or effect is reference only and is NOT drawn).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1536 x 1024 landscape, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT side on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT side on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

(for the profiles: the WOLF's left / right side; the whole mount and rider in frame)

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a mounted raider (an orc rider on a big wolf), from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, whole body in frame, centred, generous margins (at least 40 px), near-orthographic
camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic
or coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity (from the native frames):
- Rider: a muscular ORC man, grey-green skin, a heavy brow, small tusks from the lower jaw, pointed ears,
  long dark hair tied back under a polished BRONZE spiked dome helmet; a single large BRONZE pauldron on each
  shoulder (studded rims) held by brown leather straps crossing the bare chest; brown leather bracers; a dark brown
  leather kilt with tassets over the thighs; bare grey-green lower legs and feet (no stirrups).
- Mount: a huge heavy WOLF, as big as a horse, built like a panther-wolf: a massive head with a snarling open mouth
  and long fangs, small yellow eyes, thick shaggy dark-GREY to black fur, a big chest, heavy paws with dark claws, a
  bushy grey-white tail hanging down; over its back and flanks a long blanket of fine silver CHAINMAIL barding to
  mid-belly, a brown leather saddle with a short horn on top.
- The rider sits upright in the saddle, legs down either side of the wolf's flanks.
- Rider's hands: five fingers each; the right hand in a loose open fist held out beside the thigh (an empty grip, the
  scimitar is added later), the left hand resting on the saddle horn.

Pose (identical in all five views): The wolf stands square on all four legs, head forward and level, tail hanging; the rider sits straight
in the saddle, head level, looking forward. Identical in all five views.

Do NOT: draw the scimitar or any weapon; draw reins, a bridle, stirrups or bags; give the wolf armour on the head
or legs; make the wolf small or dog-like; change the colours (grey-green orc, bronze helmet and pauldrons, grey-black
wolf, silver mail); crop the ears, helmet spike, paws or tail.

Checks per image (re-run before selecting): the orc rider with tusks, bronze spiked helmet and two bronze pauldrons; the huge grey-black wolf with
an open fanged mouth; the silver mail barding and brown saddle; four paws on the floor line; the rider's right hand an
empty grip, left on the saddle horn; whole body inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); 1536 x 1024 landscape; for RUN 2, the same pose, proportions and details as
the selected 00, and the side views facing the stated direction.
