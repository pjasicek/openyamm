# Codex brief: Arcane guild face textures

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to save, crop and resize your
  own outputs. One image generation per texture you are asked to do (a second only if the first is clearly wrong).
- Write only into `level_generation/projects/arcane_guilds/textures/raw/`. No other files, no builds, no code.

## What this is

New buildings, the guilds of a tenth magic school (Arcane: magic itself; its colours are violet and lilac with pale
highlights; its sign is a four-pointed star, often in a ring), are added to the towns of a classic first-person
fantasy RPG. Their face textures are **edits of the towns' own textures**, so the new buildings match the old ones.
`textures/art.json` lists them: `name` (output file `raw/<name>.png`), `source` (the original texture, attached),
`edit` (what to change) and `mode`.

## How to paint

- The attached image is the original texture at four times its game size. Produce the **same texture, the same size
  and framing, with only the change described in `edit`**. Everything the edit does not name stays as it is: layout,
  materials, colours, brightness and the positions of every joint, frame, edge and block.
- Look: a sharp, detailed photograph-like painting of real materials at about 4 pixels per centimetre, like the
  original. Flat, even, straight-on view; **no baked lighting, glare, shadows from outside the texture, vignette or
  perspective**. The violet must sit in the scene like a real material or soft glow, not as a neon overlay.
- Fill the whole canvas edge to edge; no border, no frame added, no background beyond the texture.
- **No text, letters, numbers or real-world symbols**: no crosses, pentagrams, hexagrams, ankhs, runic or other real
  alphabets, zodiac signs. Stars are four-pointed. Glyphs that are already in the original may stay.
- `mode: box`: the change is confined to the area the edit describes; the game keeps the original pixels elsewhere,
  so keep the rest identical in position.
- `mode: tile`: the whole texture changes material; it repeats on both axes in the game, so keep the original's
  rows, spacing and overlap and make the left/right and top/bottom edges continue into each other.

## Output

Save `raw/<name>.png` at the size of the attached image (or larger with the same aspect). In your final message list
each file and one line on what you changed.
