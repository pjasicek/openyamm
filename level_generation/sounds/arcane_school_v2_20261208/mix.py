#!/usr/bin/env python3
"""Build the Arcane v2 sounds: the ElevenLabs takes (jobs.yml, processed into out/<job>/ by the tool) layered with
this script's own synthesis, mastered, written to mix/<name>.wav (16-bit PCM, 48 kHz, stereo), with
mix/report.json (the layers, the levels and the Time Stop moments).

    python3 -I level_generation/sounds/arcane_school_v2_20261208/mix.py [names...]

Which take a layer uses is the tool's pick for that job (picks.yml: `choice: vN.wav` by hand, else `picked`), so a
choice made on the tool's review page flows into the mix: change it, rerun this and install.py.

The family (what makes every sound read as one arcane school, not fire, lightning or holy): a glass and bowed-metal
tonal core on one chord, D Lydian (D A E G# C#, the raised fourth is the "magic" colour), struck, bowed or reversed;
a sub drop or thump for weight; a sparkling top of tiny glass grains; and one shared hall (Time Stop a larger one).
Takes are lined up on their hits (the loudest 20 ms) and the bell and chord takes tuned to the nearest D, E or A.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
from audiolib import BELL_PARTIALS, GLASS_PARTIALS  # noqa: E402

OUT = HERE / 'mix'

# The family chord (Hz): D Lydian.
D1, D2, A2, D3, A3, E4, GS4, CS5 = 36.71, 73.42, 110.0, 146.83, 220.0, 329.63, 415.30, 554.37
D4, A4, E5, GS5, CS6, D5, E3 = 293.66, 440.0, 659.26, 830.61, 1108.73, 587.33, 164.81
CHORD = [D3, A3, E4, GS4, CS5]
HIGH_CHORD = [D4, A4, E5, GS5, CS6]

# Time Stop sync moments (seconds from the file start), for lane V's visuals (creation impact, shatter).
TS_CAST_IMPACT = 1.10
TS_END_SHATTER = 0.55

# Loudness targets: momentary max as played (LUFS). The engine's strongest spells read -8.0 (Incinerate) to -9.1
# (Meteor Shower's impact); the heavy Arcane shots sit at or above them, Mana Storm above Inferno (-8.9).
LOUD = {
    'arcane_force_wave': -7.5, 'arcane_silence': -8.0, 'arcane_mark': -8.0, 'arcane_reaver_cast': -8.0,
    'arcane_reaver_impact': -7.5, 'arcane_missiles_charge': -9.5, 'arcane_missile_launch': -10.0,
    'arcane_missile_impact': -9.0, 'arcane_rune_place': -8.5, 'arcane_rune_detonate': -7.5, 'arcane_power_draw': -8.0,
    'arcane_cage_cast': -8.0, 'arcane_cage_break': -8.0, 'arcane_mana_storm': -6.5, 'time_stop_cast': -7.0,
    'time_stop_end': -7.0, 'time_stop_tick': -11.0, 'time_stop_tick_final': -9.5, 'arcane_arrow_cast': -8.5,
    'arcane_arrow_impact': -8.5,
}

HALL = al.impulse(2.4, 1.5, seed=11, damp_start_hz=10000, damp_end_hz=2200, predelay_ms=14)
ROOM = al.impulse(0.8, 0.45, seed=12, damp_start_hz=9000, damp_end_hz=2500, predelay_ms=6)
VAST = al.impulse(6.0, 4.2, seed=13, damp_start_hz=8000, damp_end_hz=900, predelay_ms=30)

_picks = yaml.safe_load((HERE / 'picks.yml').read_text()) if (HERE / 'picks.yml').exists() else {}
used_takes = {}


def take(job, variant=None):
    """A processed take as stereo float: the job's pick (or a named variant), starting at its first sound."""
    entry = _picks.get(job) or {}
    name = variant or entry.get('choice') or entry.get('picked')
    if not name:
        raise SystemExit(f'{job}: no processed take (run the tool: run, process)')
    used_takes.setdefault(CURRENT[0], []).append(f'{job}/{name}')
    return al.stereo(al.read(HERE / 'out' / job / name))


CURRENT = ['']


def at_punch(audio, target_db):
    """Scale so the loudest 100 ms window reads target_db (dBFS): how layers are balanced."""
    return audio * al.gain(target_db - al.punch(audio))


def hit(audio):
    return al.peak_at(audio, 0.02)


def put(canvas, audio, at_s, punch_db, align_hit=True):
    """Place a layer at a punch level, its hit (loudest 20 ms) on at_s when align_hit, else its start."""
    start = at_s - (hit(audio) if align_hit else 0.0)
    if start < 0:
        audio = al.fade(audio[al.seconds(-start):], in_s=0.003, curve=1.0)    # a cut head starts without a click
        start = 0.0
    return al.place(canvas, at_punch(audio, punch_db), start)


def tune(audio, low=60.0, high=400.0, targets=(D2, A2, 82.41)):
    """Tape-shift a pitched take (a bell, a chord) so its strongest low peak lands on the nearest D, E or A (any
    octave), at most 3.5 semitones."""
    m = audio.mean(axis=1)
    start = al.seconds(hit(audio))
    segment = m[start:start + al.seconds(1.0)]
    if len(segment) < 4096:
        return audio
    spectrum = np.abs(np.fft.rfft(segment * np.hanning(len(segment))))
    freqs = np.fft.rfftfreq(len(segment), 1.0 / al.RATE)
    band = (freqs >= low) & (freqs <= high)
    peak_hz = float(freqs[band][np.argmax(spectrum[band])])
    best = None
    for base in targets:
        for octave in range(-2, 4):
            target = base * 2 ** octave
            semis = 12 * math.log2(target / peak_hz)
            if best is None or abs(semis) < abs(best):
                best = semis
    if best is None or abs(best) > 3.5 or abs(best) < 0.15:
        return audio
    return al.tape_pitch(audio, best)


