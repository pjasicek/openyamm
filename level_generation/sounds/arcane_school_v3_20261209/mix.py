#!/usr/bin/env python3
"""Build the Arcane v3 offensive sounds: the ElevenLabs takes (jobs.yml, processed into out/<job>/ by the tool)
layered with this script's own synthesis, mastered, written to mix/<name>.wav (16-bit PCM, 48 kHz, stereo) with
mix/report.json; the alternative mixes (the same recipe on other takes) go to mix/alt/<name>__<label>.wav, and a
simulated Arcane Missiles volley to mix/volley_*.wav.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/mix.py [names...]

v3 is energy, not glass (BRIEF.md): the v2 family's struck glass chord and bells are gone from these six. What holds
the school together now is a faint tint on the family's D: the orb's synthesized pulse sits on D3, the zaps glide down
onto a D, the charge whine climbs D4 to D6, Power Draw's torn hum is a D/A drone, the subs fall to D1. The rest is
energy: pitch-swept zaps and pulses through a flanger (the phasey synthetic body), muffled thumps, crackle and short
fizzing sparkle bursts, a small dry room only.

Which take a layer uses is named in PICKS (installed) and ALTERNATES (the other good mixes on the review page): to
install an alternative, copy its dictionary into PICKS and rerun this and install.py.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402

OUT = HERE / 'mix'

# The family's notes (Hz), D Lydian: only a tint here.
D1, D2, A2, D3, A3, D4, A4, D5, D6 = 36.71, 73.42, 110.0, 146.83, 220.0, 293.66, 440.0, 587.33, 1174.66

# Loudness targets: momentary max as played (LUFS), in line with v2's offensive sounds (README of v2): the single
# shots -8.5, the missiles that repeat up to seven times -10, the charge -9.5, Power Draw -8.
LOUD = {'arcane_arrow_cast': -8.5, 'arcane_arrow_impact': -8.5, 'arcane_missile_launch': -10.0,
        'arcane_missile_impact': -10.0, 'arcane_missiles_charge': -9.5, 'arcane_power_draw': -8.0}
# Hard lengths: a missile leaves every 0.3-0.4 s, so its launch is gone in 0.32 s and its hit in 0.36 s.
LENGTH = {'arcane_arrow_cast': 0.55, 'arcane_arrow_impact': 0.45, 'arcane_missile_launch': 0.32,
          'arcane_missile_impact': 0.36, 'arcane_missiles_charge': 0.95, 'arcane_power_draw': 1.85}

ROOM = al.impulse(0.5, 0.28, seed=12, damp_start_hz=9000, damp_end_hz=2500, predelay_ms=5)

# The installed takes per recipe (job/variant), and the alternatives mixed for the review page.
PICKS = {
    'arcane_arrow_cast': {'body': 'ar3_cast_whip/v2.wav', 'burst': 'ar3_cast_zwip/v1.wav'},
    'arcane_arrow_impact': {'body': 'ar3_hit_thump/v2.wav', 'fizz': 'ar3_hit_thump/v1.wav'},
    'arcane_missile_launch': {'body': 'am3_launch_vwom/v1.wav', 'zap': 'am3_launch_bend/v2.wav'},
    'arcane_missile_impact': {'body': 'am3_hit_discharge/v2.wav', 'fizz': 'am3_hit_sizzle/v2.wav'},
    'arcane_missiles_charge': {'body': 'am3_charge_whine/v1.wav'},
    'arcane_power_draw': {'suck': 'pd3_suck/v1.wav', 'hum': 'pd3_vacuum/v1.wav', 'tether': 'pd3_tether/v1.wav',
                          'absorb': 'pd3_absorb/v1.wav'},
}
ALTERNATES = {
    'arcane_arrow_cast': {
        'snap': {'body': 'ar3_cast_snap/v2.wav', 'burst': 'ar3_cast_zwip/v1.wav'},
        'zwip': {'body': 'ar3_cast_zwip/v1.wav', 'burst': 'ar3_cast_fwip/v1.wav'},
    },
    'arcane_arrow_impact': {
        'pop': {'body': 'ar3_hit_pop/v1.wav', 'fizz': 'am3_hit_sizzle/v2.wav'},
        'whump': {'body': 'ar3_hit_whump/v1.wav', 'fizz': 'ar3_hit_thump/v1.wav'},
    },
    'arcane_missile_launch': {
        'throb': {'body': 'am3_launch_throb/v1.wav', 'zap': 'am3_launch_bend/v2.wav'},
        'zhoom': {'body': 'am3_launch_zhoom/v1.wav', 'zap': 'am3_launch_bend/v1.wav'},
    },
    'arcane_missile_impact': {
        'burst': {'body': 'am3_hit_burst/v1.wav', 'fizz': 'am3_hit_burst/v2.wav'},
        'sizzle': {'body': 'am3_hit_sizzle/v2.wav', 'fizz': 'am3_hit_discharge/v1.wav'},
    },
    'arcane_missiles_charge': {
        'swell': {'body': 'am3_charge_swell/v2.wav'},
        'warble': {'body': 'am3_charge_warble/v1.wav'},
    },
    'arcane_power_draw': {
        'siphon': {'suck': 'pd3_siphon/v2.wav', 'hum': 'pd3_vacuum/v1.wav', 'tether': 'pd3_tether/v2.wav',
                   'absorb': 'pd3_absorb/v2.wav'},
        'drain': {'suck': 'pd3_drain/v1.wav', 'hum': 'pd3_vacuum/v1.wav', 'tether': 'pd3_tether/v1.wav',
                  'absorb': 'pd3_absorb/v1.wav'},
    },
}

used_takes = []


def take(name):
    """A processed take (job/vN.wav) as stereo float, starting at its first sound."""
    used_takes.append(name)
    return al.stereo(al.read(HERE / 'out' / name))


def at_punch(audio, target_db):
    """Scale so the loudest 100 ms window reads target_db (dBFS): how layers are balanced."""
    return audio * al.gain(target_db - al.punch(audio))


def put(canvas, audio, at_s, punch_db, align_hit=True):
    """Place a layer at a punch level, its hit (loudest 20 ms) on at_s when align_hit, else its start."""
    start = at_s - (al.peak_at(audio, 0.02) if align_hit else 0.0)
    audio = al.fade(audio, out_s=0.008, curve=1.0)          # a synthesized layer cut at its length ends without a click
    if start < 0:
        audio = al.fade(audio[al.seconds(-start):], in_s=0.003, curve=1.0)
        start = 0.0
    return al.place(canvas, at_punch(audio, punch_db), start)


def canvas(length_s):
    return al.silence(length_s, 2)


def shorten(audio, length_s, fade_s):
    """Cut a layer to a length with a fade-out (a repeated sound must not pile its tail onto the next)."""
    return al.fade(al.fit(audio, min(length_s, len(audio) / al.RATE)), out_s=fade_s, curve=1.5)


# --- Synthesis --------------------------------------------------------------------------------------------------------
def glide_phase(length_s, start_hz, end_hz, glide_s, curve=1.0):
    """The phase (cycles) of a tone gliding exponentially from start_hz to end_hz over glide_s, then held."""
    t = np.arange(al.seconds(length_s)) / al.RATE
    x = np.clip(t / glide_s, 0, 1) ** curve
    hz = start_hz * (end_hz / start_hz) ** x
    return np.cumsum(hz) / al.RATE, hz


def saw_from_phase(phase, hz, harmonics=12, limit_hz=16000.0):
    """A band-limited sawtooth (sum of harmonics, each muted where it would pass limit_hz)."""
    out = np.zeros_like(phase)
    for k in range(1, harmonics + 1):
        out += np.sin(2 * math.pi * k * phase) / k * (k * hz < limit_hz)
    return out


def svf(audio, start_hz, end_hz, q=3.0, mode='low'):
    """A resonant state-variable filter whose cutoff glides exponentially from start_hz to end_hz (the "vwom" of a
    synth sweep). Per channel, sample by sample (short clips only)."""
    frames = len(audio)
    t = np.arange(frames) / max(1, frames - 1)
    hz = start_hz * (end_hz / start_hz) ** t
    f = 2 * np.sin(np.pi * np.minimum(hz, al.RATE / 6) / al.RATE)
    damp = 1.0 / q
    out = np.zeros_like(audio)
    for channel in range(audio.shape[1]):
        x = audio[:, channel].astype(np.float64)
        low = band = 0.0
        y = np.empty(frames)
        for n in range(frames):
            low += f[n] * band
            high = x[n] - low - damp * band
            band += f[n] * high
            y[n] = low if mode == 'low' else band
        out[:, channel] = y
    return out.astype(np.float32)


def flange(audio, start_ms, end_ms, mix=0.5, lfo_hz=0.0, lfo_ms=0.0, passes=1):
    """A flanger: the signal plus a copy delayed by a few milliseconds, the delay sweeping from start_ms to end_ms
    over the clip (a one-shot jet) or wobbling around it (lfo): the moving comb notches give the phasey synthetic
    sound. Two passes deepen it. The second channel's sweep is a little offset (width)."""
    frames = len(audio)
    t = np.arange(frames) / al.RATE
    index = np.arange(frames, dtype=np.float64)
    out = audio.astype(np.float64)
    for _ in range(passes):
        result = np.empty_like(out)
        for channel in range(out.shape[1]):
            share = t / max(t[-1], 1e-9)
            delay_ms = start_ms * (end_ms / start_ms) ** share
            if lfo_hz:
                delay_ms = delay_ms + lfo_ms * np.sin(2 * math.pi * lfo_hz * t + channel * 1.3)
            delay_ms = delay_ms * (1 + 0.08 * channel)
            delayed = np.interp(index - delay_ms * al.RATE / 1000.0, index, out[:, channel], left=0.0)
            result[:, channel] = out[:, channel] * (1 - mix) + delayed * mix
        out = result
    return out.astype(np.float32)


