# Lava Walk HUD indicator (Hesper, 2026-11-25)

Lava Walk is a party buff (Hesper's Ember Skin font: the party walks on lava for 30 minutes). This project makes its
HUD movement indicator in the style and framing of the engine's HD Water Walk (`spell27`) and Fly (`spell21`)
indicators: a pair of tall oxblood boots standing on an oval slab of cracked lava, with flickering flame tongues,
rising embers and breathing lava cracks. Only the fire moves; the boots are identical in every frame.

Installed (lowercase, 0644, 128 x 128 RGBA PNG): `assets_dev/engine/icons_x2/lavawalk01.png` .. `lavawalk08.png`.
The icon-frame rows and bindings are added separately (eight frames like `spell27`/`fleetfoot`: 8 ticks on the first
row, a seamless loop).

Previews: `previews/hud_sheet.png` (Water Walk, Fleet Foot and Lava Walk frames, each with frame 1 at 48 px),
`previews/hud_loop.gif` (the three loops side by side at game pace, 0.16 s a frame), `previews/hud_loop_48.gif` (the
same at 48 px), `previews/hud_moving.png` (pixels that change in the loop: the fire, the cracks and the soles where
two flames lick them; never the boots).

## HUD indicator

- Codex paints the still pieces from [CODEX_BRIEF.md](CODEX_BRIEF.md) and [art.json](art.json), with
  `refs/refs_hud.png` (HD Water Walk frames for the framing, HD Fly and Fleet Foot for the painting style):
  `masters/hud_base_v2.png` (tall boots on the slab, true alpha) and `masters/hud_flames.png` (three flame tongues on
  black). The first base (`masters/hud_base.png`, ankle boots on a wider slab) was too flat and read too small at
  48 px; it is attached to the second run as the style reference and is not used.
- `scripts/build_hud.py` fits the base into Water Walk's disc box (x 5..123, bottom at 122), cuts the three tongues by
  connected components (alpha from brightness) and composites each frame at 512 px, downsampled once (Lanczos):
  - eight flame tongues on the pools and the slab around the boots (two lick the rear heel and the front toe), each
    flickering with its own phase: height +-13 %, width against it, a sway wave travelling up the tongue, brightness;
  - seven embers that rise from the cracks over one loop each, fading in and out, with staggered starts;
  - the lava cracks (green well above blue, so the boots stay out) brighten and warm toward lava yellow in a slow
    wave whose phase varies across the slab.
  Everything is periodic over the eight frames, so 8 flows into 1 with no jump or hold.

## Regenerate

```
cd level_generation/ui/hesper_lava_walk_20261125
python3 -I scripts/make_refs.py
scripts/run_batch.sh            # first base and the flames (skips existing masters)
ONLY=v2 scripts/run_batch.sh    # the second base, used
python3 -I scripts/build_hud.py
python3 -I scripts/preview_hud.py
for k in 01 02 03 04 05 06 07 08; do
    install -m 0644 out/lavawalk$k.png ../../../assets_dev/engine/icons_x2/lavawalk$k.png
done
```

Spend: no paid API calls; 4 image generations on the Codex subscription (base 2, flames 2).