def glass_whistle(length_s, start_hz, end_hz, seed=21, vibrato=0.006):
    """A singing glass whistle gliding between two pitches, rising and dying away. Mono."""
    rng = np.random.default_rng(seed)
    t = np.arange(al.seconds(length_s)) / al.RATE
    glide = start_hz * (end_hz / start_hz) ** (t / length_s)
    glide *= 1 + vibrato * np.sin(2 * math.pi * 7.0 * t + rng.uniform(0, 6.28))
    phase = 2 * math.pi * np.cumsum(glide) / al.RATE
    tone = np.sin(phase) + 0.3 * np.sin(2.76 * phase) + 0.1 * np.sin(5.4 * phase)
    env = np.sin(np.pi * np.clip(t / length_s, 0, 1)) ** 1.5
    return (tone * env)[:, None].astype(np.float32)


def crack(seed, length_s=0.05, low=1800, high=7000):
    """A small glass crack: a bandpassed noise snap with a tiny glass ping. Mono."""
    rng = np.random.default_rng(seed)
    n = al.seconds(length_s)
    snap = al.bandpass(rng.standard_normal((n, 1)).astype(np.float32), low, high)[:, 0]
    snap *= np.exp(-np.arange(n) / (0.006 * al.RATE))
    ping = al.struck(rng.uniform(2500, 5000), length_s * 3, 0.05, GLASS_PARTIALS, seed=seed)[:, 0] * 0.35
    out = np.zeros(len(ping))
    out[:n] += snap
    out += ping
    return out[:, None].astype(np.float32)


def rumble(length_s, seed, low=28, high=90, attack_s=0.05, decay_s=0.8):
    rng = np.random.default_rng(seed)
    n = al.seconds(length_s)
    noise = al.bandpass(rng.standard_normal((n, 2)).astype(np.float32), low, high, order=2)
    return noise * al.adsr_exp(length_s, attack_s, decay_s)[:, None]


def finish(canvas, lufs, hall=HALL, wet_db=-11.0, width=0.25, glue=True, highpass_hz=24.0, clip_db=5.0):
    """Common end of every recipe: the shared space, width, a gentle glue, the trim, the master to a loudness
    target (momentary max as played, LUFS; the engine's strongest spells read -8 to -9)."""
    out = al.reverb(canvas, hall, wet_db) if hall is not None else al.stereo(canvas)
    out = al.highpass(out, highpass_hz)
    if width:
        out = al.widen(out, amount=width)
    if glue:
        out = al.glue(al.normalize_peak(out, -1.0), threshold_db=-16, ratio=2.0)
    out = al.fade(al.trim_end(al.trim_start(out, -55.0, 0.001), -60.0, 0.04), in_s=0.002, curve=1.0)
    return al.master(out, lufs, max_clip_db=clip_db)


def canvas(length_s):
    return al.silence(length_s, 2)


# --- Recipes ----------------------------------------------------------------------------------------------------------
def force_wave():
    """A concussive whump of air pushed outward: the Force Wave take (whump, glassy ripple, gust) on the deep
    family impact (low-passed), a sub drop 95 to 38 Hz, the family chord (D A E G#) ringing as glass, a falling
    whoosh for the wave going out and a reversed glass breath into the hit; hall, wide."""
    c = canvas(1.8)
    c = put(c, take('fw_body'), 0.06, -12)
    c = put(c, al.lowpass(take('fam_deep_impact'), 900), 0.06, -16)
    c = put(c, al.sub_drop(1.2, 95, 38, 0.35, 0.35), 0.06, -13)
    ring = al.chord([D3, A3, E4, GS4], 1.4, 0.5, GLASS_PARTIALS, beat_hz=1.2, seed=31, spread=0.04)
    c = put(c, ring, 0.09, -18)
    c = put(c, al.noise_whoosh(0.7, 300, 5000, seed=32, rise=False, curve=1.5), 0.06, -22, align_hit=False)
    c = put(c, al.reverse(al.reverb(al.chord([A3, E4], 0.4, 0.2, seed=33), ROOM, -6))[-al.seconds(0.25):], 0.0,
            -24, align_hit=False)
    return finish(c, LOUD['arcane_force_wave'], width=0.4)


def silence():
    """A seal pressed shut: a reversed glass chord sucked in for 0.3 s, the Silence take's muffled glassy thud,
    a sub thump, a high glass G# whose ring is smothered by a closing low-pass (the hush), a low rumble under
    the seal."""
    body = take('si_body')
    seal = 0.30                     # the seal lands soon after the cast: the take's long breath in is cut to 0.3 s
    c = canvas(seal + 1.2)
    c = put(c, body, seal, -12)
    swell = al.reverse(al.reverb(al.chord([D4, A4, E5], 0.5, 0.25, seed=41), HALL, -3))
    swell = swell[-al.seconds(0.36):]
    c = put(c, swell, seal - 0.36, -18, align_hit=False)
    c = put(c, al.sub_drop(0.6, 80, 45, 0.15, 0.16), seal, -14)
    tone = al.struck(GS5, 0.9, 0.6, GLASS_PARTIALS, beat_hz=2.0, seed=42)
    tone = np.concatenate([tone[:al.seconds(0.12)], al.sweep_lowpass(tone[al.seconds(0.12):], 9000, 120)])
    tone = al.fade(tone, out_s=0.5)
    c = put(c, al.stereo(tone), seal + 0.01, -20)
    c = put(c, al.lowpass(rumble(0.9, 43, 40, 160, 0.01, 0.25), 200), seal, -20, align_hit=False)
    return finish(c, LOUD['arcane_silence'], wet_db=-12)