def zap(length_s, start_hz, end_hz, glide_s, decay_s, seed=1, harmonics=10, curve=0.6):
    """A synthetic energy zap: a band-limited saw gliding from start_hz to end_hz (a "pew" down or a "zwip" up),
    a sine an octave under it, a sharp attack and an exponential decay, then a flanger jet. Stereo."""
    rng = np.random.default_rng(seed)
    phase, hz = glide_phase(length_s, start_hz, end_hz, glide_s, curve)
    tone = 0.7 * saw_from_phase(phase + rng.uniform(), hz, harmonics) + 0.5 * np.sin(math.pi * phase)
    tone *= al.adsr_exp(length_s, 0.002, decay_s)
    return flange(al.stereo(tone[:, None].astype(np.float32)), 4.0, 0.6, mix=0.5)


def orb(length_s, hz=D3, seed=2, pulse_hz=30.0, decay_s=0.09, cutoff=(4200.0, 320.0), bend=1.5):
    """The orb's round pulsing "vwom": two slightly detuned saws on hz (bent down from hz * bend in 50 ms) and a
    sine an octave under, through a resonant low-pass closing from cutoff[0] to cutoff[1] (the "vwom"), throbbing
    at pulse_hz (the pulsing orb), a fast attack and a short decay, then a flanger jet. Stereo."""
    rng = np.random.default_rng(seed)
    phase, hz_track = glide_phase(length_s, hz * bend, hz, 0.05, 0.7)
    t = np.arange(len(phase)) / al.RATE
    left = saw_from_phase(phase + rng.uniform(), hz_track, 14) + 0.6 * np.sin(math.pi * phase)
    right = saw_from_phase(phase * 1.006 + rng.uniform(), hz_track * 1.006, 14) + 0.6 * np.sin(math.pi * phase)
    tone = np.stack([left, right], axis=1).astype(np.float32)
    tone = svf(tone, cutoff[0], cutoff[1], q=4.0)
    throb = 1 - 0.45 * (0.5 + 0.5 * np.sin(2 * math.pi * pulse_hz * t - math.pi / 2))
    tone *= (throb * al.adsr_exp(length_s, 0.004, decay_s))[:, None]
    return flange(tone, 3.0, 0.8, mix=0.45)


