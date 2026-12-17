# Codex brief: prop masters of the Wolf Raider's scimitar (`rob_wolf_raider`, N5)

Lane L3 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` §4.4 ("Props: Codex masters of the prop alone,
then Meshy Smart Topology"). The goblin rider holds ONE scimitar in his RIGHT hand (Maestro `xm1075`). The body
masters were drawn without it on purpose. The production lane models the sword from these masters, so it needs the
sword ALONE.

Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_wolf_raider_claude/references_hd/prop_scimitar/`. Do not edit any other file, do not
run builds, do not call Meshy.

## Inputs (in this order)

1. `level_generation/creatures/rise_of_baa/native/xm1075/standing_views.png`: Maestro's ORIGINAL five-view sheet
   (transparent PNG; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back). **The sword's
   shape, size and material authority.** In view 0 the rider holds it upright at the image left, blade up; in view 2
   (side) it lies forward over the wolf's back and shows the blade's full curve.
2. `level_generation/creatures/rise_of_baa/native/xm1075/attack_front.png`: the attack frames, front: the same sword
   raised and swung, showing the hilt from several angles.
3. `level_generation/creatures/rob_wolf_raider_claude/references_hd/prop_scimitar/maestro_scimitar_crops.png`: the
   same sprites enlarged three times on a grey card (stand views 0-2, attack frames b, c, e), to read the hilt.

## What the sword is (read from the sprites)

- **Blade:** a long, NARROW, single-edged curved scimitar blade of polished pale steel, slightly bluish-grey with a
  bright polished edge. It is narrow near the guard (about two fingers wide) and widens only a little toward the
  last third, then curves back strongly into a sharp point (the classic shamshir/kilij curve: nearly straight for
  the first half, the curve growing toward the tip). Blade length about five times the hilt length.
- **Hilt, all in dull GOLD / brass with dark crevices** (as in the sprites, not shiny yellow):
  - a crossguard whose two quillons are thin, knobbly, claw-like branches, each ending in two or three small
    curled hooks or talons (like a bird's or dragon's claw), one quillon bending toward the blade, the other toward
    the pommel;
  - a round grip about one hand wide, gold, with one or two rings;
  - a small pommel that also splits into two or three short curled claw prongs.
- No gemstones, no leather wrap, no tassel, no scabbard.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | the whole sword upright, tip at the top, pommel at the bottom, seen from about 30 degrees off the flat side, so the hilt's claws read in depth (primary; generate first) |
| `01_profile.png` | the sword upright, seen exactly FLAT-ON (perpendicular to the blade's flat): the full curve of the blade, the cutting edge (convex side) toward the image RIGHT, the crossguard as a horizontal bar |
| `02_edge.png` | the sword upright, seen exactly ALONG the cutting edge (from the convex side): the blade a thin tapering line, the crossguard's quillons spreading left and right |

Generate 01 and 02 with the selected 00 as an extra input, so the sword is the same in every view. The whole sword
fills about 85 % of the canvas height, centred, with at least 60 px of transparent margin on every side; same scale
in all three views (tip and pommel at the same heights). Also write `generation_runs.json` (prompt, inputs with
sha256, output per run) and a `selected_views_review.png` (the three side by side). Raw returns in `raw/`. At most one
corrective regeneration per image. Keep each image-generation return's own alpha unchanged: do not threshold, key,
copy or rebuild alpha (Claude zeroes the RGB under alpha 0).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A clean 3D modelling reference of ONE prop from an existing game
creature (the supplied sprites), shown ALONE: no hand, no goblin, no wolf, no body. Centred, near-orthographic
camera, transparent background, no floor, no shadow, no text, even soft neutral studio light. Semi-realistic game
material with sharp detail.

Do NOT: draw a hand, an arm or any body part; draw a straight sword, a sabre with a basket guard, a broad cleaver
blade or a wide falchion (the blade is narrow); add gems, leather, a tassel, runes, engraving glow or a scabbard;
make the hilt shiny yellow plastic; add flames, sparks or a glow halo; crop the tip or the pommel.

Checks per image: one sword; narrow curved pale-steel blade with the curve growing toward the tip; dull gold claw
crossguard, gold ringed grip, claw-pronged pommel; tip up; same size and proportions in all three; 01 flat-on with
the edge to the right, 02 edge-on; true transparent background; 1024 x 1536.