def mark():
    """A sigil burning in: the Mark take (crystal chime and glyph sizzle), the crystal-chord take tuned to the
    family key, a struck glass chord (D A E G#), a low D/A hum swelling and fading, a small sub, sparkling glass
    grains."""
    c = canvas(1.5)
    c = put(c, take('mk_body'), 0.02, -12)
    chord_take = al.fade(al.fit(tune(take('fam_crystal_chord')), 1.3), out_s=0.5)
    c = put(c, chord_take, 0.02, -16)
    c = put(c, al.chord([D4, A4, E5, GS5], 1.2, 0.45, GLASS_PARTIALS, beat_hz=1.0, seed=51), 0.02, -19)
    hum = al.drone(1.2, [D2, A2], seed=52, beat_hz=0.4) * al.adsr_exp(1.2, 0.06, 0.45)[:, None]
    c = put(c, hum, 0.02, -17, align_hit=False)
    c = put(c, al.sub_drop(0.5, 100, 50, 0.1, 0.12), 0.02, -17)
    c = put(c, al.shimmer(0.9, 45, 2500, 9500, 0.05, seed=53, decay_curve=lambda x: 1 - x), 0.03, -25,
            align_hit=False)
    return finish(c, LOUD['arcane_mark'])


def reaver_cast():
    """A crystal shard hurled: the Reaver throw take (whoosh, spinning glassy whistle), a synthesized singing
    glass whistle rising 700 to 1900 Hz, a rising air whoosh, a sub thump for the throw, a short glass E/A ring."""
    c = canvas(1.1)
    c = put(c, take('rv_cast'), 0.08, -12)
    c = put(c, al.stereo(glass_whistle(0.6, 700, 1900, seed=61)), 0.05, -21, align_hit=False)
    c = put(c, al.noise_whoosh(0.35, 400, 6000, seed=62, rise=True), 0.0, -21, align_hit=False)
    c = put(c, al.sub_drop(0.45, 130, 55, 0.12, 0.12), 0.08, -14)
    c = put(c, al.chord([E4, A4], 0.6, 0.25, GLASS_PARTIALS, seed=63), 0.1, -23)
    return finish(c, LOUD['arcane_reaver_cast'])


def reaver_impact():
    """A ward exploding apart: the Reaver burst take (boom, shattering glass, ringing shards), the crystal-
    shatter take, the deep impact (low-passed), a sub drop 90 to 35 Hz, the full family chord ringing, falling
    glass grains; hall, wide."""
    c = canvas(1.8)
    c = put(c, take('rv_impact'), 0.03, -12)
    c = put(c, take('fam_glass_burst'), 0.03, -16)
    c = put(c, al.lowpass(take('fam_deep_impact'), 800), 0.03, -16)
    c = put(c, al.sub_drop(1.0, 90, 35, 0.3, 0.32), 0.03, -13)
    c = put(c, al.chord(CHORD, 1.2, 0.6, GLASS_PARTIALS, beat_hz=1.4, seed=71, spread=0.03), 0.05, -17)
    c = put(c, al.shimmer(1.1, 70, 3000, 11000, 0.04, seed=72, decay_curve=lambda x: (1 - x) ** 1.5), 0.04, -24,
            align_hit=False)
    return finish(c, LOUD['arcane_reaver_impact'], wet_db=-10, width=0.35)


def missiles_charge():
    """Power gathering: the charge take ramped up, the bowed-glass swell take tuned and rising, a bowed D/A/E
    swell, a rising air whoosh, a low D drone rising; dry end (it stops)."""
    c = canvas(1.1)
    charge = al.fit(take('am_charge'), 1.0)
    charge = charge * (np.linspace(0.15, 1, len(charge)) ** 1.5)[:, None]
    c = put(c, charge, 0.0, -12, align_hit=False)
    bowed = al.fit(tune(take('fam_bowed_swell')), 1.0)
    bowed = bowed * (np.linspace(0, 1, len(bowed)) ** 2)[:, None]
    c = put(c, bowed, 0.0, -17, align_hit=False)
    c = put(c, al.swell([D3, A3, E4], 0.95, 0.9, seed=81, brightness=7), 0.0, -18, align_hit=False)
    c = put(c, al.noise_whoosh(0.9, 200, 7000, seed=82, rise=True, curve=2.5), 0.0, -22, align_hit=False)
    rise = al.drone(0.95, [D2], seed=83) * (np.linspace(0, 1, al.seconds(0.95)) ** 1.5)[:, None]
    c = put(c, rise, 0.0, -15, align_hit=False)
    out, info = finish(c, LOUD['arcane_missiles_charge'], wet_db=-18)
    return al.fade(al.fit(out, min(1.25, len(out) / al.RATE)), out_s=0.2), info


def missile_launch():
    """One bolt (plays up to seven times): the launch take (pulse and zip), a short sub thump, a struck glass E
    and a quick glass zip 1500 to 3200 Hz; small room, kept tight (0.45 s)."""
    c = canvas(0.5)
    c = put(c, take('am_launch'), 0.01, -12)
    c = put(c, al.sub_drop(0.25, 150, 60, 0.06, 0.06), 0.01, -17)
    c = put(c, al.struck(E5, 0.2, 0.08, GLASS_PARTIALS, seed=91), 0.015, -17)
    c = put(c, al.stereo(glass_whistle(0.16, 1500, 3200, seed=92)), 0.012, -18, align_hit=False)
    out, info = finish(c, LOUD['arcane_missile_launch'], hall=ROOM, wet_db=-16, width=0.15, clip_db=8.0)
    return al.fade(al.fit(out, min(0.45, len(out) / al.RATE)), out_s=0.05), info


def missile_impact():
    """One bolt striking: the impact take (thump, snap, sparkle), a sub thump, a struck glass chord (A E G#), a
    small glass crack, glass grains; small room."""
    c = canvas(0.8)
    c = put(c, take('am_impact'), 0.01, -12)
    c = put(c, al.sub_drop(0.35, 120, 50, 0.08, 0.09), 0.01, -16)
    c = put(c, al.chord([A4, E5, GS5], 0.35, 0.15, GLASS_PARTIALS, seed=101), 0.012, -16)
    c = put(c, crack(103, 0.04, 1500, 6000), 0.01, -19)
    c = put(c, al.shimmer(0.35, 60, 3000, 10000, 0.03, seed=102, decay_curve=lambda x: 1 - x), 0.015, -26,
            align_hit=False)
    return finish(c, LOUD['arcane_missile_impact'], hall=ROOM, wet_db=-13, clip_db=8.0)


