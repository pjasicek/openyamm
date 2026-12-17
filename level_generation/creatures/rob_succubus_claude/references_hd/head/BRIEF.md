# Codex brief: head turnaround for the Succubus (rob_succubus_claude, Rise of Baa, row 777, xm1222)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_succubus_claude/references_hd/head/`. No
builds, no Meshy. Use your built-in image generation tool. Requested by lane L4 (the 1K head set; the Succubus is the
witch's mesh, so her head set is projected the same way as the witch's: `rob_witch_claude/references_hd/head/`).

## Base views (make these first, as for the witch's item 18)

Render `rob_succubus_claude/export/rob_succubus_lod0.glb` in its rest pose exactly as the witch's
`rob_witch_claude/references_hd/head/base_views/` were made from `rob_witch_lod0.glb`: the same four orthographic
cameras (`rob_witch_claude/references_hd/head/base_views/cameras.json`: same canvas 1254 x 1254, scale, centre and cut
z 1.610; the two meshes share every head vertex), body below the cut, shoulders and pauldrons removed. **Also remove the
horns** (material `SuccubusHorn_A`; they have their own texture and are not repainted), so the hair on top shows. Save
them in `head/base_views/` with a copy of `cameras.json`.

## Deliverables: `01_front.png`, `02_back.png`, `03_left.png` (faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT)

**Each view is an EDIT of the base view of the same name**: same canvas, scale and position, every outline pixel kept
(the hair veil's outline, the flat cut). Only the surfaces change: a refined, finely detailed face and finely rendered
hair strands. True transparent background (alpha 0 outside, no faint aura at alpha 1-15, RGB zero under alpha 0).

Identity (authority: `references_hd/01_front.png` and `00_three_quarter.png`, the accepted full-body masters; Maestro's
`rise_of_baa/native/xm1222/standing_views.png` for identity only): an adult woman with fair, slightly olive skin, dark
arched brows, dark smoky eye make-up, deep red lips, a sharper, more severe face than the witch's; long wavy JET-BLACK
hair parted in the centre, close to the skull on top (the horns rise from there), falling over both shoulders. No
tiara, no jewellery on the head. In the back view the hair covers the whole back of the head and neck. In the profiles
the hair veil hides most of the face as the base views show.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Keep raw returns in `raw/`. Write `generation_runs.json` and a contact sheet `selected_views_review.png`.