def crackle(length_s, rate, seed, low=2800, high=13000, decay=None, min_ms=0.4, max_ms=3.0):
    """Electric crackle and sparkle: short bursts of band noise at random times and places, thinning out and
    softening with decay(x) (x 0-1 over the clip: a late lone burst must not stand out as a click). Not tonal (no
    glass grains). Stereo."""
    rng = np.random.default_rng(seed)
    frames = al.seconds(length_s)
    out = np.zeros((frames + al.seconds(0.01), 2), dtype=np.float32)
    noise = al.bandpass(rng.standard_normal((frames + al.seconds(0.01), 1)).astype(np.float32), low, high)[:, 0]
    for _ in range(int(rate * length_s)):
        at = rng.uniform(0, length_s)
        if decay is not None and rng.uniform() > decay(at / length_s):
            continue
        size = max(8, al.seconds(rng.uniform(min_ms, max_ms) / 1000.0))
        begin = al.seconds(at)
        level = rng.uniform(0.25, 1.0) * (math.sqrt(decay(at / length_s)) if decay is not None else 1.0)
        burst = noise[begin:begin + size] * np.exp(-np.arange(size) / (size / 2.5)) * level
        pan = rng.uniform(-1, 1)
        out[begin:begin + len(burst), 0] += burst * math.cos((pan + 1) * math.pi / 4)
        out[begin:begin + len(burst), 1] += burst * math.sin((pan + 1) * math.pi / 4)
    return out[:frames]


