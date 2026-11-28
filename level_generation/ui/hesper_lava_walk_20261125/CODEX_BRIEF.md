# Codex brief: Lava Walk HUD indicator pieces (Hesper, 2026-11-25)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/hesper_lava_walk_20261125/` (`raw/` and `masters/`). Do not change existing
  masters or records. No builds, no code changes, no other files touched.

## What this is

Lava Walk is a party buff (the party walks on lava for 30 minutes). Its HUD movement indicator sits in the same place
as the engine's HD Water Walk indicator (a man walking on a round disc of water, seen from slightly above) and the Fly
indicator (a winged sandal). It is a small looping animation assembled by a script: a still painting of a pair of boots
on a slab of lava, over which the script lays flickering flame tongues, rising embers and a pulsing glow in the lava
cracks. You paint the two still pieces.

`art.json` lists the pieces: `kind`, `file`, `subject`. The prompt names the list positions to do in this run; do
those, one image generation each.

## Input (attached image)

1. `refs/refs_hud.png`: top row, four frames of the engine's HD Water Walk indicator (2x nearest): framing and
   viewpoint authority (a round disc seen from about 30 degrees above, filling the icon's width, its ragged rim
   dripping, the figure standing on it). Bottom row, the HD Fly indicator (winged sandal) and the Fleet Foot indicator
   (winged boot): style authority for the boot painting (crisp dark outline, soft painterly shading, saturated colour,
   readable at 128 px).

## HUD base (kind `hud_base`)

- A **pair of sturdy ankle-high leather boots, no legs, no person**, standing on an **oval slab of lava** seen from
  about 30 degrees above, exactly the viewpoint and size of the Water Walk water disc (input 1, top row): the slab is a
  wide flat ellipse filling almost the full width of the picture and its lower half, about 2.2 times as wide as it is
  tall on the picture.
- The boots stand in a walking stance near the slab's centre, in **three-quarter side view with the toes pointing to the
  right**: the front boot a little to the right and lower, flat on the lava; the rear boot to the left and higher, its
  heel slightly lifted. Together the boots are about half as tall as the slab is wide. Dark oxblood-red leather with
  black soles, black laces and dark steel buckles; the lower edges and soles lit warm orange from the lava beneath.
  Painted like the Fly sandal and Fleet Foot boot (input 1, bottom row): crisp dark outline, soft painterly shading.
- The slab: a crust of **obsidian-black cooled rock broken into irregular plates by a network of cracks glowing lava
  yellow at their centres and ember orange at their edges**, a few small pools of molten yellow-orange; the cracks
  clearly visible around and between the boots. Its rim is ragged, with a thin curtain of short molten drips hanging
  below the front edge (like the drips under the Water Walk disc), glowing orange to dark oxblood at their tips.
- **No flames, no smoke, no sparks, no embers in the air, no sparkles** (the script adds the flames and embers). No
  text, no frame.
- **Transparent background** (true alpha) around the boots and the slab; no painted background, no checkerboard, no
  glow halo filling the corners.

## HUD flames (kind `hud_flames`)

- **Three separate small flame tongues side by side**, well spaced with clear black between them, each standing
  upright on its own base: one slim and tall (about three times as tall as wide), one medium, one short and wide with
  two tips. Each tongue: a bright pale lava-yellow core at its base, ember orange in the middle, deep orange-red tips
  fading into the dark; soft but crisply shaped painterly fire in the style of a classic fantasy RPG icon, not
  photographic, not smoke.
- **Flat pure black background (#000000)** everywhere outside the flames (the script derives the transparency from the
  brightness), no embers, no smoke, no ground, no text.

## Output

- Save every raw generation as `raw/<file stem>_<n>.png`.
- Masters (RGBA for the base, RGB for the flames): crop to the visible content with about 12 px margin (transparent
  for the base, black for the flames), scale so the longer side is 768 px: `masters/<file>`.
- Records: `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path),
  `prompt`, `selected`, `reason`.
- Check each result against its kind's rules (subject, viewpoint, boots facing right, no flames on the base, true
  transparent background on the base, pure black around the flames, no text). Retry at most once with one targeted
  correction if a check fails.
- Skip any entry whose master already exists, so a rerun resumes.

## HUD base, second composition (kind `hud_base_v2`)

The first base (`masters/hud_base.png`, attached as input 2 when this entry is run) is right in style, colour, slab
and drips, but too flat for the icon: ankle boots on a wide slab leave the upper half of the icon empty and read too
small at 48 px. Paint it again with these changes only:

- **Tall boots**: knee-high riding boots (the shaft about 1.4 times as tall as the foot is long, like the Fleet Foot
  boot in input 1, bottom row right), same oxblood leather, black soles, a dark strap with a steel buckle at the ankle
  and one at the top of the shaft, black laces at the instep, lower edges lit orange from below.
- **Bigger boots, smaller slab**: from the top of the higher boot to the lowest drip the picture is about as tall as
  it is wide (square overall). The slab is a flat ellipse about 2 times as wide as it is tall (without the drips) and
  fills the lower 45 % of the picture; the boots stand on it near its centre, the pair together about half as wide as
  the slab, the higher boot's top close to the top of the picture.
- The same walking stance and three-quarter side view, toes to the right: rear boot to the left and higher on the
  slab, heel slightly lifted, front boot to the right and lower, flat. A little space between the two boots.
- Everything else as for `hud_base`: cracked obsidian plates with lava-yellow/ember-orange cracks and a few small
  molten pools (one pool left of the boots, one right, one in front), a curtain of short molten drips under the front
  rim, no flames, no smoke, no embers, no sparkles, no text, true transparent background.
