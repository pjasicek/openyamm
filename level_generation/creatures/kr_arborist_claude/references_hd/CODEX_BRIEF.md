# The Arborist (Kore Gardener, a tall tending machine): HD masters (lane C, kr_arborist_claude, line C-07)

Scope: image generation only. Write only into `level_generation/creatures/kr_arborist_claude/references_hd/`. No
builds, no Meshy, no other files.

These are the modelling references for a 3D game creature: `00_three_quarter.png` goes to Meshy's Smart Topology to
make the mesh, the four others paint it. Kore has no native sprites: the concept painting is the authority. This is
a faithful high-definition reconstruction of the painted machine as a modelling reference, not a new design.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Arborist in the bestiary painting (the authority: shape, proportions,
   materials). Ignore the background and the edge of the next machine at the bottom right.
2. `references_hd/paint_ref.png`: the whole bestiary of the Gardener machines (palette, family look).
3. `references_hd/wardens_ref.png`: the Wardens, a larger relative of the Arborist (only for how the plates and joints
   read at a larger size; do NOT copy their dresses, skirts or weapons).
4. For 01 to 04: your selected `00_three_quarter.png`.

## The machine (from the painting)
A tall, thin, calm biped tending machine of an Ancient nursery ship, overgrown after a thousand years. A large
egg-shaped head shell, hunched forward, with ONE round glowing cyan eye (#5ee0e6) in a bronze rim on the front-side of
the shell; a slim segmented torso of rounded ceramic plates with a narrow waist and a pelvis plate; long thin arms of
ceramic plates with verdigris bronze ball joints at the shoulders, elbows and wrists; long thin legs with bronze knee
joints and hoof-like feet; three-fingered bronze hands. Bone-white to cream ceramic-metal with rounded edges and thin
inlaid panel lines, hairline cracks, soft grey-brown stains; patches of moss and lichen on the shoulders, head and
thighs (painted on the surface; short moss tufts at most, no long hanging strands). Fittings and joints verdigris bronze.

## Pose and camera (the same machine in all five)
A-pose for rigging: standing straight (the painting's hunch reduced to a slight forward lean of the head only), arms
about 35 degrees from vertical, away from the body, elbows slightly bent, the three fingers open and separated, a clear
gap between the legs, feet flat. **Empty hands: no pole, no saw, no hook, no tools** (they are separate models).
Near-orthographic camera at chest height, slightly above; even, soft, neutral studio light; no dramatic light, no cast
shadows (Meshy bakes light into the paint).

## Deliverables (1024x1536 portrait, transparent background, no floor, no shadow, no text, whole figure with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter (its left side toward the camera, shows depth) - generate first, freeze |
| `01_front.png` | front |
| `02_back.png` | back |
| `03_left.png` | its left side (it faces the image's LEFT) |
| `04_right.png` | its right side (it faces the image's RIGHT) |
Generate 00 first and freeze it; then 01 to 04 from 00 so all five show one machine with the same proportions.
At most one corrective regeneration per view.

## Do NOT
Add the pole saw, the hook or any tool or weapon; add armour, cloth, skirts, wires or extra limbs; make it bulky or
military; change the one eye; add a second eye or a face; crop the head or feet; use a background colour.

## Per-image checks (before selecting each view)
One cyan eye; three-fingered open hands, empty; A-pose arms clear of the body; legs apart; whole figure inside the
canvas; transparent background; the same proportions as 00.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views side by side with the concept crop).