def rune_place():
    """A rune drawn on stone: the rune take (rising crystal tones), a stone thump (sub), four glass notes rising
    D A E G#, a low D/A hum settling under them."""
    c = canvas(1.7)
    c = put(c, take('wr_place'), 0.0, -12, align_hit=False)
    c = put(c, al.sub_drop(0.6, 90, 45, 0.15, 0.15), 0.04, -15)
    for index, (note, when) in enumerate(((D4, 0.18), (A4, 0.32), (E5, 0.46), (GS5, 0.6))):
        c = put(c, al.struck(note, 0.7, 0.35, GLASS_PARTIALS, beat_hz=1.0, seed=111 + index), when, -22 - index)
    hum = al.drone(1.1, [D2, A2], seed=115, beat_hz=0.3) * al.adsr_exp(1.1, 0.25, 0.6)[:, None]
    c = put(c, hum, 0.5, -17, align_hit=False)
    out, info = finish(c, LOUD['arcane_rune_place'])
    return al.fade(al.fit(out, min(1.9, len(out) / al.RATE)), out_s=0.4), info


def rune_detonate():
    """The rune going off: a 0.1 s glass whine, the detonation take (blast, crackle, glassy ring), the deep
    impact (low-passed), a sub drop 100 to 32 Hz, the family chord, the crystal-shatter take, a low rumble;
    hall, wide."""
    body = take('wr_detonate')
    blast = 0.10                    # the blast follows the trigger at once: the take's whine is cut to 0.1 s
    c = canvas(blast + 2.0)
    c = put(c, al.stereo(glass_whistle(blast, 900, 2600, seed=121)), 0.0, -22, align_hit=False)
    c = put(c, body, blast, -11)
    c = put(c, al.lowpass(take('fam_deep_impact'), 1000), blast, -14)
    c = put(c, al.sub_drop(1.4, 100, 32, 0.4, 0.45), blast, -12)
    c = put(c, al.chord([D3, A3, E4, GS4], 1.3, 0.55, GLASS_PARTIALS, beat_hz=1.2, seed=122), blast + 0.02, -16)
    c = put(c, take('fam_glass_burst'), blast + 0.02, -20)
    c = put(c, rumble(1.6, 123, 30, 120, 0.02, 0.5), blast, -18, align_hit=False)
    return finish(c, LOUD['arcane_rune_detonate'], wet_db=-10, width=0.35)


def power_draw():
    """Energy pulled in: the drain take (reversed whoosh, wavering drone, rising chimes), a reversed glass chord
    swelling in, seven glass notes climbing the family scale, a low D/A swell, ending on a bright struck chord
    with a soft sub."""
    c = canvas(1.9)
    c = put(c, take('pd_body'), 0.0, -12, align_hit=False)
    tail = al.reverse(al.reverb(al.chord([D3, A3, E4], 0.6, 0.3, seed=131), HALL, -2))[-al.seconds(1.4):]
    c = put(c, tail, 0.05, -16, align_hit=False)
    for index, note in enumerate([D4, E4, GS4, A4, CS5, D5, E5]):
        c = put(c, al.struck(note, 0.5, 0.25, GLASS_PARTIALS, seed=132 + index), 0.45 + 0.13 * index,
                -24 + 0.5 * index)
    swell = al.drone(1.4, [D2, A2], seed=140) * (np.linspace(0, 1, al.seconds(1.4)) ** 2)[:, None]
    c = put(c, swell, 0.05, -14, align_hit=False)
    c = put(c, al.chord([D5, A4 * 2, E5 * 2], 0.6, 0.35, GLASS_PARTIALS, beat_hz=1.5, seed=141), 1.45, -20)
    c = put(c, al.sub_drop(0.6, 70, 45, 0.2, 0.2, click=0.0), 1.45, -17)
    out, info = finish(c, LOUD['arcane_power_draw'], wet_db=-13)
    return al.fade(al.fit(out, min(2.1, len(out) / al.RATE)), out_s=0.4), info


def cage_cast():
    """Bars slamming down: the cage take (clangs and thud), four synthesized bars one after another (bell
    partials on A E D G#, each with a sub thump and a glass ring an octave up), the crystal-chord take, a low
    humming hold and glass grains; hall."""
    c = canvas(1.9)
    c = put(c, take('cg_cast'), 0.02, -12)
    for index, (note, when) in enumerate(((A2 * 2, 0.02), (E3 * 2, 0.13), (D3 * 2, 0.24), (GS4, 0.35))):
        bar = al.struck(note, 0.8, 0.35, BELL_PARTIALS, seed=151 + index, detune=0.002)
        c = put(c, al.stereo(bar), when, -17)
        c = put(c, al.sub_drop(0.25, 110, 60, 0.05, 0.06), when, -17)
        c = put(c, al.struck(note * 2, 0.6, 0.3, GLASS_PARTIALS, seed=161 + index), when + 0.002, -17)
    hum = al.drone(1.4, [D2, A2], seed=156, beat_hz=0.6) * al.adsr_exp(1.4, 0.15, 0.7)[:, None]
    c = put(c, hum, 0.4, -19, align_hit=False)
    c = put(c, al.shimmer(1.3, 40, 2500, 9000, 0.08, seed=157, decay_curve=lambda x: 1 - x), 0.3, -19,
            align_hit=False)
    c = put(c, al.fit(tune(take('fam_crystal_chord'), 150, 1000), 1.6), 0.02, -18)
    return finish(c, LOUD['arcane_cage_cast'], wet_db=-10, width=0.3)


