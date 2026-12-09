# Arcane sounds v3: the offensive missiles and Time Stop's cast (2026-12-09)

The brief: [BRIEF.md](BRIEF.md). After playing the v2 set (`../arcane_school_v2_20261208/`), the user said Magic Arrow,
Arcane Missiles and Power Draw still "sound wrong". The user's references were well-known energy missile and blast
spells; prompts and files name no game. v2 built these attacks on the school's struck glass chord and bells (D
Lydian). v3 rebuilds the six as energy, not glass. The other Arcane sounds stay as v2 installed them.

Review page: [review/index.html](review/index.html). It is self-contained: the audio is copied into `review/audio/`.

## When each sound plays (found in the code, 2026-12-09)

| Name | Id | When |
|---|---|---|
| `arcane_arrow_cast` | 47020 | Magic Arrow's spells.txt sound: the projectile's release sound (`GameplayProjectileService::buildProjectileReleaseAudioRequest`), placed at the casting hand. |
| `arcane_arrow_impact` | 47021 | The projectile's impact: the spell's sound id + 1 (`buildProjectileImpactAudioRequest`), at the struck point. |
| `arcane_missile_launch` | 47007 | The release sound of every missile. The first leaves at the cast. `PlayerCommands::advanceMissileVolley` sends the rest one every 0.4 / 0.35 / 0.3 s (Expert / Master / Grandmaster, `ArcaneSpell::missileIntervalSeconds`), 3 / 5 / 7 in all. A solo hero's channel sends them as long as it lasts. |
| `arcane_missile_impact` | 47008 | Every missile's impact (sound id + 1). |
| `arcane_missiles_charge` | 47006 | **Never played.** Nothing in the code or the tables refers to 47006. It is remade anyway, as a quick charge-up the main session can wire if it wants one. |
| `arcane_power_draw` | 47011 | Power Draw is an actor effect, not a projectile. `GameplaySpellService` plays its spells.txt sound once at the cast, in the UI group, not positional. The tear on the monster is immediate. The return thread (`projectiles.yml` `return_flight`, `WorldFxSystem`) flies back in 0.45-1.3 s and has no sound of its own. |

**Random variations: not supported.** A sounds.txt id names one file (`SoundCatalog`), and nothing picks among
several files. `GameAudioSystem::playAssetInstance` takes a pitch, but only actor sounds use it; projectile release
and impact sounds play at pitch 1. A volley therefore repeats the same launch and the same hit up to seven times in
about two seconds, or for a whole channel. v3 is built for that:
- the launch is 0.32 s and the hit 0.35 s, with no ringing tail;
- in the volley preview (`mix/volley_*.wav`: seven launches 0.3 s apart, each hit 0.35 s after its launch) the
  shots stay separate (the contour dips between them), where v2's glass E ring piled into a held tone;
- the volley's peak loudness matches v2's (-5.7 / -6.0 LUFS).

A small random pitch per play (for example ±1 semitone through the existing pitch option) would make the repeats
less mechanical. That is engine work for the main session.

**The channel loop exists:** `arcane_missiles_channel`, id 47022 (`assets_dev/engine/audio/arcane_missiles_channel.wav`
and its sounds.txt row after 47021). The engine does not play it yet; the main session wires it (for example
`playLoopingSound` while `Character::channelledSpellId` is Arcane Missiles). It is a 3.50 s seamless loop at -23 dBFS
RMS (-20 LUFS at its loudest 400 ms), so it sits under the launches. The step from its last sample to its first is
0.009, against inner steps up to 0.23.

## What the sounds are now

The installed v3 layers, from each recipe's docstring in `mix.py` (the review page shows the same text):

