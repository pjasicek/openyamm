# Codex brief: prop masters of the devil's coiled fire whip (`rob_devil`, N1)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` §4.1. The Pit Fiend / Pit Lord holds ONE coiled
fire whip in his RIGHT hand (Maestro `xm1023`). The production lane models it either from these masters (Smart
Topology of the coil) or as a procedural chain along a curve (uncoiled for the attack), so it needs the whip ALONE.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_devil_claude/references_hd/prop_whip/`.
Do not edit any other file (the body masters are under review), do not run builds, do not call Meshy.

## Inputs (in this order)

1. `level_generation/creatures/rise_of_baa/native/xm1023/standing_views.png`: Maestro's ORIGINAL five-view sheet
   (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear
   three-quarter, 4 back; in view 0 the devil's right hand, holding the coil, is on the IMAGE LEFT). **The coil's
   shape, size and material authority**: in view 0 the coil is seen nearly edge-on (a narrow upright ellipse); in
   view 2 (side) it is seen face-on as a round loop beside his thigh. The coil hangs in a plane parallel to his side.
2. `level_generation/creatures/rise_of_baa/native/xm1023/attack_front.png`: the attack frames, front: the same whip
   UNCOILED and lashing, showing its length, taper and material.

## Deliverables (transparent background, 1254 x 1254 square, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | the coil from the front-right three-quarter (as in Maestro view 1): a tilted ellipse (primary; generate first) |
| `01_face.png` | the coil seen FACE-ON, perpendicular to its plane (as in Maestro view 2): a round loop |
| `02_edge.png` | the coil seen EDGE-ON, along its plane (as in Maestro view 0): a narrow upright band |
| `03_strand.png` | material swatch for a procedural chain: a straight piece of the uncoiled whip lying horizontally across the canvas, from the thick grip end (image left) to the thin tip (image right), with its taper |

Generate 01-03 with the selected 00 as an extra input, so the coil is the same in every view. Also write
`generation_runs.json` and a `selected_views_review.png`. Raw returns in `raw/`. At most one corrective regeneration
per image. Keep each image generation return's own alpha unchanged: do not threshold, key, copy or rebuild alpha
(Claude zeroes the RGB under alpha 0).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A clean 3D modelling reference of ONE prop from an existing game
creature (the supplied sprites), shown ALONE: no hand, no devil, no body. Centred, generous transparent margins
(at least 60 px), near-orthographic camera, transparent background, no floor, no shadow, no text, even soft neutral
studio light. Semi-realistic game material with sharp detail.

The prop: a long WHIP made of a thick braided cord of molten fire-rock: a twisted, braided rope whose surface is a
crackled crust of dark charred black-red stone with bright ORANGE-YELLOW molten lava glowing in the cracks and between
the braid strands (the overall look orange-yellow with dark mottling, as in the sprites). It has no wooden handle:
the thick end is simply the grip end of the cord, about as thick as two fingers, slightly wrapped; the cord tapers
to a thin tip.
- Coiled (00-02): wound into a single loose round COIL of about two and a half turns lying in one plane, the turns
  bundled together into one ring about the size of a forearm's length across (as in Maestro view 2), with the grip
  end sticking out of the top of the coil (where the hand holds it) and the thin tip tucked into the coil.
- Strand (03): a straight horizontal section, grip end left, tip right, the braid and molten cracks clearly readable.

Do NOT: draw a hand, an arm or any body part; add a handle, a pommel, metal fittings, chains or spikes; add flames,
smoke, sparks or a glow halo around it (the molten cracks are the only glow); make it a ring, a halo or a bracelet
(it is a coiled whip with visible turns and two ends); crop it.

Checks per image: one whip; braided molten-rock cord, orange-yellow with dark crust; the coil with visible turns, a
grip end and a tucked tip (00-02); the same coil size and turn count in 00-02; 01 a round loop, 02 a narrow band;
03 straight and tapering; true transparent background; 1254 x 1254.
