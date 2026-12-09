# Arcane school sounds, v2 (2026-12-08)

The redo of the Arcane sounds after the user's first play ("thin", "no substance", "should be ARCANE"; Time Stop
"literally epic"): [feedback and lanes](../../../devdocs/plans/arcane_implementation/FEEDBACK_20261208.md), lane S.
Plan: [ARCANE_IMPLEMENTATION.md](../../../devdocs/plans/ARCANE_IMPLEMENTATION.md), phase 4. The v1 set
(`../arcane_school_20261207/`) is kept untouched; its `install.py` is superseded.

## Time Stop sync moments (for lane V's visuals)

Seconds from the start of the installed files (`assets_dev/engine/audio/`), fixed in `mix.py`
(`TS_CAST_IMPACT`, `TS_END_SHATTER`) and measured back from the installed files by `moments.py`:

| File | Moment | Seconds | What happens around it |
|---|---|---|---|
| `time_stop_cast.wav` (47015, 3.00 s) | **creation impact** | **1.10** | 0-1.10 a rising reversed swell sucks in (the last 30 ms silent); at 1.10 the colossal impact, the great clock bell and the glass chord strike; from 1.55 the world's sound drains (low-pass 14 kHz to 200 Hz, a tape-stop slowdown) into a low hum that fades by 3.0 s |
| `time_stop_end.wav` (47019, 2.40 s) | **shatter** | **0.55** | 0-0.55 a reversed suck-in; small glass cracks at 0.25, 0.31, 0.36, 0.41, 0.45, 0.48, 0.51 (the screen cracks spreading, about 0.3 s); 15 ms of silence; at 0.55 the huge glass shatter, a deep boom, shards raining until about 2.0 s, the world's sound rushing back (a low-pass opening from 300 Hz) |

So the creation's shockwave starts 1.10 s after the cast sound starts, and the shatter's break 0.55 s after the end
sound starts (play the end sound 0.55 s before the frozen state lifts, or start the crack visuals 0.30 s after it,
the break at 0.55 s).

## Files

- `jobs.yml`: the ElevenLabs takes (layers, not installed files: `fam_*` family layers shared by several sounds,
  per-sound bodies, the Time Stop parts). `picks.yml`: the tool's picks plus a `choice:` per layer chosen by its
  role from the measurements (`set_choices.py`, the reason under `listening:`). `ledger.json`: every paid request.
- `audiolib.py`: reading/writing, filters, the synthesis (sub drops, struck glass and bell partials, bowed swells,
  glass grains, drones that loop exactly), a synthetic stereo hall, the soft clipper and limiter, the measurements.
- `mix.py`: one recipe per installed sound: takes lined up on their hits plus synthesis, the shared hall, width, and
  a master to a loudness target. Writes `mix/<name>.wav` (16-bit PCM, 48 kHz, stereo) and `mix/report.json`.
- `install.py`: the installer (temp file + rename, `sounds.txt` block 47001-47021). `snapshot_old.py`: the v1 files
  as the game played them, kept in `old_installed/` for the comparison. `measure.py`, `survey_takes.py`,
  `timeline.py`, `adpcm_check.py`, `moments.py`: the listen proxy (below). `review_page.py`: the review page.
  `rejected/`: mixes the user turned down after listening (Mana Storm v2), kept for the comparison.

Rebuild after a `choice:` change: `tools/run_elevenlabs.sh process jobs.yml`, then `python3 -I mix.py`,
`python3 -I install.py`, `python3 -I measure.py`, `python3 -I review_page.py`.

## What the sounds are made of

One family: a glass and bowed-metal tonal core on one chord, D Lydian (D A E G# C#: the raised fourth is the
"magic" colour, not fire, lightning or holy), struck, bowed or reversed; a sub drop or thump for weight; a sparkling
top of tiny glass grains; and one shared synthetic hall (Time Stop a vaster one). Under that, each sound has its own
ElevenLabs takes (31 layers in `jobs.yml`), lined up on their hits; the bell and chord takes are tuned to the
nearest D, E or A. Every recipe is a function of `mix.py` whose docstring says what it layers (the review page shows
them). The master per sound: the shared hall, mono-compatible width (lows centred), a gentle glue compressor, then a
lift to a loudness target through a soft clipper (at most 5 dB into it, 8 for the half-second hits) and a look-ahead
limiter (at most 4 dB), peak -1 dBFS.

## Measurements, old and new (the listen proxy)

`measure.py` (review/metrics.txt, metrics.json). Loudness is the loudest 400 ms as played (BS.1770 momentary, a mono
file counted on both speakers). The engine's strongest spells read -8.0 (Incinerate) to -9.1 LUFS (Meteor Shower's
impact), Inferno -8.9, Armageddon -8.3, with 34-87 % of their energy below 200 Hz. "Tonal" is the share of the
150-6000 Hz energy in spectral peaks; "family key" the share of that peak energy on D E G# A C# (about 0.29 for
unrelated material).