| Sound | Length | Loudness (LUFS, max 400 ms) | Layers |
|---|---|---|---|
| arcane_arrow_cast | 0.42 s | -8.5 | take `ar3_cast_whip/v2` (a thin energy whip-crack zipping away) and `ar3_cast_zwip/v1` (a bright burst); a synthesized zap gliding from 3.5 kHz down to D5 through a flanger jet; a light sub thump (130 to 73 Hz); a crackle tail |
| arcane_arrow_impact | 0.45 s | -8.8 | take `ar3_hit_thump/v2` (a tight muffled thump) and the bright fizz of `ar3_hit_thump/v1`; a plasma pop (a saw burst dropping from 1.4 kHz to D4 through a closing low-pass); a muffled sub thump (110 to 37 Hz); a short shimmering fizz burst; crackle; no ring |
| arcane_missile_launch | 0.32 s | -10.0 | take `am3_launch_vwom/v1` (a round "vwom" whoosh) and the first 0.2 s of `am3_launch_bend/v2` (a zap bending down); the synthesized orb (detuned saws on D3 through a closing resonant low-pass, throbbing at 30 Hz, a flanger jet); a falling flanged whoosh; a small sub thump; a pinch of crackle |
| arcane_missile_impact | 0.35 s | -10.0 | take `am3_hit_discharge/v2` (a compact whump with crackling discharge) and `am3_hit_sizzle/v2` high-passed (the sizzle); a plasma pop dropping from 1 kHz to D3; a muffled sub thump; a fizz burst; crackle dying within 0.2 s |
| arcane_missiles_charge | 0.95 s | -9.7 | take `am3_charge_whine/v1` (a rising whine and a pulsing hum speeding up); a synthesized whine climbing D4 to D6, its vibrato speeding up, through a resonant band-pass and a flanger; a low D/A hum swelling; crackle thickening; a rising flanged whoosh; it stops at the peak |
| arcane_power_draw | 1.85 s | -8.0 | a grab (a fluttering rip, a small thump); take `pd3_suck/v1` (a reversed rush whose abrupt end lands on the absorb at 1.12 s) and a synthesized rush sweeping up from 300 Hz to 7 kHz; a hum torn away (a D/A saw drone bending down, its tremolo speeding up, chopped by a fluttering gate) over take `pd3_vacuum/v1`; take `pd3_tether/v1` band-passed and flanged, with crackle along it; at 1.12 s the absorbing whump: take `pd3_absorb/v1` (a low boom near A2), a plasma pop onto D3, a sub drop from 90 to 37 Hz, a muffled thump, a brief fizz |

