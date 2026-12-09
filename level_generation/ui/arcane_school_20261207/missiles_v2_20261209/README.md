# Arcane Missiles: the comet look (2026-12-09)

Brief: [BRIEF.md](BRIEF.md). A new flight and impact for Arcane Missiles, built in the effect data only (no engine
change). The binding is unchanged: `assets_dev/engine/effects/projectiles.yml` `arcane_missiles` (flight
`openyamm:fx/projectile/arcane_missile`, impact `openyamm:fx/impact/arcane_missile_hit`, the soft violet light).

## What the look is made of

Generator: `tools/fx/generate_projectile_effects.py`, `arcane_school_effects()` (colours `MISSILE_PINK`,
`MISSILE_WHITE`, `MISSILE_VIOLET`). Sizes are sprite scales (x 128 units for the quad; the glow's bright part is about
55 % of it) and ribbon widths in world units.

Flight (`arcane_missile`):

- The orb, four stacked `glow` sprites: a wide violet halo (1.25, mostly transparent), the magenta-pink body (0.52,
  breathing 86-112 % every 0.16 s), a pale pink inner glow (0.28) and a white-hot core (0.13).
- The comet tail, two ribbons on a new texture `arcane_comet_trail` (procedural, `install_fx.py`: mostly bright with
  a few soft strands that wave along the trail, so the tail is one smooth body that shimmers as it scrolls, not the
  broken flame of `trail_noise`):
  - a soft veil, 30 units wide at the orb, tapering to 5 %, pink at the head turning violet and fading by its end;
    560 units long at most, 0.3 s lifetime, slight erosion at the tail;
  - a narrow white-pink core strand (9 units, `core` 1.0 white line), pink by 15 % of its length, violet by 45 %,
    gone by 80 %; 420 units, 0.22 s.
  - Both sample every 6 units (the old trail: 12-14), so a turning missile draws a round tail. Both start 0.035 s
    after launch, so the tail does not stretch from the caster's eye across the screen at the launch.
- Sparkles: `soft_star` motes shed every 38 units, white-pink to violet, drifting and spinning, 0.55 s.
- Gone from the old look: the lilac `flare_star`, the jittering cyan `trail_electric` arc and the cyan motes.

Impact (`arcane_missile_hit`, 0.5 s, was 0.7):

- a brief magenta bloom (0.28 s), a pink-white flash that swells and shrinks (0.16 s), a white core pop (0.09 s);
- a pink ring expanding to about 150 units across (0.26 s);
- 12 white-pink sparks flung out (velocity-stretched, 0.28 s) and 5 spinning sparkles (0.4 s).
- No more crystal shards (those stay with Spell Reaver).

## Captures

`captures/old/` (before) and `captures/new/` (after), per tour (`scripts/write_tours.py`, cameras in
`scripts/run_captures.sh`), each scene a 60 fps recording (`<scene>.mp4`, a half-speed `<scene>_half.webm`), 20
frames (`<scene>_<ms>.png`, ms from the recording start) and `<scene>_sheet.png`:

- `outdoor_cross`: missiles fired from point to point across the view (`projectile spell 138`), so the tail is seen
  from the side: `cross_close` (450 units out), `cross_mid` (1000), `cross_far` (2200, against the sky),
  `cross_dive` (a high diagonal against the sky).
- `outdoor_party`: New Sorpigal's gate road at noon, cast by the party (`projectile cast 138`, three casts 0.3 s
  apart): `side`, `far`, `sky` (a griffin high up: flights against the bright sky, homing on a moving flyer),
  `curve` (see below), `night` (23:00, dark backdrop).
- `outdoor_solo`: the same road in a MAW solo run (first-person view): `side`, `far`.
- `indoor_party`: 6d05's dark entrance corridor: `side`, `far`.

`captures/compare/<tour>_<scene>.jpg` (old row above new) and `..._crop.jpg` (close crops, a row per frame, old
left, new right), the same frames (`scripts/compare.py`). `captures/scout/`, `tours/scout_6d05.yml` and
`scripts/scout_indoor.sh` picked the dark indoor backdrop. `captures/` is git-ignored (about 1.5 GB with the videos).

Notes from the runs:

- The console's `projectile cast` fires one missile per cast (the volley is driven by the player command path), so
  the scenes cast three times, 0.3 s apart (a Grandmaster volley's interval).
- A party missile flies at roughly 6000 units a second: about 100 units a frame at 60 fps, close to camera for 2-3
  frames, at a target 1500 units out in about 15 frames. The tail gets a new point at least every frame, so a curve is
  drawn as chords of about 100 units whatever the sample distance.
- Curves: this build's missiles fly straight (they home onto the target from launch); the `curve` scene (a goblin that
  dies to the first missile, a golem off to the side) produced no visible turn, and the griffin moves too little.
  The tail was checked on straight flights from every side and on the slight homing turns at the griffin.

## Rebuild

1. `python3 -I ../scripts/install_fx.py arcane_comet_trail`: the trail texture, its sprite, binding and provenance,
   then the effect library (`tools/fx/generate_projectile_effects.py`). Without a sprite name it reinstalls every
   Arcane sprite.
2. `bash scripts/run_captures.sh <label> [outdoor_party] [outdoor_solo] [indoor_party] [outdoor_cross]`: the capture
   runs (through `tools/heavy.sh 6`; `scripts/write_tours.py` writes the tours) and the frames and sheets
   (`scripts/extract_frames.py`).
3. `python3 -I scripts/compare.py`: the old-vs-new sheets.
