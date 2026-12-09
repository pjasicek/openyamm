# Arcane sounds v3: the offensive missiles (brief, 2026-12-09)

The user, after playing the v2 set (`../arcane_school_v2_20261208/`): the sounds of the offensive Arcane spells,
"like Arcane Missiles or Magic Arrow or Power Draw", still "sound wrong". Their references for the feel: the arcane
missile and arcane blast spells of a well-known online RPG, and the replicating magic missiles of an action RPG
(both named in the conversation; never name a game, film, character or artist in a prompt or file). 10,000
ElevenLabs credits are approved; online sources are allowed if their licence is CC0 (or CC-BY with credit), with the
provenance recorded.

## Scope

Redo these installed sounds (ids and names stay, so the engine needs no changes):

| Name | Id | Role |
|---|---|---|
| `arcane_arrow_cast` | 47020 | Magic Arrow leaves the hand |
| `arcane_arrow_impact` | 47021 | Magic Arrow strikes |
| `arcane_missiles_charge` | 47006 | Arcane Missiles cast/charge (check in code when it plays) |
| `arcane_missile_launch` | 47007 | each missile leaves: one every 0.3-0.4 s, up to 7 in a row, or held for a whole channel |
| `arcane_missile_impact` | 47008 | each missile strikes |
| `arcane_power_draw` | 47011 | Power Draw (it tears magic out of a monster; a thread flies back to the caster) |

First find in the code and tables exactly when each plays (spell table sound column, projectile effect/impact sound
overrides, `PlayerCommands` volley, Power Draw's return thread), and whether a sound can have random variations
(several files picked at random). If not, make the repeated ones (missile launch and impact) sit well when played
seven times in two seconds: short, not fatiguing, no long tail piling up.

Optional, if it clearly helps: a held channel hum for a solo hero's Arcane Missiles channel, as a new id 47022
`arcane_missiles_channel` (a seamless loop). Install the file and its `sounds.txt` row only; do not change C++.
Say in the report that the loop exists, and the main session will wire it.

## The feel to reach

Energy, not glass. The v2 family is a glass and bowed-metal chord (D Lydian): fine for Time Stop and the wards,
but it is probably what makes these attacks "wrong". Aim for:
- launches: a tight, fast, punchy "vwom"/"zwip" whoosh of violet energy, a phasey/flanged synthetic body, a short
  crackling sparkle tail; Magic Arrow a sharper, lighter single dart, Arcane Missiles a rounder pulsing orb;
- impacts: a punchy, slightly muffled thump with a bright fizzing crackle and a short shimmering burst, no long
  ring;
- the charge: a quick rising resonant whine of gathering energy;
- Power Draw: a sucking, draining pull (reversed, inward, a hum being torn away) with a crackling tether, ending in
  a deep absorbing whump.
Keep a faint shared tonal tint (the family's D) so the school still sounds like one family, but tonal glass and
bells are seasoning here, not the body.

## How

- Work in this folder. Reuse the v2 pipeline (`tools/run_elevenlabs.sh`, `tools/audio/README.md`, v2's
  `audiolib.py`, `mix.py` approach, `measure.py`, `review_page.py`) by importing or copying into this folder; do not
  modify v2's files.
- `plan` first and write the estimate into README.md. Aim for at most 5,000 credits; stop and report before going
  past 8,000. Several takes per sound (prompt variety beats many variants of one prompt).
- Mix at 48 kHz (stereo where useful; positional one-shots may stay mono), loudness in line with the v2
  offensive sounds and the engine's strong spells (v2 README's measurement table). Listen proxy: the v2 measurements
  plus your own (transient sharpness, spectral centroid, length), since you cannot hear.
- Install with a v3 `install.py` (only these ids; every `assets_dev` file is a hard link: write a temp file and
  rename; keep a copy of the v2 files as played in `old_installed/`).
- Review page `review/index.html`: per sound the installed v3 pick, the other good takes, and the v2 file, with
  a short description of what each layer is. Self-contained (audio files beside it, relative links). The main
  session publishes it.
- README.md: what was made, the credits spent (from the ledger), the picks and why, how to rebuild.

## Rules

- Never run git add, commit, stash, restore --staged or reset.
- Shell: simple commands with absolute paths, no `cd` in compound commands, no `rm` on relative paths or globs,
  multi-step work and Python in script files (`python3 -I script.py`), no heredocs into interpreters.
- Do not build C++ and do not touch C++ files: another session builds and runs tests now.
- Game runs only if needed, through `tools/heavy.sh 6` and `./tools/run_game.sh --isolated <unique name>`.