Every mix ends the same way: a small dry room (0.28 s, not v2's hall), mono-compatible width, gentle glue, then a
master to the loudness target. The master uses a soft clipper (up to 8 dB) and a limiter (up to 4 dB), peak -1 dBFS.
The files are 16-bit PCM, 48 kHz, stereo, like v2. The family's D is only a tint now: the orb sits on D3, the zaps
and pops land on D, the whine climbs from D4 to D6, the torn hum and charge hum are D/A, and the subs fall to D1.

## Measurements: v2 against v3 (the listen proxy)

From `measure.py` (`review/metrics.txt`). "Tonal" is the share of 150-6000 Hz energy in spectral peaks. "Chime" is
the same measure at 1-8 kHz, where glass and bells sit. "Noisy" is spectral flatness. "Tail" is the time from the
loudest moment until the sound stays 40 dB down.

| Sound | Loudness v2 / v3 | Length v2 / v3 | Tonal v2 / v3 | Chime v2 / v3 | Noisy v2 / v3 | 3-8 kHz v2 / v3 | Below 200 Hz v2 / v3 | Tail v2 / v3 |
|---|---|---|---|---|---|---|---|---|
| arcane_arrow_cast | -8.5 / -8.5 | 0.75 / 0.42 s | 0.46 / 0.08 | 0.15 / 0.08 | 0.00 / 0.28 | 0.03 / 0.35 | 0.38 / 0.09 | 0.57 / 0.26 s |
| arcane_arrow_impact | -8.9 / -8.8 | 0.53 / 0.45 s | 0.68 / 0.15 | 0.73 / 0.06 | 0.05 / 0.40 | 0.12 / 0.20 | 0.48 / 0.25 | 0.37 / 0.36 s |
| arcane_missile_launch | -10.0 / -10.0 | 0.45 / 0.32 s | 0.43 / 0.09 | 0.04 / 0.06 | 0.01 / 0.24 | 0.02 / 0.11 | 0.47 / 0.34 | 0.28 / 0.27 s |
| arcane_missile_impact | -10.4 / -10.0 | 0.52 / 0.35 s | 0.69 / 0.18 | 0.52 / 0.17 | 0.05 / 0.31 | 0.17 / 0.20 | 0.35 / 0.37 | 0.37 / 0.24 s |
| arcane_missiles_charge | -9.5 / -9.7 | 1.25 / 0.95 s | 0.66 / 0.21 | 0.51 / 0.19 | 0.06 / 0.08 | 0.35 / 0.19 | 0.22 / 0.07 | 0.83 / 0.06 s |
| arcane_power_draw | -8.0 / -8.0 | 2.10 / 1.85 s | 0.86 / 0.23 | 0.84 / 0.08 | 0.02 / 0.19 | 0.18 / 0.16 | 0.27 / 0.48 | 1.78 / 0.63 s |

What the numbers say:
- The glass is gone. Tonal fell from 0.43-0.86 to 0.08-0.23, and chime from as high as 0.84 to at most 0.19. The
  spectrograms (`spectra.py`) show the change: v2's held horizontal lines of ringing partials became v3's broadband
  sweeps, bursts and crackle.
- v3 is noisier (flatness 0.2-0.4 against 0.0-0.05), the character of energy rather than tone.
- v3 is brighter where v2 was dull: the 3-8 kHz share of the launch went from 0.02 to 0.11 and of the arrow cast
  from 0.03 to 0.35, the zip and fizz the brief asked for.
- Attacks stay at 0-10 ms on the hits and launches. Tails are shorter: Power Draw ends 1.2 s sooner after its
  whump, and the charge stops dead at its peak.
- Loudness is unchanged (v2's targets). The arrow impact reaches -8.8 against its -8.5 target with 4 dB of limiting,
  as v2 did (-8.9): its sub thump takes the headroom.
- The charge's whine and Power Draw's torn hum are tonal on purpose. The charge's tonal share is still only 0.21: the
  rising whine sits over a noisy, crackling body.

Takes were chosen by role from `review/takes.txt` (`survey_takes.py`: per take its contour, pitch glide, flatness,
crackle and bands) and from spectrogram sheets.
- `am3_launch_bend/v2` has the clearest falling zap (2.4 kHz to 133 Hz).
- `am3_launch_vwom/v1` is the round low-mid whoosh body.
- `pd3_suck/v1` is a reversed rush that stops abruptly: the pull into the whump.
- `am3_charge_whine/v1` shows rising harmonic lines that stop at the top.
- `am3_channel_buzz/v1` is a low hum whose strongest peak is 72 Hz, about D2.

The alternative mixes on the review page use the same recipe with other takes:
- `swell` for the charge is a single cleaner whine, more tonal (0.44).
- `throb` for the launch is brighter (3-8 kHz 0.37).
- `siphon` for Power Draw has a longer pull.

You cannot hear any of this, so the alternatives are there for the user to choose by ear.

## Credits

`tools/run_elevenlabs.sh plan` before any request estimated 26 jobs (several prompts per sound, two takes each) at
2,296 credits at the docs rate (40 per requested second). Budget: 5,000 in jobs.yml; 10,000 approved; stop before
8,000.

Spent (`ledger.json`): 52 requests, **646 credits charged** by the API's cost header, 2,296 at the docs rate. There
was no second round.

## Time Stop: the instant freeze

The brief: [BRIEF_TIME_STOP.md](BRIEF_TIME_STOP.md). The user found the v2 cast (a 1.1 s rising swell, then the
hit) too slow, and the sound not fitting. The screen's flash now lands 0.12 s after the cast
(`TimeStopCastImpactSeconds`, changed in C++ by the main session), so the new `time_stop_cast` (47015) puts its
impact at 0.12 s from the file's start. `time_stop.py` makes it and `moments.py` measures it.

What it is made of (2.00 s; -8.9 LUFS momentary max against v2's -7.1, with 6 dB of limiting already used on the hit):

- **0 to 0.11 s, the lead.** A quiet suck-in (about 15 dB under the hit): the last 0.11 s of a reversed-swell take
  (`ts3_suck/v2`) with a synthesized rising rush. It cuts off at 0.11 s, leaving 10 ms of silence before the hit.
- **0.12 s, the impact.** Every layer is placed by its onset, not by its loudest point:
  - a sub boom (`ts3_freeze_hit/v2`), with a heavy dense low under it (`ts3_halt/v2`);
  - a sub drop from 80 Hz to D1, and a punchy thump from 170 Hz to D1;
  - a deep gong-clang (`ts3_clang_gong/v1`, tuned 2.5 semitones down to D);
  - quieter, a clock-hammer strike (`ts3_clang/v1`, tuned to D or A);
  - a synthesized D2 bell;
  - a burst of air choked dead after 60 ms.

  The lows go through a soft saturator, so the weight still shows on small speakers. The hit holds for 40 ms, then
  decays.
- **From 0.22 s, the world stretching and dying.**
  - Everything slows like a stopping tape: the pitch falls to a quarter speed over 1.3 s.
  - A low-pass closes from 12 kHz to 220 Hz at the same time.
  - A tape-stop take (`ts3_tapestop/v2`, rumble and noise dragged to a halt) plays under it.
- **Left hanging.** A frozen high shimmer (`ts3_frozen_shimmer/v2`) and a faint held D5/A5, over a low D/A hum that
  hands over to the loop.

**Measured in the installed file:**

- The onset (the first millisecond within 15 dB of the loudest) is at **0.120 s**.
- The sharpest rise (82 dB in 5 ms) ends at 0.124 s.
- The loudest 5 ms is at 0.130 s, and the loudest 20 ms starts at 0.12 s.
- v2's cast measured 1.104 s for the same rise.

**Alternatives in `mix/alt/`, on the review page:**

- "slam": a lower, rounder boom (`ts3_slam/v1`), with the second gong take as the strike.
- "machine": a power-down drone take as the slowdown, and the second clang take.

Both alternatives also rise sharpest at 0.124 s.

**The rest of Time Stop is unchanged:**

- The loop (47016, -19 LUFS) starts on the same frame as the cast and plays under it. It is a deep D/A drone with a
  faint held glass tone and a slow muffled pulse, the stillness the brief asks for. The cast's tail hum and held tone
  are on its notes, so the loop stays.
- By 1.0 s, when the first tick can play, the cast is 12 dB under its hit and low-passed. The ticks (47017, 47018)
  peak at -1 dBFS above it, so they do not clash.
- The end shatter (47019) still breaks at 0.55 s (measured: sharpest rise ends 0.552 s). It plays at the end, away
  from the cast.

**Credits:** 20 requests (10 prompts, two takes each), 408 charged, 1,480 at the docs rate. The whole v3 folder has
used 1,054 charged and 3,776 at the docs rate.

## Files and rebuild

- `jobs.yml`: the 26 missile take jobs and the 10 Time Stop ones (`ts3_*`). `ledger.json`, `raw/` (git-ignored) and
  `out/` hold the paid requests and the processed takes. `picks.yml` holds the tool's automatic picks; the mixes name
  their takes themselves in `PICKS` and `ALTERNATES` in `mix.py` and `time_stop.py`.
- `audiolib.py`: a copy of v2's (reading, writing, filters, the master, the measurements).
- `mix.py`: the recipes and v3's own synthesis:
  - zaps: band-limited saws gliding through a flanger;
  - the orb: detuned saws, a resonant state-variable low-pass sweep, a 30 Hz throb;
  - the plasma pop, the muffled thump, the fizz burst;
  - crackle that thins and softens;
  - the rising whine and the torn hum;
  - the channel loop and the volley preview.

  It writes `mix/<name>.wav`, `mix/alt/`, `mix/volley_v2.wav`, `mix/volley_v3.wav` and `mix/report.json`.
- `time_stop.py`: Time Stop's cast (impact at 0.12 s) and its two alternatives; `moments.py` measures the impact
  in the installed cast and the shatter in the installed end.
- `install.py`: installs only the six ids, 47015 (Time Stop's cast) and 47022. Every file is written to a temporary
  file and renamed. It checks that the sounds.txt ids carry the expected names and adds only the 47022 row. **v2's
  `install.py` rewrites the whole 47001-47099 block from v2's mixes**: if it is ever run again, rerun this one after
  it.
- `snapshot_old.py`: copied the v2 files, as the game played them, to `old_installed/` before the install.
- The listen proxy:
  - `measure.py` and `listen.py`: contour, pitch glide, flatness, crackle, and lone clicks after the hit;
  - `survey_takes.py`;
  - `spectra.py`: spectrogram contact sheets through ffmpeg;
  - `review_page.py`: writes the review page.

Rebuild after a change to a pick or a recipe: `bash level_generation/sounds/arcane_school_v3_20261209/rebuild.sh`.
It runs mix, `time_stop.py`, install, `moments.py`, measure, the take survey and the review page. New paid takes
first need `tools/run_elevenlabs.sh run jobs.yml` and `process jobs.yml`.
