# Arcane guild interiors

The house pictures of the Arcane guilds, one per world, made 2026-12-08:

1. `extract_refs.sh`: reference frames from each world's own guild videos (`refs/`: MM6 `elemall`/`elemfire`, MM7
   `light`/`water`/`fire guild`, MM8 Ravenshore's spell shop `rsplshp`; `refs/probe.txt` their size and length).
2. `run_codex.sh` + `CODEX_BRIEF.md`: one Codex image generation per world with those frames as style references
   (`raw/arc6int.png`, `arc7int.png`, `arc8int.png`). MM6's shows its seated master, as the MM6 guild videos do; MM7
   and MM8 show the room (the proprietor portrait is drawn separately there).
3. `encode.sh`: 460 x 344 Theora house videos, 15 fps, 4 s, a gentle brightness pulse that loops, a silent Vorbis
   track (`out/<name>.ogv`, and the 460 x 344 still `out/<name>.png`).

Installed as `assets_dev/worlds/<world>/videos/Houses/<name>.ogv` by phase 5 of the
[Arcane implementation](../../../../devdocs/plans/ARCANE_IMPLEMENTATION.md).
