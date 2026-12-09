#!/usr/bin/env python3
"""Time Stop's cast for an instant freeze (BRIEF_TIME_STOP.md): mix/time_stop_cast.wav, its impact at exactly
IMPACT_S (0.12 s) from the file's start, where game/fx/TimeStopScreenEffect.h's TimeStopCastImpactSeconds puts the
screen's flash. Writes mix/time_stop_cast.wav and the alternatives in mix/alt/, and the cast's entry in
mix/report.json.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/time_stop.py

Every impact layer is placed by its onset (the first millisecond within 15 dB of its loudest), not by its loudest
point, so the impact starts on 0.12 s and its peak follows within a few milliseconds.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
import mix  # noqa: E402
from audiolib import BELL_PARTIALS  # noqa: E402
from mix import D1, D2, A2, D5  # noqa: E402

IMPACT_S = 0.12
LENGTH_S = 2.0
LOUDNESS = -7.0                 # v2's cast (-7.1), above Armageddon (-8.3)
OUT = HERE / 'mix'

PICKS = {'boom': 'ts3_freeze_hit/v2.wav', 'weight': 'ts3_halt/v2.wav', 'clang': 'ts3_clang_gong/v1.wav',
         'strike': 'ts3_clang/v1.wav',
         'stop': 'ts3_tapestop/v2.wav', 'lead': 'ts3_suck/v2.wav', 'shimmer': 'ts3_frozen_shimmer/v2.wav'}
ALTERNATES = {
    'slam': {**PICKS, 'boom': 'ts3_slam/v1.wav', 'strike': 'ts3_clang_gong/v2.wav'},
    'machine': {**PICKS, 'stop': 'ts3_powerdown/v2.wav', 'strike': 'ts3_clang/v2.wav'},
}


def onset(audio, below_db=15.0):
    """Seconds to the first 1 ms window within below_db of the loudest one."""
    env = al.envelope(audio, 0.001)
    return float(np.argmax(env >= env.max() * al.gain(-below_db))) * 0.001


def at_onset(canvas, audio, at_s, punch_db):
    """Place a layer at a punch level with its onset on at_s (the head before the onset is cut, with a 1 ms fade)."""
    start = onset(audio)
    audio = al.fade(audio[al.seconds(start):], in_s=0.001, out_s=0.01, curve=1.0)
    return al.place(canvas, mix.at_punch(audio, punch_db), at_s)



def mix_tune(audio, low=60.0, high=1000.0):
    """Tape-shift a pitched take so its strongest peak in [low, high] lands on the nearest D or A (at most 3.5
    semitones; the length changes with it)."""
    m = audio.mean(axis=1)
    start = al.seconds(onset(audio))
    segment = m[start:start + al.seconds(0.8)]
    spectrum = np.abs(np.fft.rfft(segment * np.hanning(len(segment))))
    freqs = np.fft.rfftfreq(len(segment), 1.0 / al.RATE)
    band = (freqs >= low) & (freqs <= high)
    peak_hz = float(freqs[band][np.argmax(spectrum[band])])
    best = min((12 * np.log2(base * 2 ** octave / peak_hz) for base in (D2, A2) for octave in range(-2, 5)),
               key=abs)
    return (al.tape_pitch(audio, best) if 0.15 < abs(best) <= 3.5 else audio), peak_hz, float(best)


def time_stop_cast(p):
    """Time freezing in an instant (the impact at 0.12 s): a 0.11 s lead sucked in, quiet (the end of a reversed
    swell take and a synthesized reversed rush, cut off 10 ms before the hit); at 0.12 s a huge deep punchy impact
    (the boom take, the heavy halt take under it, a sub drop 80 Hz to D1, a punchy thump 170 Hz to D1, a choked
    burst of air stopping dead after 60 ms) with a heavy clang inside it (the deep gong-clang take and, quieter, the
    clock-hammer strike take, both tuned to D or A, and a synthesized D2 bell), its lows driven through a saturator
    for weight on small speakers; held 40 ms, then decaying; then the world's sound stretching and dying: from
    0.22 s everything slows like a stopping tape (pitch sliding down to a quarter speed over 1.3 s) while a low-pass
    closes from 12 kHz to 220 Hz, the tape-stop take (rumble and noise dragged to a halt) under it; a frozen high
    shimmer (the shimmer take and a faint held D5/A5) left hanging over a low D/A hum into the held loop."""
    c = mix.canvas(LENGTH_S + 0.5)
    # The lead: under 0.12 s, sucked in, cut off just before the hit.
    lead = al.trim_end(mix.take(p['lead']), -50.0, 0.002)
    lead = lead[-al.seconds(IMPACT_S - 0.01):]
    rush = mix.whoosh(IMPACT_S - 0.01, 600, 9000, seed=301, rise=True, curve=2.5)
    head = mix.at_punch(lead, -25) + mix.at_punch(rush, -28)
    head = al.fade(head, in_s=0.02, out_s=0.004, curve=1.0)
    c = al.place(c, head, 0.0)
    # The impact (all on 0.12 s by onset).
    hit = mix.canvas(LENGTH_S + 0.5)
    hit = at_onset(hit, mix.take(p['boom']), 0.0, -10)
    hit = at_onset(hit, mix.take(p['weight']), 0.0, -18)
    clang, clang_hz, clang_shift = mix_tune(mix.take(p['clang']))
    hit = at_onset(hit, clang, 0.0, -11)
    strike, _, _ = mix_tune(mix.take(p['strike']))
    hit = at_onset(hit, strike, 0.0, -16)
    bell = al.stereo(al.struck(D2, 2.0, 1.2, BELL_PARTIALS, seed=302, attack_s=0.001))
    hit = at_onset(hit, bell, 0.0, -16)
    hit = at_onset(hit, al.stereo(al.sub_drop(1.5, 80, D1, 0.35, 0.5, attack_s=0.001)), 0.0, -12)
    hit = at_onset(hit, mix.thump(0.4, 170, D1, 0.1, seed=306, body_hz=900, body=0.9), 0.0, -11)
    air = mix.fizz_burst(0.08, 303, 400, 12000, decay_s=0.05)
    air[al.seconds(0.05):] *= np.linspace(1, 0, len(air) - al.seconds(0.05))[:, None] ** 3     # stopping dead
    hit = at_onset(hit, air, 0.0, -15)
    # Weight a small speaker can play: the impact's lows driven through a soft saturator, the harmonics it makes
    # (120 Hz-2.5 kHz) blended in.
    peak = float(np.max(np.abs(hit))) or 1.0
    driven = np.tanh(hit / peak * al.gain(14.0))
    hit = hit + al.bandpass(driven, 120, 2500) * peak * 0.35
    # One blow, then dying: the impact's layers held for 40 ms, then decaying (-10 dB by about 0.55 s), so the hit
    # is the loudest moment and what follows is its ring being dragged down.
    t = np.arange(len(hit)) / al.RATE
    hit *= np.where(t < 0.04, 1.0, np.exp(-(t - 0.04) / 0.25) * 0.65 + np.exp(-(t - 0.04) / 0.9) * 0.35)[:, None]
    # The world stretching and dying: from 0.1 s after the hit, everything slows like a stopping tape and darkens.
    hit = al.reverb(hit, mix.ROOM, -14)
    hold = al.seconds(0.1)
    slowed = al.tape_stop(hit[hold:], 0.0, 1.3, end_ratio=0.25)
    hit = np.concatenate([hit[:hold], slowed])
    hit = np.concatenate([hit[:hold], al.sweep_lowpass(hit[hold:], 12000, 220)])
    stop = al.fade(mix.take(p['stop']), in_s=0.1, curve=1.0)
    stop = al.sweep_lowpass(stop, 9000, 400) * np.exp(-np.arange(len(stop)) / al.RATE / 0.7)[:, None]
    hit = al.place(hit, mix.at_punch(stop, -23), 0.06)
    # Left hanging: a frozen high shimmer and a low D/A hum handing over to the loop.
    shimmer = al.fade(al.fit(mix.take(p['shimmer']), 1.6), in_s=0.4, out_s=0.6)
    hit = al.place(hit, mix.at_punch(shimmer, -30), 0.25)
    held = al.drone(1.6, [D5, D5 * 1.5], seed=304, beat_hz=0.6, brightness=2)
    hit = al.place(hit, mix.at_punch(al.fade(held, in_s=0.5, out_s=0.6), -33), 0.3)
    hum = al.lowpass(al.drone(1.7, [D1 * 2, A2], seed=305, beat_hz=0.25, brightness=3), 350)
    hit = al.place(hit, mix.at_punch(al.fade(hum, in_s=0.4, out_s=0.5), -25), 0.2)
    c = al.place(c, hit, IMPACT_S)
    c = al.fit(c, LENGTH_S)
    c = al.highpass(c, 22)
    c = al.widen(c, amount=0.35)
    c = al.fade(c, out_s=0.35, curve=1.5)
    out, info = al.master(c, LOUDNESS, max_clip_db=8.0, max_limit_db=6.0)
    return out, {**info, 'impact_s': IMPACT_S, 'clang_peak_hz': round(clang_hz, 1),
                 'clang_shift_st': round(clang_shift, 2)}


def main():
    report_path = OUT / 'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for label, picks in [('', PICKS)] + list(ALTERNATES.items()):
        mix.used_takes.clear()
        audio, info = time_stop_cast(picks)
        key = 'time_stop_cast' + (f'__{label}' if label else '')
        al.write(OUT / (f'{key}.wav' if not label else f'alt/{key}.wav'), audio)
        report[key] = {**info, 'takes': list(mix.used_takes), 'seconds': round(len(audio) / al.RATE, 3),
                       'recipe': 'time_stop_cast'}
        print(f'{key:<32} {len(audio) / al.RATE:5.2f}s {info}')
    report_path.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