def cage_break():
    """The cage breaking: the break take (brittle crack, shattering bars), the crystal-shatter take, a sub
    crack, the deep impact (low-passed), a falling glass chord (C# G# E A)."""
    c = canvas(1.4)
    c = put(c, take('cg_break'), 0.02, -12)
    c = put(c, take('fam_glass_burst'), 0.02, -18)
    c = put(c, al.sub_drop(0.5, 100, 45, 0.12, 0.13), 0.02, -12)
    c = put(c, al.lowpass(take('fam_deep_impact'), 800), 0.02, -16)
    c = put(c, al.chord([CS5, GS4, E4, A3], 0.9, 0.4, GLASS_PARTIALS, seed=161, spread=0.15), 0.04, -16,
            align_hit=False)
    return finish(c, LOUD['arcane_cage_break'])


def comb(audio, hz, feedback=0.6, mix=0.35):
    """A feedback comb tuned to `hz`: noise through it roars on that pitch (a harsh pitched rasp, not a bell)."""
    from scipy.signal import lfilter
    delay = max(1, int(round(al.RATE / hz)))
    a = np.zeros(delay + 1)
    a[0], a[delay] = 1.0, -feedback
    wet = lfilter([1.0 - feedback], a, audio, axis=0).astype(np.float32)
    return audio * (1 - mix) + wet * mix


def growl(length_s, seed, notes=(D1, D2, A2), drive_db=16.0):
    """A distorted low power chord in the family key with a snarling random vibrato: the harsh growl. Stereo."""
    rng = np.random.default_rng(seed)
    n = al.seconds(length_s)
    t = np.arange(n) / al.RATE
    snarl = al.lowpass(rng.standard_normal((n, 1)).astype(np.float32), 14)[:, 0]
    snarl = snarl / (np.max(np.abs(snarl)) or 1.0)
    out = np.zeros((n, 2), dtype=np.float32)
    for index, hz in enumerate(notes):
        for side in range(2):
            wobble = 1 + 0.035 * snarl + 0.004 * side
            phase = np.cumsum(hz * (1 + 0.003 * index) * wobble) / al.RATE
            saw = 2 * (phase - np.floor(phase + 0.5))                      # a sawtooth
            out[:, side] += saw * (1.0 if index == 0 else 0.7)
    out = np.tanh(out * al.gain(drive_db)) / math.tanh(al.gain(drive_db))
    return al.lowpass(out, 1400, 2)


def discharge(length_s, seed, rate=70.0, decay=None):
    """Crackling distorted discharge: hard-clipped bursts of band noise at random, thinning out with `decay(x)`."""
    rng = np.random.default_rng(seed)
    n = al.seconds(length_s)
    out = np.zeros((n + al.seconds(0.05), 2), dtype=np.float32)
    for _ in range(int(rate * length_s)):
        at = rng.uniform(0, length_s)
        if decay is not None and rng.uniform() > decay(at / length_s):
            continue
        size = al.seconds(rng.uniform(0.004, 0.03))
        burst = al.bandpass(rng.standard_normal((size, 1)).astype(np.float32), 900, 7000)[:, 0]
        burst = np.clip(burst * rng.uniform(3, 8), -1, 1) * np.exp(-np.arange(size) / (size / 3))
        pan = rng.uniform(-1, 1)
        begin = al.seconds(at)
        out[begin:begin + size, 0] += burst * math.cos((pan + 1) * math.pi / 4)
        out[begin:begin + size, 1] += burst * math.sin((pan + 1) * math.pi / 4)
    return out[:n]


def rip(length_s, seed, low_hz=22.0, high_hz=60.0):
    """A ripping, tearing texture: band noise chopped by a gate that flutters between low_hz and high_hz, clipped."""
    rng = np.random.default_rng(seed)
    n = al.seconds(length_s)
    noise = al.bandpass(rng.standard_normal((n, 2)).astype(np.float32), 300, 5000)
    rate = low_hz + (high_hz - low_hz) * al.lowpass(rng.uniform(0, 1, (n, 1)).astype(np.float32), 3)[:, 0] * 2
    phase = np.cumsum(np.clip(rate, low_hz, high_hz)) / al.RATE
    gate = (np.sin(2 * math.pi * phase) > -0.2).astype(np.float32)
    gate = al.lowpass(gate[:, None], 900)[:, 0]
    return np.clip(noise * gate[:, None] * 3.0, -1, 1) / 1.0


def mana_storm():
    """A violent torrent of raw arcane force tearing out in a cone (v3, after the user's listen: the v2 mix's bells
    and chimes did not fit). A hard attack (the attack take, a sub hit 70 to 35 Hz), the torrent takes (a roaring,
    rushing, distorted wall of energy) roaring on the family's D through a comb, the growl take over a synthesized
    distorted D-A power chord with a snarling vibrato, two ripping tears (the tear takes and a fluttering gated rip),
    crackling clipped discharge; no bells, no chimes, no hall but a short room. The storm sweeps out: from 0.9 s a
    low-pass closes from 14 kHz to 1.2 kHz as it widens and fades."""
    length = 2.4
    c = canvas(length + 0.3)
    hit = 0.02
    c = put(c, take('ms2_attack'), hit, -11)
    c = put(c, al.sub_drop(0.9, 70, 35, 0.25, 0.4), hit, -12)
    body = al.fade(take('ms2_torrent'), in_s=0.012, curve=1.0)
    c = put(c, comb(body, D3, 0.55, 0.4), hit, -11, align_hit=False)
    c = put(c, al.fade(take('ms2_torrent', 'v4.wav'), in_s=0.012, curve=1.0), hit, -16, align_hit=False)
    c = put(c, al.fade(take('ms2_growl'), in_s=0.015, curve=1.0), hit, -14, align_hit=False)
    snarl = growl(2.2, 271) * al.adsr_exp(2.2, 0.01, 1.1)[:, None]
    c = put(c, snarl, hit, -15, align_hit=False)
    c = put(c, take('ms2_tear'), hit + 0.03, -15)
    c = put(c, take('ms2_tear', 'v1.wav'), 0.75, -17)
    ripped = comb(rip(1.6, 272), A2 * 2, 0.5, 0.3) * al.adsr_exp(1.6, 0.005, 0.7)[:, None]
    c = put(c, ripped, hit, -18, align_hit=False)
    c = put(c, discharge(2.0, 273, 80, decay=lambda x: (1 - x) ** 1.3), hit, -19, align_hit=False)
    c = al.fit(c, length)
    # The cone sweeping out: past 0.9 s the storm darkens, widens and dies away.
    sweep_at = al.seconds(0.9)
    tail = al.sweep_lowpass(c[sweep_at:], 14000, 1200)
    tail *= np.linspace(1.0, 0.0, len(tail))[:, None] ** 1.6
    tail = al.widen(tail, delay_ms=17, amount=0.5)
    c = np.concatenate([c[:sweep_at], tail])
    return finish(c, LOUD['arcane_mana_storm'], hall=ROOM, wet_db=-15, width=0.3, clip_db=6.0)


