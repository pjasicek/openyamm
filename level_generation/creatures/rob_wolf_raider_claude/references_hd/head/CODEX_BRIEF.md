# Codex brief: HD HEAD turnaround of the Wolf Raider's goblin rider (`rob_wolf_raider`, N5)

Lane L3 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` §4.1 ("large faces also get the head
turnaround"); procedure `level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md` ("Head turnaround"); brief format as
`rob_horned_demon_claude/references_hd/head/CODEX_BRIEF.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_wolf_raider_claude/references_hd/head/`.
Do not edit any other file (the body masters in `references_hd/` passed review and are frozen), do not run builds,
do not call Meshy.

Why: the body masters give the rider's face only about 70 px. The production lane uses these four views for a separate
1K head texture set of the rider's head, helmet and hair, so they show the SAME head as the body masters, much larger,
with Maestro's colours where they differ (below).

## Inputs (in this order)

1. `level_generation/creatures/rob_wolf_raider_claude/references_hd/01_front.png`: the accepted full-body front
   master (rider on the wolf). Head SHAPE authority: skull, brow, ears, tusks, helmet shape, hair mass.
2. `level_generation/creatures/rob_wolf_raider_claude/references_hd/00_three_quarter.png`: the same, front-right
   three-quarter.
3. `level_generation/creatures/rob_wolf_raider_claude/references_hd/04_right.png`: the same, right side.
4. `level_generation/creatures/rob_wolf_raider_claude/references_hd/02_back.png`: the same from behind.
5. `level_generation/creatures/rob_wolf_raider_claude/references_hd/head_inputs/rider_heads_masters.png`: the
   rider's head cropped from the five body masters.
6. `level_generation/creatures/rob_wolf_raider_claude/references_hd/head_inputs/rider_heads_maestro.png`: the
   rider's head cropped from Maestro's original five views (enlarged x3): **colour and material authority**.
7. `level_generation/creatures/rise_of_baa/native/xm1075/standing_views.png`: Maestro's original five-view sheet.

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
regeneration per view. Keep each image-generation return's own alpha unchanged: do not threshold, key, copy or
rebuild alpha (Claude zeroes the RGB under alpha 0 afterwards).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A high-definition HEAD-AND-NECK reference of an EXISTING game creature,
a goblin warrior, for a 3D head texture. The head must be the SAME head as in the body masters (inputs 1-5), shown
large. Not a new design.

Framing: head, helmet, hair and neck only, like a sculpted bust WITHOUT shoulders: the neck ends in a clean horizontal
cut a little below the jaw (no pauldrons, no straps, no chest); the long hair is cut off at the same level. The head
including the helmet spike and the ear tips fills about 75 % of the frame height, centred, at least 60 px transparent
margin on every side, near-orthographic camera at eye height, head level. Transparent background, no floor, no shadow,
no text. Even soft neutral studio light that still shows form. Credible fully three-dimensional sculpt,
semi-realistic game materials, sharp fine detail.

Head identity (shape from the body masters, colours from Maestro, input 6):
- A goblin face: heavy brow, broad flat nose, wide jaw with an underbite; two short ivory TUSKS rising from the lower
  jaw outside the upper lip; small dark eyes with a faint amber tint; grim expression, mouth closed except the tusks.
- Skin a DARK GREY-OLIVE (Maestro: a dusky grey-green with darker grey shadows, not light sage, not bright green),
  smooth with fine pores: no scale, web or reptile pattern.
- Long POINTED EARS sticking out sideways and slightly back, below the helmet rim, the same grey-olive skin.
- A domed HELMET of dull GOLD / brass covering the skull down to the brow, with a small pointed spike on top. Its rim
  is a thick twisted COPPER-RED braided rope band (Maestro), and a second copper rope band runs over the crown from
  the brow to the nape like a crest ridge. No rivets row on the rim (the copper rope replaces it).
- Long, thick, wavy BLACK hair (near-black with a slight blue sheen) falling from under the helmet at the back over
  the nape, gathered at the nape by a TEAL-BLUE cord wrapped several times; cut at the neck level.

Do NOT: change the expression, the tusks or the helmet shape between views; add a nose guard, cheek guards, horns,
feathers, earrings, war paint, blood or glow; give the face light green or yellow skin; make the helmet shiny yellow;
crop the spike, the ears or the hair.

Checks per image: helmet spike and both ear tips inside the frame with margins; two lower tusks; dark grey-olive skin
without scale pattern; dull gold helmet with copper rope rim and crest band; black hair with the teal cord at the
nape (02 and 03); neck cut below the jaw, no shoulders; true transparent background; 1254 x 1254; the same head as 00
and as the body masters; 02 faces image right.
