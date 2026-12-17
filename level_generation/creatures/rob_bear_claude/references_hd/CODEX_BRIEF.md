# Codex brief: HD master references for the Brown Bear (`rob_bear`)

Lane L11 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N, a new model): a big brown bear, the
pet of the Summoner class's Beast Expert. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_bear_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

There is NO original sprite for this creature. The design comes from the text below alone. These images are the
modelling reference for a 3D game model in a painted, semi-realistic late-1990s fantasy RPG look.

## Runs

- **RUN 1** (this brief, no input images): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same bear, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards). Do not resize the returns.

## Inputs

RUN 1: none (text only).

RUN 2: 1. the selected `references_hd/00_three_quarter.png` (the authority for the bear's shape, colours, fur, pose
and proportions in every view).

## Deliverables (transparent background, 1536 x 1024 landscape, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter: its RIGHT side turned toward the camera, the head toward IMAGE RIGHT and slightly toward the camera; camera at shoulder height, slightly above |
| `01_front.png` | straight in front, looking at its face; its RIGHT side on the IMAGE LEFT |
| `02_back.png` | straight behind, looking at its rump; its RIGHT side on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

(How to tell left from right: a bear facing you has its right paw on your left. 03 faces IMAGE LEFT, 04 faces IMAGE
RIGHT.)

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/` (RUN 1 as `run1_*`, RUN 2 as `run2_*`).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME CREATURE MODELLING REFERENCE. A high-definition reference image of a natural animal for a
3D game model, in a painted semi-realistic fantasy-RPG style (rich hand-painted fur colour, believable anatomy, not
photographic, not cartoon). ONE complete animal, whole body in frame, centred, generous margins (at least 60 px on
every side), near-orthographic camera, transparent background, no floor, no ground shadow, no scenery, no text, no
border. Even soft neutral studio light (no dramatic or coloured light, no rim glow, no deep cast shadows) that still
shows form. A credible, fully three-dimensional sculpt with sharp fine detail.

Identity:
- A BIG, heavy BROWN BEAR of the grizzly kind: massive and powerful, an adult male. A pronounced muscular SHOULDER
  HUMP above the front legs (the highest point of the back), the back sloping down to lower hips, a broad
  rounded rump, a deep chest and belly.
- Head: large and broad with a slightly dished face profile (a concave dip between the brow and the muzzle), a long
  strong muzzle, a black nose, small dark eyes, small ROUND furry ears set wide on top of the head. Mouth CLOSED, or at
  most very slightly open with the lips relaxed (no roar, no bared fangs, no tongue out).
- Legs: four thick, columnar legs; the front legs very powerful. Broad paws, each with FIVE toes; long, curved, DARK
  (black-brown) claws clearly visible on the front paws, shorter dark claws on the hind paws.
- A very short tail, almost hidden in the rump fur.
- Fur: DENSE, thick brown fur that lies along the body and follows its form (painted strands and clumps, sharply
  detailed), with a slight ruff at the neck and shoulders. The silhouette stays clean: no long wispy strands or tufts
  sticking far out of the outline, no hair hanging down to the ground.
- Colours: a rich medium-to-dark chocolate brown body; the guard hairs on the shoulder hump, back, neck and upper
  flanks have LIGHTER golden-tan / silver-tipped tips (the classic grizzled frosting); the legs and paws darker,
  almost black-brown; the muzzle darker brown towards the black nose, with a slightly lighter brown band around the
  eyes and brow; the inner ears dark; the belly a little darker than the flanks. Natural, not armoured.

Pose (identical in all five views): standing calmly on all FOUR legs, weight even, legs straight and set slightly
apart so that every leg reads separately: from the side the near and far legs are slightly offset (the far front paw
a little behind the near front paw, the far hind paw a little ahead of the near hind paw) with a clear gap between
the front and hind legs; from the front and the back a clear gap between the left and right legs and a visible space
under the belly. Head held level or slightly below the shoulder hump, looking straight ahead along the body (not
turned toward the camera). All four paws flat on one floor line.

Do NOT: add armour, a saddle, harness, collar, chains, ropes, jewellery or any equipment; add wounds, blood, scars or
markings; draw it rearing, sitting, walking or attacking; open the mouth wide or show bared teeth; add extra limbs,
toes, horns, a long tail or glowing eyes; make it a black bear, a polar bear or a panda (no white chest blaze, no
black-and-white colouring); make it cartoonish, cute or stylised; add long shaggy fur that hides the legs; draw a
floor, shadow or background; crop any paw, ear, the snout or the rump.

Checks per image (re-run before selecting): exactly FOUR legs, all paws flat on one floor line, each leg clearly
separated (gap under the belly, gap between the legs); the shoulder hump; the dished face, small round ears, black
nose; mouth closed or only slightly open; dark claws visible on the front paws; brown fur with lighter frosted tips on
the hump and back, darker legs; no equipment; the whole bear inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); 1536 x 1024 landscape; for RUN 2, the same bear, pose,
proportions, colours and fur as the selected 00, and the side views facing the stated direction.