def thump(length_s, start_hz, end_hz, decay_s, seed=3, body_hz=500.0, body=0.5):
    """A slightly muffled thump: a sub drop (start_hz to end_hz) and a short burst of noise low-passed at body_hz
    (the soft "pump" of air, not a click). Stereo."""
    rng = np.random.default_rng(seed)
    sub = al.sub_drop(length_s, start_hz, end_hz, decay_s * 1.2, decay_s, click=0.0)[:, 0]
    puff = al.lowpass(rng.standard_normal((al.seconds(length_s), 1)).astype(np.float32), body_hz, 2)[:, 0]
    puff *= al.adsr_exp(length_s, 0.002, decay_s * 0.35)
    puff *= np.max(np.abs(sub)) / (np.max(np.abs(puff)) or 1.0)
    return al.stereo((sub + body * puff)[:, None].astype(np.float32))


def pop(length_s, start_hz, end_hz, decay_s, seed=4, cutoff=(5000.0, 600.0)):
    """The punchy mid of an energy hit: a saw burst dropping fast from start_hz to end_hz (30 ms) through a
    closing resonant low-pass, decaying in decay_s: a plasma "pop", the body between the sub and the fizz. Stereo."""
    rng = np.random.default_rng(seed)
    phase, hz = glide_phase(length_s, start_hz, end_hz, 0.03, 0.5)
    tone = saw_from_phase(phase + rng.uniform(), hz, 16) + 0.5 * np.sin(2 * math.pi * 0.5 * phase)
    tone *= al.adsr_exp(length_s, 0.0015, decay_s)
    return svf(al.stereo(tone[:, None].astype(np.float32)), cutoff[0], cutoff[1], q=2.5)


def fizz_burst(length_s, seed, low=3500, high=14000, decay_s=0.05):
    """A short shimmering burst: bright band noise with a fast decay through a fast-wobbling flanger (the shimmer,
    no ring). Stereo."""
    rng = np.random.default_rng(seed)
    noise = al.bandpass(rng.standard_normal((al.seconds(length_s), 2)).astype(np.float32), low, high)
    noise *= al.adsr_exp(length_s, 0.001, decay_s)[:, None]
    return flange(noise, 1.5, 0.4, mix=0.5, lfo_hz=23.0, lfo_ms=0.3)


def whoosh(length_s, start_hz, end_hz, seed, rise=False, curve=1.5):
    """A short flanged noise whoosh: noise swept by a resonant filter from start_hz to end_hz, its level rising or
    falling. Stereo."""
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal((al.seconds(length_s), 2)).astype(np.float32)
    swept = svf(noise, start_hz, end_hz, q=2.5, mode='band')
    t = np.linspace(0, 1, len(swept))
    level = (t if rise else 1 - t) ** curve
    return flange(swept * level[:, None], 5.0, 0.7, mix=0.5)


def whine(length_s, start_hz, end_hz, seed=5):
    """The charge's rising resonant whine: a saw and its octave climbing exponentially, a vibrato that speeds up
    (4 to 14 Hz) as it rises, through a resonant band-pass following it a little above; level rising. Stereo."""
    rng = np.random.default_rng(seed)
    frames = al.seconds(length_s)
    t = np.arange(frames) / al.RATE
    x = t / length_s
    vibrato_rate = 4 + 10 * x ** 1.5
    vibrato = 1 + 0.012 * np.sin(2 * math.pi * np.cumsum(vibrato_rate) / al.RATE)
    hz = start_hz * (end_hz / start_hz) ** (x ** 1.3) * vibrato
    phase = np.cumsum(hz) / al.RATE
    tone = 0.6 * saw_from_phase(phase + rng.uniform(), hz, 8) + np.sin(2 * math.pi * 2 * phase) * 0.4
    tone = al.stereo(tone[:, None].astype(np.float32))
    tone = svf(tone, start_hz * 2.5, end_hz * 2.5, q=5.0, mode='band') * 0.7 + tone * 0.3
    tone *= (0.15 + 0.85 * x ** 1.8)[:, None]
    return flange(tone, 2.5, 0.5, mix=0.4)


def torn_hum(length_s, seed=6):
    """A hum being torn away: a D2/A2 saw drone bending down 4 semitones, its low-pass closing, a tremolo that
    speeds up (8 to 40 Hz), chopped by a fluttering gate (the tearing). Stereo."""
    rng = np.random.default_rng(seed)
    frames = al.seconds(length_s)
    t = np.arange(frames) / al.RATE
    x = t / length_s
    bend = 2 ** (-4 * x ** 1.5 / 12)
    out = np.zeros((frames, 2), dtype=np.float32)
    for index, hz in enumerate((D2, A2, D3)):
        for side in range(2):
            phase = np.cumsum(hz * bend * (1 + 0.004 * side + 0.002 * index)) / al.RATE
            out[:, side] += saw_from_phase(phase + rng.uniform(), hz * bend, 16, 6000) * (1.0, 0.6, 0.4)[index]
    out = svf(out, 2400, 500, q=2.0)
    tremolo = 1 - 0.5 * (0.5 + 0.5 * np.sin(2 * math.pi * np.cumsum(8 + 32 * x ** 2) / al.RATE))
    gate_rate = 18 + 30 * x
    gate = (np.sin(2 * math.pi * np.cumsum(gate_rate) / al.RATE + rng.uniform(0, 6)) > -0.4 + 0.5 * x)
    gate = al.lowpass(gate.astype(np.float32)[:, None], 600)[:, 0]
    return out * (tremolo * (0.4 + 0.6 * gate))[:, None]


