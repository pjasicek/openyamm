# Codex brief: paint masters for the crossbowman's helmet shells (`rob_crossbowman`, tiers A, B, C)

Lane L1, 2026-12-11 (orchestrator item 4; L6's request `rob_crossbowman_claude/requests/L1_helmet_masters.md`).
Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_crossbowman_claude/references_hd/helmets/<folder>/` (`a_head`, `b_head`, `c_head` or
`c_bust`; your message names the folder). No builds, no Meshy. Use your built-in image generation tool.

## What it is for

Lane L6 modelled new helmets (and tier C's shoulder plates) as plain grey shells fitted on the model. The renders in
`<folder>/base_views/` show them grey on the painted body, from five cameras. Your views are EDITS of those renders in
which only the grey shells get their final paint; L6 projects them back onto the shells from the same cameras.

## Inputs (attach, in order)

1-5. `<folder>/base_views/grey_00_three_quarter.png`, `grey_01_front.png`, `grey_02_back.png`, `grey_03_left.png` (he
     faces IMAGE LEFT), `grey_04_right.png` (he faces IMAGE RIGHT): the images to edit, one per deliverable of the
     same name. The flat grey 128 is background.
6. `helmets/maestro_<xm>_heads.png`: Maestro's original frames of this tier (heads and shoulders of standing views
   0-4, enlarged x3, pixelated): the helmet's look authority.
7. `level_generation/creatures/rise_of_baa/native/<xm>/standing_views.png`: the whole figure, identity only.

## Deliverables per folder

`00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: each an EDIT of the input of the
same name, same canvas (1254 x 1254), scale and position, on the same flat grey 128 background (no transparency).

**Keep every outline pixel and every edge of the shells exactly** (the brim, the band, the comb or ridge, the nasal,
the spike, the plates' rims): do not reshape, move, enlarge or re-frame anything. **Repaint ONLY the grey shells**;
the face, coif, mail, clothes, quiver and everything else stay as rendered (Claude keeps the render there anyway).
Even soft studio light, no cast shadows, no strong reflections of a room (plain soft highlights only).

- **A (`a_head`, Maestro xm1004)**: a polished bright steel kettle hat: smooth light steel with soft highlights, the
  rolled brim edge, a narrow band above the brim with small round rivets, the low central comb as a slightly raised
  ridge. No engraving, no gold.
- **B (`b_head`, xm1005)**: a plain steel round skull cap, slightly darker and more worn than A's: a brow band with a
  row of small round rivets, the low central ridge; smooth steel, no ornament.
- **C (`c_head`, `c_bust`, xm1006)**: the pointed nasal helmet: the bowl in darker, etched/blackened steel (a mottled
  dark grey texture as Maestro's), divided by narrow GOLD bands (a brow band, and bands running up the bowl to the
  apex as Maestro shows), the nasal bar gold-edged steel, the finial spike at the top gold. In `c_bust` also the big
  SHOULDER PLATES: bright polished silver steel with a rolled edge, soft highlights, no ornament.

## Process

Make `01_front.png` first, then the others with it as an extra input. At most one corrective regeneration per view.
Raw returns in `<folder>/raw/` named `<folder>_<view>_<n>.png`. Write `<folder>/generation_runs.json` (id, prompt, input
sha256, output, selected, reason) and `<folder>/selected_views_review.png`, then stop.

## Checks before selecting a view

Overlay it on its input: the shells' outlines and edges on the same pixels; the face and everything else unchanged;
the tier's materials and colours as Maestro's; the same paint in all five views.