| Sound | Loudness old / new (LUFS) | Below 200 Hz old / new | 200 Hz-3 kHz old / new | Tonal old / new | Family key old / new | Length new |
|---|---|---|---|---|---|---|
| arcane_force_wave | -14.0 / **-7.5** | 1.00 / 0.53 | 0.00 / 0.34 | 0.18 / 0.46 | 0.11 / 0.78 | 2.03 s |
| arcane_silence | -6.1 / **-8.0** | 0.00 / 0.28 | 0.15 / 0.48 | 0.07 / 0.64 | 0.24 / 0.81 | 1.66 s |
| arcane_mark | -7.8 / **-8.0** | 0.00 / 0.25 | 0.43 / 0.41 | 0.80 / 0.92 | 0.35 / 0.47 | 1.84 s |
| arcane_reaver_cast | -6.8 / **-8.0** | 0.00 / 0.23 | 0.02 / 0.69 | 0.31 / 0.50 | 0.94 / 0.64 | 1.53 s |
| arcane_reaver_impact | -11.7 / **-7.5** | 0.00 / 0.50 | 0.02 / 0.22 | 0.06 / 0.50 | 0.12 / 0.73 | 1.85 s |
| arcane_missiles_charge | -8.3 / **-9.5** | 0.00 / 0.22 | 0.76 / 0.34 | 0.62 / 0.66 | 0.26 / 0.44 | 1.25 s |
| arcane_missile_launch | -11.5 / **-10.0** | 0.20 / 0.47 | 0.36 / 0.50 | 0.10 / 0.43 | 0.25 / 0.94 | 0.45 s |
| arcane_missile_impact | -10.6 / **-10.4** | 0.15 / 0.35 | 0.33 / 0.45 | 0.29 / 0.69 | 0.62 / 0.84 | 0.52 s |
| arcane_rune_place | -6.4 / **-8.5** | 0.00 / 0.29 | 0.03 / 0.19 | 0.22 / 0.77 | 0.19 / 0.28 | 1.90 s |
| arcane_rune_detonate | -8.6 / **-7.5** | 0.70 / 0.75 | 0.23 / 0.18 | 0.54 / 0.34 | 0.49 / 0.90 | 2.18 s |
| arcane_power_draw | -5.9 / **-8.0** | 0.00 / 0.27 | 0.08 / 0.50 | 0.45 / 0.86 | 0.26 / 0.49 | 2.10 s |
| arcane_cage_cast | -2.5 / **-8.0** | 0.00 / 0.44 | 0.05 / 0.48 | 0.29 / 0.56 | 0.54 / 0.79 | 2.47 s |
| arcane_cage_break | -12.4 / **-8.0** | 0.00 / 0.44 | 0.02 / 0.14 | 0.05 / 0.74 | 0.07 / 0.82 | 1.80 s |
| arcane_mana_storm (v3) | -7.2 / **-6.5** | 0.43 / 0.56 | 0.19 / 0.35 | 0.05 / 0.05 | 0.39 / 0.42 | 2.41 s |
| time_stop_cast | -10.0 / **-7.1** | 1.00 / 0.49 | 0.00 / 0.48 | 0.02 / 0.74 | 0.14 / 0.69 | 3.00 s |
| time_stop_loop | -22.5 / **-19.0** | 0.98 / 0.92 | 0.02 / 0.04 | 0.86 / 0.77 | 0.09 / 0.32 | 5.75 s |
| time_stop_tick | -19.9 / **-11.0** | 0.00 / 0.59 | 0.85 / 0.40 | 0.43 / 0.17 | 0.22 / 0.52 | 0.75 s |
| time_stop_tick_final | -18.7 / **-9.5** | 0.02 / 0.85 | 0.97 / 0.14 | 0.91 / 0.18 | 0.02 / 0.35 | 1.00 s |
| time_stop_end | -8.9 / **-7.0** | 0.98 / 0.38 | 0.01 / 0.24 | 0.37 / 0.29 | 0.01 / 0.60 | 2.40 s |
| arcane_arrow_cast | -9.2 / **-8.5** | 0.01 / 0.38 | 0.62 / 0.59 | 0.03 / 0.46 | 0.70 / 0.58 | 0.75 s |
| arcane_arrow_impact | -8.1 / **-8.9** | 0.42 / 0.48 | 0.37 / 0.37 | 0.05 / 0.68 | 0.08 / 0.52 | 0.53 s |