def finish(c, name, wet_db=-16.0, width=0.2):
    """Common end of every recipe: the small dry room, width (lows centred), a gentle glue, the trim, the master to
    the loudness target, then the hard length with a short fade."""
    out = al.reverb(c, ROOM, wet_db)
    out = al.highpass(out, 28.0)
    if width:
        out = al.widen(out, delay_ms=9.0, amount=width)
    out = al.glue(al.normalize_peak(out, -1.0), threshold_db=-16, ratio=2.0)
    out = al.fade(al.trim_end(al.trim_start(out, -55.0, 0.001), -60.0, 0.03), in_s=0.002, curve=1.0)
    out, info = al.master(out, LOUD[name], max_clip_db=8.0)
    length = LENGTH[name]
    if len(out) / al.RATE > length:
        out = al.fade(al.fit(out, length), out_s=min(0.08, length * 0.25), curve=1.5)
    return out, info


# --- Recipes ----------------------------------------------------------------------------------------------------------
def arrow_cast(p):
    """Magic Arrow leaving the hand, a light sharp dart: the body take (a thin energy whip-crack zipping away), a
    second take's bright zwip burst under it, a synthesized zap gliding down from 3.5 kHz onto D5 through a flanger
    jet, a light sub thump on D (130 to 73 Hz), a crackle tail; small dry room."""
    c = canvas(0.7)
    c = put(c, take(p['body']), 0.02, -12)
    c = put(c, shorten(take(p['burst']), 0.3, 0.12), 0.02, -17)
    c = put(c, zap(0.25, 3500, D5, 0.09, 0.07, seed=11), 0.015, -16, align_hit=False)
    c = put(c, thump(0.25, 130, D2, 0.05, seed=12, body=0.3), 0.02, -17)
    c = put(c, crackle(0.25, 260, 13, decay=lambda x: (1 - x) ** 1.5), 0.05, -23, align_hit=False)
    return finish(c, 'arcane_arrow_cast', width=0.22)


def arrow_impact(p):
    """Magic Arrow striking: the body take (a tight muffled thump with fizz), a brighter take for the electric fizz
    and crackle, a synthesized plasma pop (a saw burst dropping 1.4 kHz to D4 through a closing low-pass: the
    punchy mid), a muffled thump (sub 110 to 37 Hz under low-passed air), a short shimmering fizz burst through a
    wobbling flanger, a crackle tail; no ring, small dry room."""
    c = canvas(0.6)
    c = put(c, take(p['body']), 0.01, -12)
    c = put(c, al.highpass(shorten(take(p['fizz']), 0.3, 0.12), 1500), 0.012, -16)
    c = put(c, pop(0.2, 1400, D4, 0.045, seed=24), 0.01, -14)
    c = put(c, thump(0.3, 110, D1, 0.07, seed=21, body_hz=450, body=0.6), 0.01, -17)
    c = put(c, fizz_burst(0.15, 22, decay_s=0.04), 0.012, -18)
    c = put(c, crackle(0.22, 260, 23, decay=lambda x: (1 - x) ** 2), 0.02, -20, align_hit=False)
    return finish(c, 'arcane_arrow_impact', width=0.2)


def missile_launch(p):
    """One missile of the volley, a round pulsing orb (plays up to seven times in two seconds, so 0.32 s and no
    tail): the body take (a round "vwom" whoosh), the zap take's first 0.2 s (a zap bending down), the synthesized
    orb (detuned saws on D3 through a closing resonant low-pass, throbbing at 30 Hz, a flanger jet), a short
    falling flanged whoosh, a small sub thump (150 to 73 Hz), a pinch of crackle at the end; dry."""
    c = canvas(0.45)
    c = put(c, shorten(take(p['body']), 0.3, 0.1), 0.01, -12)
    c = put(c, shorten(take(p['zap']), 0.2, 0.08), 0.01, -18)
    c = put(c, orb(0.3, D3, seed=31), 0.008, -14, align_hit=False)
    c = put(c, whoosh(0.22, 6000, 900, seed=32), 0.005, -18, align_hit=False)
    c = put(c, thump(0.2, 150, D2, 0.045, seed=33, body=0.2), 0.01, -18)
    c = put(c, crackle(0.16, 320, 34, decay=lambda x: x * (1 - x) * 4), 0.07, -20, align_hit=False)
    return finish(c, 'arcane_missile_launch', wet_db=-20, width=0.15)