def arrow_cast():
    """Magic Arrow leaving the hand: the arrow take (taut twang, deep thrum, singing zip), a sub thrum, a
    singing glass whistle 1200 to 2600 Hz, a short glass A/E ring; small room."""
    c = canvas(0.9)
    c = put(c, take('ar_cast'), 0.02, -12)
    c = put(c, al.sub_drop(0.3, 140, 65, 0.07, 0.08), 0.02, -14)
    c = put(c, al.stereo(glass_whistle(0.4, 1200, 2600, seed=181)), 0.03, -16, align_hit=False)
    c = put(c, al.chord([A4, E5], 0.4, 0.18, GLASS_PARTIALS, seed=182), 0.025, -18)
    return finish(c, LOUD['arcane_arrow_cast'], hall=ROOM, wet_db=-13, width=0.2)


def arrow_impact():
    """Magic Arrow striking: the arrow-hit take (thud, glassy crack, shimmer), a sub thump, a struck glass chord
    (E G# C#) and a small glass crack; small room."""
    c = canvas(0.8)
    c = put(c, take('ar_impact'), 0.01, -12)
    c = put(c, al.sub_drop(0.3, 120, 50, 0.07, 0.08), 0.01, -16)
    c = put(c, al.chord([E5, GS5, CS6], 0.3, 0.12, GLASS_PARTIALS, seed=191), 0.012, -17)
    c = put(c, crack(192, 0.04, 1500, 6000), 0.01, -19)
    return finish(c, LOUD['arcane_arrow_impact'], hall=ROOM, wet_db=-13, width=0.15, clip_db=8.0)


def burst_noise(length_s, seed, low=2000, high=11000, decay_s=0.18):
    """A bright air burst (the crack of the creation, the flash of the shatter). Stereo."""
    rng = np.random.default_rng(seed)
    noise = al.bandpass(rng.standard_normal((al.seconds(length_s), 2)).astype(np.float32), low, high)
    return noise * al.adsr_exp(length_s, 0.002, decay_s)[:, None]


def ts_cast():
    """The creation (impact at 1.10 s): a rising reversed swell (the riser take, a reversed family chord in a
    vast hall, a rising air whoosh, a bowed D swell), 30 ms of silence, then the great clock-bell take tuned to
    the key with a synthesized D2 bell under it, the colossal impact take, the deep impact, the whole-cast take,
    a sub drop 80 to 30 Hz, the family chord struck low and high, the crystal-chord take, a bright air crack and
    an outward whoosh, all in a vast hall; from 1.55 s the world drains: a low-pass closing 14 kHz to 200 Hz
    with a tape-stop slowdown, the drain take, a low hollow hum to the end."""
    impact = TS_CAST_IMPACT
    length = 3.0
    # The rising, sucking swell up to the impact, with a 20 ms breath of silence just before it.
    pre = canvas(impact)
    riser = take('ts_riser')
    top = int(np.argmax(al.envelope(riser, 0.01)))
    riser = riser[:al.seconds((top + 1) * 0.01)]
    pre = al.place(pre, at_punch(riser, -17), impact - len(riser) / al.RATE)
    reversed_chord = al.reverse(al.reverb(al.chord(CHORD, 1.2, 0.6, seed=201), VAST, -1))
    pre = al.place(pre, at_punch(reversed_chord[-al.seconds(impact):], -18), 0.0)
    pre = al.place(pre, at_punch(al.noise_whoosh(impact, 150, 9000, seed=202, rise=True, curve=2.6), -23), 0.0)
    rising = al.swell([D2, D3], impact, impact, seed=203, brightness=5, vibrato_cents=5, curve=3.0)
    pre = al.place(pre, at_punch(rising, -22), 0.0)
    pre = al.fit(pre, impact)
    pre[-al.seconds(0.03):] *= np.linspace(1, 0.0, al.seconds(0.03))[:, None] ** 3
    # The hit: the great clock bell is the hero, on a colossal low impact, the family chord struck bright over it
    # (the creation), a crack of air and the wave going outward.
    hit_c = canvas(length - impact + 1.0)
    hit_c = put(hit_c, tune(take('ts_bell'), 60, 1000), 0.0, -10)
    hit_c = put(hit_c, al.stereo(al.struck(D2, 2.5, 2.0, BELL_PARTIALS, seed=204)), 0.0, -13)
    hit_c = put(hit_c, take('ts_impact'), 0.0, -13)
    hit_c = put(hit_c, al.lowpass(take('fam_deep_impact'), 900), 0.0, -16)
    hit_c = put(hit_c, take('ts_cast_whole'), 0.0, -18)
    hit_c = put(hit_c, al.sub_drop(1.6, 80, 30, 0.5, 0.6), 0.0, -14)
    hit_c = put(hit_c, al.chord(CHORD, 2.0, 1.0, GLASS_PARTIALS, beat_hz=0.8, seed=205), 0.005, -15)
    hit_c = put(hit_c, al.chord(HIGH_CHORD, 1.5, 0.6, GLASS_PARTIALS, beat_hz=1.3, seed=208), 0.005, -18)
    hit_c = put(hit_c, al.fit(tune(take('fam_crystal_chord'), 150, 1000), 2.0), 0.0, -17)
    hit_c = put(hit_c, burst_noise(0.6, 209), 0.0, -18)
    hit_c = put(hit_c, al.noise_whoosh(0.6, 200, 7000, seed=206, rise=False, curve=1.2), 0.02, -20,
                align_hit=False)
    hit_c = al.reverb(hit_c, VAST, -8)
    # The world drained into stillness: the hall closes down (a low-pass sinking from 14 kHz to 200 Hz) and slows
    # like a stopping tape, the drain take under it, a hollow hum left at the end.
    drain_at = al.seconds(0.45)
    held = al.sweep_lowpass(hit_c[drain_at:], 14000, 200)
    held = al.tape_stop(held, 0.25, 1.5, end_ratio=0.35)
    hit_c = np.concatenate([hit_c[:drain_at], held])
    drain = al.sweep_lowpass(take('ts_drain'), 6000, 250)
    hit_c = al.place(hit_c, at_punch(drain, -20), 0.35)
    hum = al.drone(1.3, [D2, A2], seed=207, beat_hz=0.2, brightness=3)
    hum = al.fade(hum, in_s=0.6, out_s=0.45, curve=1.5)
    hit_c = al.place(hit_c, at_punch(al.lowpass(hum, 400), -22), length - impact - 1.3)
    hit_c = al.fit(hit_c, length - impact)
    whole = np.concatenate([pre, hit_c])
    whole = al.highpass(whole, 22)
    whole = al.widen(whole, amount=0.45)
    whole = al.fade(whole, in_s=0.005, out_s=0.35, curve=1.5)
    out, info = al.master(whole, LOUD['time_stop_cast'])
    return out, {**info, 'impact_s': impact}


