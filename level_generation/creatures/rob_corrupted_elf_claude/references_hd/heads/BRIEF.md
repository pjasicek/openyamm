# Codex brief: Corrupted Elf head masters per tier (rob_corrupted_elf_claude, coordinator item 22 for L1)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/
masters/<a|b|c>/`. No builds, no Meshy. Requested by lane L7 (2026-12-11): the user chose to match Maestro's heads on
the Corrupted Elf. The horned helmet is cut from all three tiers. Tier A gets new hair (a Meshy part built from its
master). Tiers B and C get cloth shells already built in Blender: a hood with a capelet, and on C a long cloak. Their
masters are projected back onto those shells, so the outlines must stay.

## Inputs
- Maestro's frames, the identity and costume authority:
  `level_generation/creatures/rise_of_baa/native/xm1049/standing_views.png` (A),
  `.../xm1050/standing_views.png` (B), `.../xm1051/standing_views.png` (C).
- Base views, orthographic renders of our model in its rest pose. Each is 1254 x 1254 except `c/body` (2048 x 2048),
  transparent, with `cameras.json` beside each set:
  - A: `base_views/a/head/` (head and hair, cut under the neck) and `base_views/a/bust/` (head and shoulders), the
    helmet removed. The scalp is the old flat-topped hair under the helmet.
  - B: `shell_views_v4/b/head/` and `shell_views_v4/b/bust/` with the hood and capelet shell (flat dark-red placeholder).
  - C: `shell_views_v4/c/head/`, `shell_views_v4/c/bust/` with the hood shell, and `shell_views_v4/c/body/` (the whole
    figure) with the hood and the long cloak (flat dark-green placeholder).
  - Every set has `01_front.png`, `02_back.png`, `03_left.png` (his left side: he faces IMAGE LEFT) and
    `04_right.png` (he faces IMAGE RIGHT).

## Deliverables

### Tier A (Corrupted Elf, xm1049): bareheaded
`masters/a/head/01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: edits of `base_views/a/head/` (same
canvas, scale and position; face, ears and neck kept where they are). Long, straight, pale golden-blond hair as Maestro
shows: parted at the centre, close to the skull on top (a natural round crown, not the flat top), falling behind the
ears and down to the shoulders. Two front locks fall before the shoulders. The pointed elf ears show through the hair as
the base views show them. The hair may go beyond the base outline below the head (down to the shoulders), but nowhere
above or beside the skull by more than about 1.5 cm at model scale (a thin hair volume). Also
`masters/a/head/00_three_quarter.png`: the same head and hair at three-quarter front, at the same scale, for Meshy's
Smart Topology of the hair.

### Tier B (Corrupted Marksman, xm1050): crimson hood with a capelet
`masters/b/head/*` and `masters/b/bust/*`: edits of `shell_views_v4/b/head/` and `.../bust/`. **Every outline
pixel stays**: only the surfaces are painted. The hood and capelet are crimson wool (Maestro's deep red), with
Maestro's scattered small gold ring ornaments and soft fold shading. The hood's rim round the face opening is a darker
red (the lining shows there). The face stays the same elf face as the base view, refined. No hair outside the hood.
Below the capelet the body stays as rendered (breastplate, mail, straps).

### Tier C (Corrupted Sharpshooter, xm1051): dark green hood and long cloak
`masters/c/head/*`, `masters/c/bust/*` and `masters/c/body/*`: edits of `shell_views_v4/c/...` with every outline
pixel kept. The hood and cloak are dark forest-green wool, matching Maestro: a deep green with soft long vertical folds
on the cloak (the shell already has seven shallow folds; paint their shading to match), darker green at the hems and the
front edges, and a darker lining where the inside shows at the face opening. The quiver on the back stays as rendered,
on top of the cloak. The face stays the same elf face, refined. On `body` only the hood and cloak change; the coat,
legs, boots and bow stay as rendered.

## Common rules
Orthographic, even soft neutral light, no cast shadows, no text, no floor. True transparency: alpha 0 outside the
figure, no faint aura at alpha 1-15, RGB zero under alpha 0. The four views of a set must agree, like one object
turned. At most one corrective regeneration per view. Keep raw returns in `masters/<tier>/raw/`. Write
`generation_runs.json` and a contact sheet `selected_views_review.png` per tier. Claude conforms the alpha to the base
views afterwards.