def missile_impact(p):
    """One missile striking (up to seven in a row): the body take (a compact low whump with crackling discharge),
    a fizz take high-passed (the bright sizzle), a synthesized plasma pop (a saw burst dropping 1 kHz to D3 through
    a closing low-pass: the round punchy mid), a muffled thump on D (120 to 37 Hz under low-passed air), a short
    shimmering fizz burst, a crackle that dies within 0.2 s; no ring, dry."""
    c = canvas(0.5)
    c = put(c, shorten(take(p['body']), 0.32, 0.12), 0.01, -12)
    c = put(c, al.highpass(shorten(take(p['fizz']), 0.28, 0.12), 1800), 0.012, -16)
    c = put(c, pop(0.2, 1000, D3, 0.05, seed=44, cutoff=(3500.0, 400.0)), 0.01, -12)
    c = put(c, thump(0.28, 120, D1, 0.06, seed=41, body_hz=420, body=0.7), 0.01, -17)
    c = put(c, fizz_burst(0.12, 42, decay_s=0.035), 0.012, -19)
    c = put(c, crackle(0.2, 260, 43, decay=lambda x: (1 - x) ** 2), 0.015, -21, align_hit=False)
    return finish(c, 'arcane_missile_impact', wet_db=-19, width=0.18)


def missiles_charge(p):
    """Energy gathering in the hand: the body take (a quick rising resonant whine, a pulsing hum speeding up), a
    synthesized whine climbing D4 to D6 with a vibrato speeding up through a resonant band-pass and a flanger, a
    low D hum swelling under it, crackle thickening toward the top, a rising flanged whoosh; it stops at the peak."""
    length = 0.92
    c = canvas(length + 0.1)
    body = al.fit(take(p['body']), length)
    body = body * (np.linspace(0.35, 1, len(body)) ** 1.2)[:, None]
    c = put(c, body, 0.0, -12, align_hit=False)
    c = put(c, whine(length, D4, D6, seed=51), 0.0, -15, align_hit=False)
    hum = al.drone(length, [D2, A2], seed=52, beat_hz=3.0, brightness=5) * (np.linspace(0, 1, al.seconds(length))
                                                                           ** 2)[:, None]
    c = put(c, hum, 0.0, -19, align_hit=False)
    c = put(c, crackle(length, 420, 53, decay=lambda x: x ** 1.8), 0.0, -22, align_hit=False)
    c = put(c, whoosh(length, 400, 9000, seed=54, rise=True, curve=2.2), 0.0, -22, align_hit=False)
    c = al.fit(c, length)
    c[-al.seconds(0.03):] *= np.linspace(1, 0, al.seconds(0.03))[:, None]
    return finish(c, 'arcane_missiles_charge', wet_db=-20, width=0.22)