def ts_end():
    """The shatter (break at 0.55 s): the shatter's own ring reversed as a suck-in, a reversed high chord, seven
    small glass cracks spreading 0.25-0.51 s, 15 ms of silence, then the huge glass-shatter take, the crystal-
    shatter take, a bright flash of air, the deep impact, the whole-end take, a sub drop 90 to 30 Hz, the high
    family chord breaking, shards of glass grains raining, the rush-back take and an air whoosh both opening
    from 300 Hz to full brightness (the world's sound returning); vast hall."""
    shatter = TS_END_SHATTER
    length = 2.4
    # The reversed suck-in (the shatter's own ring played backwards), cracks spreading over its last 0.3 s, and a
    # 15 ms breath of silence before the break.
    pre = canvas(shatter)
    burst = take('ts_shatter')
    suck = al.reverse(al.reverb(burst[al.seconds(hit(burst)):], VAST, -4))
    pre = al.place(pre, at_punch(suck[-al.seconds(shatter):], -21), 0.0)
    swell = al.reverse(al.reverb(al.chord(HIGH_CHORD, 0.8, 0.4, seed=221), HALL, -2))[-al.seconds(shatter):]
    pre = al.place(pre, at_punch(swell, -24), 0.0)
    for index, when in enumerate((0.25, 0.31, 0.36, 0.41, 0.45, 0.48, 0.51)):    # cracks spreading over 0.3 s
        pre = al.place(pre, at_punch(al.stereo(crack(222 + index)), -28 + 1.0 * index), when)
    pre = al.fit(pre, shatter)
    pre[-al.seconds(0.015):] *= np.linspace(1, 0.0, al.seconds(0.015))[:, None] ** 3
    # The shatter: the huge glass break, a deep boom, the chord breaking bright, shards raining, and the world's sound
    # rushing back in (a low-pass opening from 300 Hz to 16 kHz).
    post = canvas(length - shatter + 0.5)
    post = put(post, burst, 0.0, -9)
    post = put(post, take('fam_glass_burst'), 0.0, -14)
    post = put(post, burst_noise(0.5, 233, 1500, 12000, 0.12), 0.0, -17)
    post = put(post, al.lowpass(take('fam_deep_impact'), 900), 0.0, -14)
    post = put(post, take('ts_end_whole'), 0.0, -18)
    post = put(post, al.sub_drop(1.5, 90, 30, 0.45, 0.55), 0.0, -13)
    post = put(post, al.chord(HIGH_CHORD, 1.4, 0.7, GLASS_PARTIALS, beat_hz=1.5, seed=230, spread=0.05), 0.01, -17)
    post = put(post, al.shimmer(1.6, 120, 2500, 12000, 0.05, seed=231, decay_curve=lambda x: (1 - x) ** 1.3), 0.02,
               -22, align_hit=False)
    rush = al.sweep_lowpass(take('ts_rushback'), 300, 16000)
    post = al.place(post, at_punch(rush, -17), 0.0)
    opening = al.sweep_lowpass(al.noise_whoosh(1.4, 150, 8000, seed=232, rise=True, curve=0.6), 300, 14000)
    post = al.place(post, at_punch(al.fade(opening, out_s=0.6), -21), 0.05)
    post = al.reverb(post, VAST, -10)
    post = al.fit(post, length - shatter)
    whole = np.concatenate([pre, post])
    whole = al.highpass(whole, 22)
    whole = al.widen(whole, amount=0.45)
    whole = al.fade(whole, in_s=0.005, out_s=0.4, curve=1.5)
    out, info = al.master(whole, LOUD['time_stop_end'])
    return out, {**info, 'shatter_s': shatter}


def ts_tick():
    """A clockwork tick: the clunk take (low-mid and mid, audible on small speakers), the low-thump take under
    it, a sub, a faint metal ring on D; hall."""
    c = canvas(0.8)
    c = put(c, take('ts_tick'), 0.01, -12)
    c = put(c, take('ts_tick', 'v1.wav'), 0.01, -15)
    c = put(c, al.sub_drop(0.3, 110, 60, 0.05, 0.05), 0.01, -17)
    c = put(c, al.stereo(al.struck(D4, 0.4, 0.15, BELL_PARTIALS, seed=241)), 0.012, -24)
    out, info = finish(c, LOUD['time_stop_tick'], hall=HALL, wet_db=-13, width=0.15)
    return al.fade(al.fit(out, min(0.75, len(out) / al.RATE)), out_s=0.15), info


