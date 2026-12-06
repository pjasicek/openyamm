# Codex brief: Lizardfolk condition faces (image generation only)

## Scope

Image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/hud_inventory/lizardfolk_race_20261206/generated/<CHARACTER>/` (CHARACTER is given in the
command: lzm1, lzm2, lzf1 or lzf2). No builds, no other files, no scripts that change the repository.

## What this is

A party member's portrait in a fantasy role-playing game, a pre-rendered 3D bust of a reptilian humanoid
(lizardfolk). The game swaps the portrait frame to show the character's condition. The artist rendered the healthy
expressions; you repaint eight condition frames from the artist's own frames so they match the rest of the set.

## Inputs

The attached images are, in order, the artist's frames for slots 08, 09, 11, 12, 37, 38, 39 and 54 of this
character: `gen_inputs/<CHARACTER>/face_NN.png`, 1024×1536, the head on a flat grey background.

## Deliverables

For each input `face_NN.png`, one output `generated/<CHARACTER>/face_NN.png`: **1024×1536, the same framing**. The
head must stay exactly where it is, the same size, the same pose and silhouette (outline, crest, frill, spikes,
horns), the same camera and light. Only the surface changes. We cut the result out with the original silhouette,
so anything drawn outside the head's outline is lost, and a head that moves or changes shape breaks the frame.

| Slot | Condition | Repaint |
|---|---|---|
| 08 | poisoned | sickly skin: a pale yellow-grey or olive cast over the scales that reads clearly as sick next to the healthy colour, dull bloodshot eyes, faint dark rings round the eyes |
| 09 | diseased | pustules and blotchy dark-red lesions scattered over the face scales, tired dull eyes |
| 11 | unconscious | eyes closed (lids drawn over them), a dark bruise round one eye; keep the head's tilt as given |
| 12 | petrified | the whole head turned to plain grey stone: scales, crest, frill, horns and eyes all grey stone with a fine chiselled texture; no colour left at all; eyes closed or blank stone |
| 37 | hit, minor | eyes squeezed shut in a wince, a small bruise and a scrape on the cheek |
| 38 | hit, moderate | a fresh cut with some red blood across the snout or cheek, a bruise |
| 39 | hit, major | battered: several cuts, blood running from the snout and brow, swollen bruises |
| 54 | enraged | an angry dark-red flush across the face (the scales keep their texture), narrowed furious eyes, veins on the brow |

## Style

Match the input exactly: the same 3D-rendered look, scale texture, lighting, colour depth and sharpness. Keep the
character's identity (scale pattern, eye colour, crest or frill shape). Blood and wounds are moderate, game-portrait
level, not gore. Keep the flat grey background as given.

## Do NOT

- move, rotate, scale or reshape the head; open or close the mouth more than the input shows (except 37, 11 eyes);
- add hair, clothing, jewellery, helmets, text, frames, borders or a new background;
- change the canvas size, crop, or add anything outside the head's outline;
- change the species look (no human skin, no mammal features).

## Checks before saving each output

Lay the output over its input in your head: the outline, eyes, nostrils and mouth corners must line up within a few
pixels, and the canvas must be 1024×1536. If a draft moved the head or changed its outline, regenerate it once with
that correction; then keep the better draft.

## Records

Write `generated/<CHARACTER>/generation_runs.json`: per slot the prompt used, the output path and whether a
corrective regeneration was needed.
