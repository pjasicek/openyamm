# Time Stop: creation and shatter (lane V, 2026-12-08)

The screen effect of the Arcane spell Time Stop (plan: `devdocs/plans/ARCANE_IMPLEMENTATION.md` phase 4; the user's
feedback: `devdocs/plans/arcane_implementation/FEEDBACK_20261208.md` lane V). Engine code:
`game/fx/TimeStopScreenEffect.{h,cpp}` (timeline, fracture, shatter geometry), `game/render/CinematicGrading.cpp`
(the world's screen pass and its Time Stop variant), shaders `fs_cinematic_grading.sc` (`TIME_STOP=1`),
`vs_time_stop_shard.sc`, `fs_time_stop_shard.sc`, `time_stop.sh`; `GameplayFxService` (sounds, the dial).

## Folders

- `CODEX_BRIEF.md`, `scripts/run_codex.sh`: the great clock sigil, one Codex image generation run
  (`raw/sigil_great_clock_<n>.png`, record `raw/runs_sigil_great_clock.json`; the third take is the master
  `masters/sigil_great_clock.png`, a white-on-black line mask).
- `scripts/install_sigil.py`: installs it as `assets_dev/engine/icons_x2/time_stop_sigil.png` (white, alpha = the
  line thickened a pixel plus a soft glow). The cracks and shards are procedural (no art).
- `tours/`, `scripts/write_tours.py`, `scripts/run_captures.sh`, `scripts/extract_frames.py`: the captures. Each
  tour casts Time Stop (`projectile cast 143 nearest 10 4`: a 5 s stop) with the HUD off while `video start` records
  at 60 game frames a second, then casts again with the HUD on and captures the dial. The frames are taken at fixed
  offsets from the cast (found from the impact flash, 1.10 s after it) and from the break (5.0 s after the cast).
- `captures/outdoor/`, `captures/indoor/` (New Sorpigal's gate at noon; 6d01's hall): `creation_<ms>.png` (ms from
  the cast), `shatter_m<ms>.png` / `shatter_p<ms>.png` (before / after the break), `*_sheet.png`, previews
  `creation.webm`, `shatter.webm` (real time), `*_half.webm` (half speed), `*.gif`, and `dial_hud.png`.
- `scripts/run_perf.sh`, `tours/perf.yml`, `captures/perf/`: the frame cost runs (`run_perf.sh default`;
  `run_perf.sh post_off --set video.cinematic_grading=false --set video.ambient_occlusion=false --set video.bloom=false
  --set video.antialiasing=off --set video.sharpening=0 --set video.surface_reflections=false`), summarised by
  `python3 -I scripts/perf_summary.py <isolated run folder>` (per-second [FramePerf] medians before the cast and
  during the stop, hitches and loads). 2026-12-08, 1600x900: GPU p50 1.60-1.62 ms before / 1.56-1.67 ms during at
  default settings (no measurable change); 1.62 / 2.57 ms with every post effect off (the forced world target).
- `scripts/list_stale_frames.py [--delete]`: frame PNGs left from an earlier offset list.

## Rebuild

`bash scripts/run_codex.sh` (only if the master is missing), `python3 -I scripts/install_sigil.py`, build the game,
then `bash scripts/run_captures.sh [outdoor] [indoor]`.