def ts_tick_final():
    """An ominous final tick: the heavy clunk take, the regular tick on top (the series stays one clock), a low
    bell toll on D2 with a dark G# in it, a D3 bell, a sub drop; hall."""
    c = canvas(1.1)
    c = put(c, take('ts_tick_final'), 0.01, -12)
    c = put(c, take('ts_tick'), 0.01, -11)
    toll = al.struck(D2, 1.0, 0.6, BELL_PARTIALS, seed=251) + 0.35 * al.struck(GS4 / 4, 1.0, 0.5, BELL_PARTIALS,
                                                                                 seed=252)
    c = put(c, al.stereo(toll), 0.015, -15)
    c = put(c, al.stereo(al.struck(D3, 0.9, 0.5, BELL_PARTIALS, seed=253)), 0.015, -15)
    c = put(c, al.sub_drop(0.6, 90, 40, 0.12, 0.2), 0.01, -14)
    out, info = finish(c, LOUD['time_stop_tick_final'], hall=HALL, wet_db=-11, width=0.2)
    return al.fade(al.fit(out, min(1.0, len(out) / al.RATE)), out_s=0.25), info


def ts_loop():
    """Frozen stillness (5.75 s, seamless): the frozen-ambience take, a deep D/A drone tuned to whole cycles of
    the loop that breathes twice per loop, a faint held singing glass (E over A), sparse suspended glass grains
    wrapped around the loop point, a muffled low pulse twice per loop, the vast hall folded around the loop."""
    bed = take('ts_loop')
    length_s = len(bed) / al.RATE
    n = len(bed)
    t = np.arange(n) / al.RATE
    # A deep held drone (every partial a whole number of cycles over the loop), breathing twice per loop.
    drone = al.drone(length_s, [D1, D2, A2], seed=261, beat_hz=0.17, brightness=3, loop=True)
    breath = 0.75 + 0.25 * np.sin(2 * math.pi * 2 / length_s * t - math.pi / 2)
    drone = al.lowpass(np.concatenate([drone, drone]), 500)[n:] * breath[:, None]
    # A faint suspended shimmer: glass grains wrapped around the loop point.
    grains = al.shimmer(length_s + 0.5, 9, 2000, 7000, 0.35, seed=262)
    grains[:al.seconds(0.5)] += grains[n:n + al.seconds(0.5)]
    grains = grains[:n]
    # A slow muffled pulse, twice per loop, felt more than heard.
    pulse = np.zeros((n, 2), dtype=np.float32)
    for index in range(2):
        beat = al.stereo(al.lowpass(al.sub_drop(0.6, 55, 42, 0.2, 0.18, click=0.0), 120))
        start = al.seconds(index * length_s / 2 + 0.2)
        pulse[start:start + len(beat)] += beat[:n - start]
    # A faint held singing glass (E5 over A4, a slow beat): the stillness audible on small speakers too.
    glass = al.drone(length_s, [A4, E5], seed=263, beat_hz=0.35, brightness=2, loop=True)
    glass *= (0.8 + 0.2 * np.sin(2 * math.pi * 1 / length_s * t))[:, None]
    mix = (at_punch(bed, -21) + at_punch(drone, -22) + at_punch(grains, -32) + at_punch(pulse, -26)
           + at_punch(glass, -36))
    # The hall applied around the loop: the reverb's tail folded back onto the start.
    wet = al.reverb(mix, VAST, -12, dry=0.0)
    folded = wet[:n].copy()
    rest = wet[n:]
    for begin in range(0, len(rest), n):
        part = rest[begin:begin + n]
        folded[:len(part)] += part
    mix = mix + folded
    mix = al.highpass(np.concatenate([mix, mix, mix]), 22)[n:2 * n]
    mix = al.widen(np.concatenate([mix, mix]), amount=0.5)[n:]
    rms = float(np.sqrt(np.mean(mix ** 2)))
    mix *= al.gain(-21.0) / rms                                 # the bed level (RMS, dBFS)
    peak = float(np.max(np.abs(mix)))
    if peak > al.gain(-1.0):
        mix *= al.gain(-1.0) / peak
    return mix.astype(np.float32), {'loop_s': round(length_s, 3), 'seam_jump': round(float(
        np.max(np.abs(mix[0] - mix[-1]))), 4)}


RECIPES = {
    'arcane_force_wave': force_wave,
    'arcane_silence': silence,
    'arcane_mark': mark,
    'arcane_reaver_cast': reaver_cast,
    'arcane_reaver_impact': reaver_impact,
    'arcane_missiles_charge': missiles_charge,
    'arcane_missile_launch': missile_launch,
    'arcane_missile_impact': missile_impact,
    'arcane_rune_place': rune_place,
    'arcane_rune_detonate': rune_detonate,
    'arcane_power_draw': power_draw,
    'arcane_cage_cast': cage_cast,
    'arcane_cage_break': cage_break,
    'arcane_mana_storm': mana_storm,
    'time_stop_cast': ts_cast,
    'time_stop_loop': ts_loop,
    'time_stop_tick': ts_tick,
    'time_stop_tick_final': ts_tick_final,
    'time_stop_end': ts_end,
    'arcane_arrow_cast': arrow_cast,
    'arcane_arrow_impact': arrow_impact,
}


def main():
    names = sys.argv[1:] or list(RECIPES)
    report_path = OUT / 'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for name in names:
        CURRENT[0] = name
        used_takes[name] = []
        audio, info = RECIPES[name]()
        al.write(OUT / f'{name}.wav', audio)
        report[name] = {**info, 'takes': used_takes[name], 'seconds': round(len(audio) / al.RATE, 3),
                        'recipe': RECIPES[name].__name__}
        print(f"{name:<24} {len(audio) / al.RATE:5.2f}s {info}")
    report['_moments'] = {'time_stop_cast_impact_s': TS_CAST_IMPACT, 'time_stop_end_shatter_s': TS_END_SHATTER}
    OUT.mkdir(exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