What the numbers say: v1 was split into sounds with no low end at all (10 of 19 had nothing below 200 Hz and the
final tick 2 %: bright presence only, "thin") and sounds that were only sub (Force Wave, Time Stop cast and end:
98-100 % below 200 Hz, nothing a small speaker plays). v2 puts every spell between: low end 0.22-0.75 (the Time Stop
bed and final tick deeper on purpose), a body in 200 Hz-3 kHz, a ringing tonal core (tonal 0.3-0.9) mostly on the
family's notes (key 0.5-0.9). The heavy shots sit at or above the strongest
spells (Force Wave, Reaver burst, Rune blast -7.5, Mana Storm -6.5 above Inferno's -8.9, Time Stop -7.0/-7.1 above
Armageddon's -8.3); the medium ones at -8.0 to -8.5; the half-second missile hits at -10 (they repeat up to seven
times); the ticks -11 and -9.5 (v1: -20 and -19); the loop bed -19 (v1 -22.5). Some v1 sounds read louder (Cage cast
-2.5, Power Draw -5.9) because all their energy was in the 2-8 kHz band the loudness weighting lifts: loud and
harsh, not full.

## Mana Storm v3 (after the user's listen, 2026-12-08)

The user heard the v2 Mana Storm as "bells and chimes and idk what": its swirling bowed chord and dense glass grains
made a storm of chimes where a violent blast was wanted. v2 is kept as `rejected/arcane_mana_storm_v2.wav` (the
third column of its row on the review page). v3 is aggressive and not tonal: four new take jobs (`ms2_torrent` x4,
`ms2_tear`, `ms2_growl`, `ms2_attack`: 13 requests, 940 credits at the docs rate, 262 charged) layered in `mix.py`'s
`mana_storm()`: a hard attack (the attack take, a sub hit 70 to 35 Hz), the torrent takes (a distorted roaring wall)
roaring on the family's D through a comb filter, the growl take over a synthesized distorted D-A power chord with a
snarling vibrato, two tears (the tear takes and a fluttering gated rip), crackling hard-clipped discharge, a short
room only; from 0.9 s the storm sweeps out (a low-pass closing 14 kHz to 1.2 kHz as it widens and fades). It stays
in the family by pitch (the D growl and comb: key share 0.42), not by bells.

| | Loudness (LUFS) | Crest | Attack | Below 200 Hz | 200 Hz-3 kHz | Tonal | Chime (1-8 kHz) |
|---|---|---|---|---|---|---|---|
| Inferno | -8.9 | 14.5 dB | 80 ms | 0.41 | 0.57 | 0.05 | 0.09 |
| Armageddon | -8.3 | 11.3 dB | 20 ms | 0.56 | 0.43 | 0.06 | 0.03 |
| Mana Storm v1 | -7.2 | 12.3 dB | 115 ms | 0.43 | 0.19 | 0.05 | 0.04 |
| Mana Storm v2 (rejected) | -7.0 | 13.2 dB | 45 ms | 0.61 | 0.31 | 0.30 | 0.52 |
| **Mana Storm v3** | **-6.5** | **11.1 dB** | **30 ms** | 0.56 | 0.35 | 0.05 | 0.04 |

v3 is louder than both, as dense as Armageddon (crest), hits nearly as fast (30 ms), and has Inferno's and
Armageddon's non-tonal character (chime 0.04 against v2's 0.52). The soft clipper works on 16 % of its samples (the
distortion is part of the sound).

**The other heavy sounds checked for the same mistake** (chime is the bell/chime measure): Force Wave 0.11 and Rune
detonate 0.10 carry a low glass chord ringing under the blast (tonal 0.46 / 0.34 overall, but the ring sits low and
behind the whump, not bells on top); Reaver impact 0.30, from its crystal shatter and chord, which is the point of a
ward bursting. None is the same mistake, so they are unchanged; if the user wants them harsher, each chord is one
`put(...)` line in its recipe. The high chime values are where glass is the subject: Cage cast 0.82 (crystal bars),
Power Draw 0.84, Mark 0.74, Magic Arrow impact 0.73, Time Stop cast 0.70 (the great bell).

## Install format: 16-bit PCM, 48 kHz, stereo

The engine mixes at 48 kHz stereo (engine/AudioSystem.cpp), so these play unconverted; a stereo clip positioned in
the world is panned per channel like a mono one. IMA ADPCM at 48 kHz was measured (`adpcm_check.py`,
review/adpcm_check.txt): its coding error is only 21-42 dB under the signal and 16-22 dB under it above 4 kHz,
where the glass sparkle lives: audible grit on exactly the part that makes these sounds arcane. PCM costs 7.4 MB
for the 21 files (ADPCM 1.9 MB); Hesper's sounds are installed the same way. `install.py --format adpcm` remains
for a size squeeze.

## Credits

ElevenLabs: 92 requests for the first round (31 layer jobs, 3 takes each, the loop 2: 6,960 credits at the docs
rate, 1,929 charged by the API's cost header) and 13 for Mana Storm v3 (940 / 262). In all 105 requests, 7,900 at
the docs rate against the cap of 12,000, 2,191 charged (ledger.json).

## Review

`review/compare.html` (self-contained in review/, the audio copied to review/audio/: per sound the old one as the
game played it beside the new one, what it is made of and both measurements; the engine's strongest spells for
reference). `review/index.html` is the tool's page of every take (it plays from ../out/). Rebuild both with
`review_page.py`.