def power_draw(p):
    """Power Draw tears the magic out of a monster and a thread flies it back (0.45-1.3 s): a sharp grab at the
    start (a fluttering rip and a small thump), the suck take (a reversed rush pulling inward, its abrupt end
    on the absorb at 1.12 s) and a synthesized reversed rush sweeping up 300 Hz to 7 kHz, a hum being torn away (a
    D/A saw drone bending down, its tremolo speeding up, chopped by a fluttering gate) with the hum take under it,
    the tether take band-passed and flanged with synthesized crackle along it, then the deep absorbing whump: the
    absorb take (a low boom near A2), a plasma pop dropping onto D3, a sub drop 90 to 37 Hz, a muffled thump and a
    brief fizz; a short dry room."""
    absorb_at = 1.12
    c = canvas(2.2)
    # The grab.
    rip = al.bandpass(np.random.default_rng(61).standard_normal((al.seconds(0.18), 2)).astype(np.float32), 400, 6000)
    flutter = (np.sin(2 * math.pi * 45 * np.arange(len(rip)) / al.RATE) > -0.2).astype(np.float32)
    rip = rip * (al.lowpass(flutter[:, None], 700)[:, 0] * al.adsr_exp(0.18, 0.003, 0.06))[:, None]
    c = put(c, rip, 0.0, -17, align_hit=False)
    c = put(c, thump(0.25, 160, D2, 0.05, seed=62, body=0.4), 0.005, -19)
    # The pull: the suck take's abrupt end lands on the absorb.
    suck = al.trim_end(take(p['suck']), -50.0, 0.005)
    suck_len = len(suck) / al.RATE
    start = absorb_at - suck_len
    if start < 0:
        suck = suck[al.seconds(-start):]
        suck = al.fade(suck, in_s=0.08)
        start = 0.0
    c = put(c, al.fade(al.highpass(suck, 60), out_s=0.01, curve=1.0), start, -14, align_hit=False)
    # A synthesized reversed rush over the whole pull (a band sweeping up 300 Hz to 7 kHz as it grows): the inward
    # rush audible on small speakers, where the suck take is mostly low.
    rush = whoosh(absorb_at, 300, 7000, seed=67, rise=True, curve=1.8)
    c = put(c, al.fade(rush, out_s=0.012, curve=1.0), 0.0, -17, align_hit=False)
    # The hum torn away: it swells in over 0.25 s and is ripped thinner toward the absorb.
    ramp = np.clip(np.linspace(0, absorb_at / 0.25, al.seconds(absorb_at)), 0, 1) ** 1.5
    torn = torn_hum(absorb_at, seed=63) * (ramp * np.linspace(1, 0.6, len(ramp)))[:, None]
    c = put(c, al.fade(torn, out_s=0.04), 0.0, -16, align_hit=False)
    hum = al.fit(take(p['hum']), absorb_at) * ramp[:, None]
    c = put(c, al.fade(al.highpass(hum, 70), out_s=0.05), 0.0, -21, align_hit=False)
    # The tether: crackling along the thread, strongest while it flies back.
    tether = al.bandpass(al.fit(take(p['tether']), absorb_at - 0.05), 1500, 11000)
    shape = np.clip(np.linspace(0, 5, len(tether)), 0, 1) * np.linspace(0.6, 1.0, len(tether))
    tether = flange(tether * shape[:, None], 3.0, 0.5, mix=0.45, lfo_hz=3.0, lfo_ms=0.4)
    c = put(c, al.fade(tether, out_s=0.04), 0.03, -18, align_hit=False)
    c = put(c, crackle(absorb_at - 0.1, 220, 64, decay=lambda x: 0.4 + 0.6 * x), 0.05, -20, align_hit=False)
    # The absorb.
    c = put(c, al.fit(take(p['absorb']), 0.7), absorb_at, -11)
    c = put(c, pop(0.3, 700, D3, 0.08, seed=68, cutoff=(2500.0, 300.0)), absorb_at, -13)
    c = put(c, al.stereo(al.sub_drop(0.8, 90, D1, 0.25, 0.22, click=0.0)), absorb_at, -16)
    c = put(c, thump(0.4, 140, D2, 0.08, seed=65, body_hz=380, body=0.8), absorb_at, -17)
    c = put(c, fizz_burst(0.2, 66, 3000, 12000, decay_s=0.06), absorb_at + 0.005, -21)
    return finish(c, 'arcane_power_draw', wet_db=-17, width=0.25)


RECIPES = {
    'arcane_arrow_cast': arrow_cast,
    'arcane_arrow_impact': arrow_impact,
    'arcane_missiles_charge': missiles_charge,
    'arcane_missile_launch': missile_launch,
    'arcane_missile_impact': missile_impact,
    'arcane_power_draw': power_draw,
}


# --- The held channel (optional, 47022) -------------------------------------------------------------------------------
CHANNEL_TAKE = 'am3_channel_buzz/v1.wav'


