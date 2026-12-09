# Arcane Missiles: a new projectile look (brief, 2026-12-09)

The user wants Arcane Missiles to fly a different projectile. Their reference is the arcane missiles of a
well-known online RPG (named in the conversation; never name it in files). Describe and build the look in this
project's own effect system; copy nothing.

## The look to reach

- Each missile: a bright orb, magenta-pink to violet, with a hot white core; it pulses slightly.
- A long, smooth, tapering comet trail that keeps the curve of the flight (the main session is making the missiles
  curve in from alternating sides, so the trail must read well on a curving path), fading from white-pink at the
  orb to violet and transparent; a few sparkle motes shed along it.
- Clearly different from Magic Arrow's dart (`arcane_magic_arrow`) and from the current `arcane_missile`.
- Impact (`arcane_missile_hit`): a compact bright pink-white flash, a small expanding ring and a burst of sparks;
  short, since up to seven land in two seconds.
- A soft violet light as now (`projectiles.yml` binding `arcane_missiles`).

## Where things are

- Bindings: `assets_dev/engine/effects/projectiles.yml` (`arcane_missiles`: flight, impact, light).
- Effects: `assets_dev/engine/effects/authored/projectile_library.yml` (`openyamm:fx/projectile/arcane_missile`,
  `openyamm:fx/impact/arcane_missile_hit`). The library is generated: read
  `level_generation/ui/arcane_school_20261207/README.md` and `scripts/install_fx.py` first and make the change in
  the generator (or wherever the library's Arcane entries really come from), so a rebuild keeps it. Effect
  sprites available: those under `openyamm:effect-sprite/` (check the library and the sprite bindings); new sprites
  from masks the same way `install_fx.py` makes them, if needed.
- Effect components (sprite, ribbon, sprite_system, keys): read how the existing projectile entries use them and the
  effect loader/renderer in `game/fx/` before inventing fields.
- Every `assets_dev` file is a hard link into review mirrors: write a temp file and rename, never edit in place.

## Checking it

- In-game captures, as the effect lane did: `tours/` and `scripts/write_review_tour.py` (an input tour with the game
  slowed; screenshot tours hold the world). Solo and party; outdoors (`oute3.odm`) and one indoor map; close, mid and
  far; also against a bright sky and a dark wall. Game runs through `tools/heavy.sh 6` and
  `./tools/run_game.sh --isolated <unique name>` (read `devdocs/agents/GAME_RUNS.md`).
- Contact sheets (`scripts/capture_sheet.py`) of old vs new; look at them yourself at full size before reporting.
- Write a short README.md here: what the look is made of, the captures, how to rebuild.

## Rules

- Never run git add, commit, stash, restore --staged or reset.
- Shell: simple commands with absolute paths, no `cd` in compound commands, no `rm` on relative paths or globs,
  multi-step work and Python in script files (`python3 -I script.py`), no heredocs into interpreters.
- Do not build C++ or edit C++ files: the main session builds and runs tests now (the effects are data).
