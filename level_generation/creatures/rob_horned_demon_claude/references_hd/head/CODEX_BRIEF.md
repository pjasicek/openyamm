# Codex brief: HD HEAD turnaround for the Rise of Baa Horned Demon (`rob_horned_demon`, N2)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` §4.1 ("large faces also get the head
turnaround"); procedure `level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md` ("Head turnaround"), brief format as
`mm6_wdm_claude/references_head/`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_horned_demon_claude/references_hd/head/`.
Do not edit any other file (the body masters in `references_hd/` passed review and are frozen), do not run builds,
do not call Meshy.

Why: the body masters give the face only about 90 px. Lane L3 builds the creature from the body masters and uses
these four views for a separate 1K head texture set (and a head model if the head shape comes out wrong), so they
show the SAME head as the body masters, much larger, with the reviewers' colour corrections below.

## Inputs (in this order)

1. `references_hd/01_front.png`: the accepted full-body front master. Head shape authority (horn count, length and V
   angle, muzzle, tusks, beard, eye position).
2. `references_hd/00_three_quarter.png`: the same creature, front-right three-quarter.
3. `references_hd/04_right.png`: the same creature, right profile (faces image right).
4. `references_hd/02_back.png`: the same creature from behind.
5. `level_generation/creatures/rise_of_baa/native/xm1022/standing_views.png`: Maestro's ORIGINAL five-view sheet
   (view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back; transparent PNG, palette index 0 is
   background; in view 0 the creature's right side is on the IMAGE LEFT). **Colour and material authority for the
   head**, where it differs from the body masters (see the corrections).
6. `level_generation/creatures/rise_of_baa/native/xm1022/attack_front.png`: Maestro's attack frames, front: the
   head, horns, ears and tusks again.

## Deliverables (4 images, transparent background, 1254 x 1254 square, unresized image-generation returns)

| File | View |
|---|---|
| `00_front.png` | head straight on (primary; generate first) |
| `01_three_quarter.png` | front-right three-quarter (45° toward its right side, as body master 00) |
| `02_profile.png` | pure 90° profile of its RIGHT side: it faces IMAGE RIGHT (as body master 04) |
| `03_back.png` | straight from behind |

Generate 01-03 with the selected 00 as an additional input, so all four are the SAME head, expression and
proportions. Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason,
superseded runs) and a `selected_views_review.png` contact sheet. Raw returns in `head/raw/`. At most one corrective
regeneration per view. Keep each image generation return's own alpha unchanged: do not threshold, key, copy or
rebuild alpha (Claude zeroes the RGB under alpha 0 afterwards).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A high-definition HEAD-AND-NECK reference of an EXISTING game creature,
a goat-headed demon, for a 3D head texture. The head must be the SAME head as in the body masters (inputs 1-4), shown
large. Not a new design.

Framing: head and neck only, like a sculpted bust WITHOUT shoulders: the neck ends in a clean horizontal cut a little
below the jaw and beard (no shoulder mantle, no cuirass, no collarbones). The head including both horns fills about
75 % of the frame height, centred, at least 60 px transparent margin on every side (horn tips included),
near-orthographic camera at eye height, head level. Transparent background, no floor, no shadow, no scenery, no
text. Even soft neutral studio light that still shows form. Credible fully three-dimensional sculpt, semi-realistic
game materials, sharp fine detail.

Head identity (shape from the body masters, colours from Maestro):
- A goat head with a long muzzle, flat nose with nostrils, heavy brow; the head's skin a NEAR-BLACK, very dark
  brown-black SMOOTH LEATHER with short fine dark fur on the skull and muzzle: NO scale, pebble, web or reptile
  pattern anywhere.
- Glowing YELLOW eyes under the brow.
- Pointed goat EARS sticking out SIDEWAYS, nearly horizontal, from the sides of the head (not drooping, not
  rounded), as in Maestro's frames.
- TWO long, straight horns rising from the top of the skull, angled up, slightly back and apart in a V, each about
  as long as the head; PALE GREY-TAN (bone-coloured) with shallow ring ridges along their length (not screw-like
  stacked rings, not bronze-brown).
- A pair of short curved ivory TUSKS from the corners of the mouth, pointing up.
- A short goat BEARD under the chin, dark.
- Mouth closed except for the tusks, expression grim.
- The neck: the same near-black leathery skin; cut cleanly below the beard.

Do NOT: change the expression, the horn count, length or angle between views; add hair on top of the head, jewellery,
armour, the shoulder mantle, glow effects other than the eyes, blood or smoke; recolour (near-black head, pale
grey-tan horns, ivory tusks, yellow eyes); crop horns or ears.

Checks per image: both horns and both ears fully inside the frame with margins; two horns, pale grey-tan, ridged;
two tusks; ears out sideways; yellow eyes; beard; smooth near-black leather skin with no scale pattern; neck cut
below the jaw, no shoulders; true transparent background; 1254 x 1254; the same head as 00 and as the body masters;
02 faces image right.