def channel_loop():
    """arcane_missiles_channel (47022), a seamless loop for a solo hero's held Arcane Missiles: the buzz take (a low
    throbbing hum, its own peak near D2, seamless from the tool), a synthesized pulse on D3/A3 (detuned saws
    through a low-pass, throbbing four times a second), a faint 1-6 kHz fizz throbbing with it, a flanger sweeping
    twice per loop, faint crackle wrapped round the loop point. Every periodic part is a whole number of cycles over
    the loop, and the filters run over three copies with the middle kept, so the end runs straight into the start."""
    bed = take(CHANNEL_TAKE)
    n = len(bed)
    length_s = n / al.RATE
    t = np.arange(n) / al.RATE

    def snap(hz):
        return round(hz * length_s) / length_s

    rng = np.random.default_rng(71)
    pulse = np.zeros((n, 2), dtype=np.float32)
    for index, (hz, level) in enumerate(((D3, 1.0), (A3, 0.5))):
        for side in range(2):
            f = snap(hz * (1 + 0.004 * side))
            phase = f * t + rng.uniform()
            pulse[:, side] += level * sum(np.sin(2 * math.pi * k * phase) / k for k in range(1, 9))
    throb_hz = snap(4.0)
    pulse *= (0.6 + 0.4 * np.sin(2 * math.pi * throb_hz * t))[:, None]
    pulse = np.tile(pulse, (3, 1))
    pulse = al.lowpass(pulse, 2500)[n:2 * n]
    # A faint energy fizz (band noise 1-6 kHz, throbbing with the pulse): one loop of noise repeated three times and
    # filtered, the middle kept, so it wraps.
    noise = np.tile(rng.standard_normal((n, 2)).astype(np.float32), (3, 1))
    fizz = al.bandpass(noise, 1000, 6000)[n:2 * n] * (0.5 + 0.5 * np.sin(2 * math.pi * throb_hz * t + 1.0))[:, None]
    grains = crackle(length_s + 0.2, 25, 72)
    grains[:al.seconds(0.2)] += grains[n:n + al.seconds(0.2)]
    grains = grains[:n]
    mix = at_punch(bed, -20) + at_punch(pulse, -23) + at_punch(fizz, -29) + at_punch(grains, -33)
    # The flanger sweeping twice per loop, run over three copies so its delay line wraps.
    tiled = np.tile(mix, (3, 1))
    tt = np.arange(len(tiled)) / al.RATE
    index = np.arange(len(tiled), dtype=np.float64)
    lfo_hz = snap(2.0 / length_s)
    flanged = np.empty_like(tiled)
    for side in range(2):
        delay = (2.2 + 1.6 * np.sin(2 * math.pi * lfo_hz * tt + side * 1.1)) * al.RATE / 1000.0
        flanged[:, side] = 0.55 * tiled[:, side] + 0.45 * np.interp(index - delay, index, tiled[:, side])
    mix = al.highpass(flanged, 28)[n:2 * n]
    rms = float(np.sqrt(np.mean(mix ** 2)))
    mix *= al.gain(-23.0) / rms
    peak = float(np.max(np.abs(mix)))
    if peak > al.gain(-1.0):
        mix *= al.gain(-1.0) / peak
    # The seam: the step from the last sample to the first, against the largest step anywhere inside the loop.
    steps = np.abs(np.diff(mix, axis=0)).max(axis=1)
    return mix.astype(np.float32), {'loop_s': round(length_s, 3), 'rms_db': -23.0,
                                    'seam_jump': round(float(np.max(np.abs(mix[0] - mix[-1]))), 4),
                                    'largest_inner_step': round(float(steps.max()), 4),
                                    'inner_step_p99': round(float(np.percentile(steps, 99)), 4)}


# --- The volley preview -----------------------------------------------------------------------------------------------
def volley(launch, impact, interval_s=0.3, count=7, flight_s=0.35):
    """Seven launches one every interval_s and their hits flight_s later, as a player hears a Grandmaster volley
    (positional panning left out)."""
    c = canvas(interval_s * count + flight_s + 0.6)
    for index in range(count):
        c = al.place(c, launch, index * interval_s)
        c = al.place(c, impact, index * interval_s + flight_s, -3.0)
    return al.trim_end(c, -60.0, 0.03)


def main():
    names = sys.argv[1:] or list(RECIPES) + ['arcane_missiles_channel']
    report_path = OUT / 'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for name in names:
        if name == 'arcane_missiles_channel':
            used_takes.clear()
            audio, info = channel_loop()
            al.write(OUT / f'{name}.wav', audio)
            report[name] = {**info, 'takes': list(used_takes), 'seconds': round(len(audio) / al.RATE, 3),
                            'recipe': 'channel_loop'}
            print(f"{name:<26} {len(audio) / al.RATE:5.2f}s {info}")
            continue
        variants = [('', PICKS[name])] + list(ALTERNATES.get(name, {}).items())
        for label, picks in variants:
            used_takes.clear()
            audio, info = RECIPES[name](picks)
            target = OUT / f'{name}.wav' if not label else OUT / 'alt' / f'{name}__{label}.wav'
            al.write(target, audio)
            key = name if not label else f'{name}__{label}'
            report[key] = {**info, 'takes': list(used_takes), 'seconds': round(len(audio) / al.RATE, 3),
                           'recipe': RECIPES[name].__name__}
            print(f"{key:<36} {len(audio) / al.RATE:5.2f}s {info}")
    if (OUT / 'arcane_missile_launch.wav').exists() and (OUT / 'arcane_missile_impact.wav').exists():
        al.write(OUT / 'volley_v3.wav', volley(al.read(OUT / 'arcane_missile_launch.wav'),
                                               al.read(OUT / 'arcane_missile_impact.wav')))
        old = HERE / 'old_installed'
        al.write(OUT / 'volley_v2.wav', volley(al.read(old / 'arcane_missile_launch.wav', 2),
                                               al.read(old / 'arcane_missile_impact.wav', 2)))
    OUT.mkdir(exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
