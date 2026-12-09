"""Shared audio helpers of the Arcane v2 sound set: reading, writing, measuring, filters, synthesis and space.

Everything works on float32 arrays shaped (frames, channels) at 48 kHz, the engine's mix rate (engine/AudioSystem.cpp).
Used by mix.py (the layering and synthesis), measure.py (the listen proxy) and install.py.
"""
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

RATE = 48000


# --- Files ----------------------------------------------------------------------------------------------------------
def probe(path):
    """codec, sample rate and channels of a file, as the engine would read it."""
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                             'stream=codec_name,sample_rate,channels', '-of', 'csv=p=0', str(path)],
                            capture_output=True, text=True, check=True)
    codec, rate, channels = result.stdout.strip().split(',')[:3]
    return codec, int(rate), int(channels)


def read(path, channels=None):
    """Any audio file as float32 (frames, channels) at 48 kHz; channels as stored unless given."""
    if channels is None:
        channels = probe(path)[2]
    result = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', str(channels),
                             '-ar', str(RATE), '-'], capture_output=True, check=True)
    return np.frombuffer(result.stdout, dtype='<f4').reshape(-1, channels).copy()


def write(path, audio):
    """16-bit PCM WAV at 48 kHz (clipped to full scale)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (np.clip(audio, -1.0, 1.0) * 32767.0).round().astype('<i2')
    temp = path.with_name(path.name + '.tmp')
    with wave.open(str(temp), 'wb') as stream:
        stream.setnchannels(audio.shape[1])
        stream.setsampwidth(2)
        stream.setframerate(RATE)
        stream.writeframes(data.tobytes())
    temp.replace(path)


def stereo(audio):
    return audio if audio.shape[1] == 2 else np.repeat(audio[:, :1], 2, axis=1)


def mono(audio):
    return audio.mean(axis=1, keepdims=True)


def db(value):
    return 20.0 * math.log10(max(float(value), 1e-12))


def gain(value_db):
    return 10.0 ** (value_db / 20.0)


def seconds(value):
    return int(round(value * RATE))


def silence(length_s, channels=2):
    return np.zeros((seconds(length_s), channels), dtype=np.float32)


def place(canvas, audio, at_s, level_db=0.0):
    """Mix `audio` into `canvas` starting at `at_s` seconds (the canvas grows if needed); returns the canvas."""
    audio = stereo(audio) if canvas.shape[1] == 2 else mono(audio)
    start = max(0, seconds(at_s))
    end = start + len(audio)
    if end > len(canvas):
        canvas = np.concatenate([canvas, np.zeros((end - len(canvas), canvas.shape[1]), dtype=np.float32)])
    canvas[start:end] += audio * gain(level_db)
    return canvas


def fit(audio, length_s):
    """Cut or pad to a length."""
    frames = seconds(length_s)
    if len(audio) >= frames:
        return audio[:frames].copy()
    return np.concatenate([audio, np.zeros((frames - len(audio), audio.shape[1]), dtype=np.float32)])


def fade(audio, in_s=0.0, out_s=0.0, curve=2.0):
    audio = audio.copy()
    if in_s > 0:
        n = min(len(audio), seconds(in_s))
        audio[:n] *= (np.linspace(0.0, 1.0, n) ** curve)[:, None]
    if out_s > 0:
        n = min(len(audio), seconds(out_s))
        audio[len(audio) - n:] *= (np.linspace(1.0, 0.0, n) ** curve)[:, None]
    return audio


def trim_start(audio, threshold_db=-50.0, preroll_s=0.002):
    level = np.abs(audio).max(axis=1)
    above = np.nonzero(level > gain(threshold_db))[0]
    if len(above) == 0:
        return audio
    return audio[max(0, above[0] - seconds(preroll_s)):].copy()


def trim_end(audio, threshold_db=-62.0, fade_s=0.03):
    level = np.abs(audio).max(axis=1)
    above = np.nonzero(level > gain(threshold_db))[0]
    if len(above) == 0:
        return audio
    return fade(audio[:min(len(audio), above[-1] + seconds(fade_s))], out_s=fade_s, curve=1.0)


def peak_at(audio, window_s=0.02):
    """Seconds from the start to the loudest short window (the hit)."""
    env = envelope(audio, window_s)
    return float(np.argmax(env)) * window_s


def normalize_peak(audio, peak_db=-1.0):
    peak = float(np.max(np.abs(audio))) or 1.0
    return audio * (gain(peak_db) / peak)


# --- Filters --------------------------------------------------------------------------------------------------------
def highpass(audio, hz, order=2):
    return sosfilt(butter(order, hz, 'highpass', fs=RATE, output='sos'), audio, axis=0).astype(np.float32)


def lowpass(audio, hz, order=2):
    return sosfilt(butter(order, hz, 'lowpass', fs=RATE, output='sos'), audio, axis=0).astype(np.float32)


def bandpass(audio, low, high, order=2):
    return sosfilt(butter(order, [low, high], 'bandpass', fs=RATE, output='sos'), audio, axis=0).astype(np.float32)


def sweep_lowpass(audio, start_hz, end_hz, block_s=0.01):
    """A one-pole low-pass whose cutoff glides exponentially from start_hz to end_hz over the clip (the world's
    sound drained or returning)."""
    out = np.empty_like(audio)
    state = audio[0].astype(np.float64) if len(audio) else np.zeros(audio.shape[1])   # no click at the start
    frames = len(audio)
    block = max(1, seconds(block_s))
    for begin in range(0, frames, block):
        t = begin / max(1, frames - 1)
        hz = start_hz * (end_hz / start_hz) ** t
        coefficient = math.exp(-2 * math.pi * hz / RATE)
        chunk = audio[begin:begin + block].astype(np.float64)
        y, zf = lfilter([1 - coefficient], [1, -coefficient], chunk, axis=0,
                        zi=(state * coefficient)[None, :])
        out[begin:begin + block] = y
        state = y[-1]
    return out.astype(np.float32)


def tape_pitch(audio, semitones):
    """Resample: played slower (down) or faster (up), length changes with it."""
    ratio = 2 ** (semitones / 12)
    positions = np.arange(0, len(audio) - 1, ratio)
    return np.stack([np.interp(positions, np.arange(len(audio)), audio[:, c]) for c in range(audio.shape[1])],
                    axis=1).astype(np.float32)


def tape_stop(audio, start_s, stop_s, end_ratio=0.05):
    """From start_s the playback rate glides down to end_ratio over stop_s (a tape or a world slowing to a halt)."""
    head = audio[:seconds(start_s)]
    rest = audio[seconds(start_s):]
    frames = seconds(stop_s)
    rate = 1.0 - (1.0 - end_ratio) * (np.linspace(0.0, 1.0, frames) ** 1.4)
    positions = np.cumsum(rate)
    positions = positions[positions < len(rest) - 1]
    slowed = np.stack([np.interp(positions, np.arange(len(rest)), rest[:, c]) for c in range(rest.shape[1])],
                      axis=1).astype(np.float32)
    return np.concatenate([head, slowed])


def widen(audio, delay_ms=11.0, amount=0.35, low_keep_hz=180.0):
    """Mono-compatible width: the side is a delayed, high-passed copy (lows stay centred)."""
    audio = stereo(audio)
    m = audio.mean(axis=1)
    shifted = np.concatenate([np.zeros(seconds(delay_ms / 1000.0)), m])[:len(m)]
    side = highpass(shifted[:, None], low_keep_hz)[:, 0] * amount
    return np.stack([audio[:, 0] + side, audio[:, 1] - side], axis=1).astype(np.float32)


def reverse(audio):
    return audio[::-1].copy()


# --- Space ----------------------------------------------------------------------------------------------------------
def impulse(length_s, decay_s, seed, damp_start_hz=9000.0, damp_end_hz=1800.0, predelay_ms=12.0, density=1.0):
    """A synthetic stereo hall: decorrelated decaying noise per side, darker as it decays (fixed seed)."""
    rng = np.random.default_rng(seed)
    frames = seconds(length_s)
    t = np.arange(frames) / RATE
    envelope_curve = np.exp(-6.91 * t / decay_s)            # -60 dB at decay_s
    noise = rng.standard_normal((frames, 2)).astype(np.float32) * density
    noise *= envelope_curve[:, None]
    noise = sweep_lowpass(noise, damp_start_hz, damp_end_hz)
    noise[:seconds(0.004)] *= np.linspace(0, 1, seconds(0.004))[:, None]
    pre = np.zeros((seconds(predelay_ms / 1000.0), 2), dtype=np.float32)
    ir = np.concatenate([pre, noise])
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def reverb(audio, ir, wet_db=-10.0, dry=1.0):
    """Convolve with a stereo impulse; the wet is levelled relative to the dry signal's RMS."""
    audio = stereo(audio)
    wet = np.stack([fftconvolve(audio[:, 0], ir[:, 0]), fftconvolve(audio[:, 1], ir[:, 1])], axis=1)
    wet = wet.astype(np.float32)
    dry_rms = float(np.sqrt(np.mean(audio ** 2))) or 1e-9
    wet_rms = float(np.sqrt(np.mean(wet[:len(audio)] ** 2))) or 1e-9
    wet *= gain(wet_db) * dry_rms / wet_rms
    out = wet.copy()
    out[:len(audio)] += audio * dry
    return out


# --- Synthesis ------------------------------------------------------------------------------------------------------
def adsr_exp(length_s, attack_s, decay_s, curve=1.0):
    """Attack ramp then exponential decay (time constant decay_s)."""
    t = np.arange(seconds(length_s)) / RATE
    attack = np.clip(t / max(attack_s, 1e-4), 0, 1) ** curve
    return (attack * np.exp(-np.maximum(t - attack_s, 0) / decay_s)).astype(np.float32)


def sub_drop(length_s, start_hz, end_hz, glide_s, decay_s, attack_s=0.004, click=0.25, seed=1):
    """A sub-bass drop: a sine gliding from start_hz to end_hz with a soft click, decaying. Mono."""
    t = np.arange(seconds(length_s)) / RATE
    glide = np.clip(t / glide_s, 0, 1)
    hz = end_hz + (start_hz - end_hz) * (1 - glide) ** 2
    phase = 2 * math.pi * np.cumsum(hz) / RATE
    tone = np.sin(phase) + 0.18 * np.sin(2 * phase + 0.3)
    env = adsr_exp(length_s, attack_s, decay_s)
    out = tone * env
    if click:
        rng = np.random.default_rng(seed)
        burst = lowpass(rng.standard_normal((seconds(0.02), 1)).astype(np.float32), 2500)[:, 0]
        burst *= np.exp(-np.arange(len(burst)) / (0.004 * RATE))
        out[:len(burst)] += burst * click
    return out[:, None].astype(np.float32)


# Bell and glass partial ratios: a struck bell (hum, prime, tierce, quint, nominal...) and a struck glass bowl.
BELL_PARTIALS = [(0.5, 0.9, 1.6), (1.0, 1.0, 1.0), (1.19, 0.55, 0.7), (1.5, 0.45, 0.55), (2.0, 0.6, 0.45),
                 (2.51, 0.3, 0.3), (2.66, 0.25, 0.28), (3.01, 0.2, 0.22), (4.17, 0.12, 0.15), (5.43, 0.08, 0.1)]
GLASS_PARTIALS = [(1.0, 1.0, 1.0), (2.76, 0.4, 0.45), (5.40, 0.18, 0.22), (8.93, 0.07, 0.12)]


def struck(fundamental_hz, length_s, decay_s, partials=GLASS_PARTIALS, beat_hz=0.0, seed=2, attack_s=0.002,
           detune=0.0):
    """An additive struck tone (bell or glass): each partial its own level and decay share; a slow beat (two
    slightly apart copies) makes the singing waver. Mono."""
    rng = np.random.default_rng(seed)
    t = np.arange(seconds(length_s)) / RATE
    out = np.zeros_like(t)
    for ratio, level, decay_share in partials:
        hz = fundamental_hz * ratio * (1 + detune * rng.uniform(-1, 1))
        if hz >= RATE / 2 - 1000:
            continue
        phase = rng.uniform(0, 2 * math.pi)
        tone = np.sin(2 * math.pi * hz * t + phase)
        if beat_hz:
            tone = 0.5 * tone + 0.5 * np.sin(2 * math.pi * (hz + beat_hz * ratio) * t + phase * 1.7)
        out += level * tone * np.exp(-t / (decay_s * decay_share))
    attack = np.clip(t / attack_s, 0, 1)
    return (out * attack)[:, None].astype(np.float32)


def chord(fundamentals, length_s, decay_s, partials=GLASS_PARTIALS, beat_hz=0.7, seed=3, spread=0.0, levels=None):
    """Several struck tones together; `spread` delays each by up to that many seconds (a strum). Stereo: each note
    panned across the field."""
    rng = np.random.default_rng(seed)
    out = np.zeros((seconds(length_s + spread + 0.01), 2), dtype=np.float32)
    count = len(fundamentals)
    for index, hz in enumerate(fundamentals):
        level = 1.0 if levels is None else levels[index]
        tone = struck(hz, length_s, decay_s, partials, beat_hz, seed + index)[:, 0] * level
        pan = -0.6 + 1.2 * index / max(1, count - 1)
        left, right = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        start = seconds(rng.uniform(0, spread)) if spread else 0
        out[start:start + len(tone), 0] += tone * left
        out[start:start + len(tone), 1] += tone * right
    return out


def swell(fundamentals, length_s, rise_s, seed=4, brightness=6, vibrato_hz=4.5, vibrato_cents=8, curve=2.5,
          release_s=0.08):
    """A bowed or sung glass swell: harmonic partials falling off with `brightness`, a slow vibrato, rising in level
    (power curve) to the end, then cut with a short release. Stereo, each note its own side."""
    rng = np.random.default_rng(seed)
    frames = seconds(length_s)
    t = np.arange(frames) / RATE
    out = np.zeros((frames, 2), dtype=np.float32)
    for index, hz in enumerate(fundamentals):
        vib = 1 + (2 ** (vibrato_cents / 1200) - 1) * np.sin(2 * math.pi * (vibrato_hz + rng.uniform(-0.6, 0.6)) * t
                                                             + rng.uniform(0, 6.28))
        phase = 2 * math.pi * np.cumsum(hz * vib) / RATE
        tone = np.zeros(frames)
        for harmonic in range(1, brightness + 1):
            if hz * harmonic > 16000:
                break
            tone += np.sin(harmonic * phase + rng.uniform(0, 6.28)) / harmonic ** 1.4
        # a bow's grain: slow random amplitude flutter
        flutter = 1 + 0.12 * lowpass(rng.standard_normal((frames, 1)).astype(np.float32), 9)[:, 0] * 8
        tone *= flutter
        pan = (index % 2) * 2 - 1
        out[:, 0] += tone * (0.75 if pan < 0 else 0.45)
        out[:, 1] += tone * (0.45 if pan < 0 else 0.75)
    level = np.clip(t / rise_s, 0, 1) ** curve
    out *= level[:, None]
    return fade(out, out_s=release_s, curve=1.0)


def shimmer(length_s, density_per_s, low_hz, high_hz, grain_s=0.06, seed=5, decay_curve=None):
    """Sparkle: many tiny struck glass grains at random high pitches across the field. `decay_curve(t)` scales the
    grain rate over the clip (0-1)."""
    rng = np.random.default_rng(seed)
    frames = seconds(length_s)
    out = np.zeros((frames + seconds(grain_s * 3), 2), dtype=np.float32)
    count = int(density_per_s * length_s)
    grain_t = np.arange(seconds(grain_s * 3)) / RATE
    for _ in range(count):
        start_s = rng.uniform(0, length_s)
        if decay_curve is not None and rng.uniform() > decay_curve(start_s / length_s):
            continue
        hz = math.exp(rng.uniform(math.log(low_hz), math.log(high_hz)))
        grain = np.sin(2 * math.pi * hz * grain_t + rng.uniform(0, 6.28)) * np.exp(-grain_t / grain_s)
        grain *= rng.uniform(0.3, 1.0)
        pan = rng.uniform(-1, 1)
        start = seconds(start_s)
        out[start:start + len(grain), 0] += grain * math.cos((pan + 1) * math.pi / 4)
        out[start:start + len(grain), 1] += grain * math.sin((pan + 1) * math.pi / 4)
    return out[:frames]


def noise_whoosh(length_s, low_hz, high_hz, seed=6, rise=True, curve=2.0):
    """Filtered noise whose band sweeps up (rise) or down, level following the sweep. Stereo."""
    rng = np.random.default_rng(seed)
    frames = seconds(length_s)
    noise = rng.standard_normal((frames, 2)).astype(np.float32)
    start, end = (low_hz, high_hz) if rise else (high_hz, low_hz)
    swept = sweep_lowpass(noise, start, end)
    swept = highpass(swept, min(start, end) * 0.5)
    t = np.linspace(0, 1, frames)
    level = (t if rise else 1 - t) ** curve
    return (swept * level[:, None]).astype(np.float32)


def drone(length_s, fundamentals, seed=7, beat_hz=0.25, brightness=4, loop=False):
    """A held drone: harmonic partials with slow beating. With `loop`, every frequency is rounded to a whole number
    of cycles over the length, so the end runs straight into the start."""
    rng = np.random.default_rng(seed)
    frames = seconds(length_s)
    t = np.arange(frames) / RATE
    out = np.zeros((frames, 2), dtype=np.float32)

    def snap(hz):
        return round(hz * length_s) / length_s if loop else hz

    for index, hz in enumerate(fundamentals):
        for harmonic in range(1, brightness + 1):
            for side, offset in ((0, 0.0), (1, beat_hz)):
                f = snap(hz * harmonic + offset * harmonic)
                out[:, side] += np.sin(2 * math.pi * f * t + rng.uniform(0, 6.28)) / harmonic ** 1.6
    return out


# --- Dynamics -------------------------------------------------------------------------------------------------------
def envelope(audio, window_s=0.01):
    m = audio.mean(axis=1) if audio.ndim == 2 else audio
    size = max(1, seconds(window_s))
    count = len(m) // size
    if count == 0:
        return np.array([math.sqrt(float(np.mean(m ** 2)))])
    return np.sqrt(np.mean(m[:count * size].reshape(count, size) ** 2, axis=1))


def limit(audio, ceiling_db=-1.0, lookahead_s=0.003, release_s=0.08):
    """A look-ahead peak limiter (instant attack inside the look-ahead, exponential release)."""
    from scipy.ndimage import minimum_filter1d
    ceiling = gain(ceiling_db)
    level = np.abs(audio).max(axis=1)
    needed = np.minimum(1.0, ceiling / np.maximum(level, 1e-9))
    ahead = max(1, seconds(lookahead_s))
    held = minimum_filter1d(needed, size=2 * ahead + 1, mode='nearest')
    coefficient = math.exp(-1.0 / (release_s * RATE))
    # exponential release as a recursive filter on the "gain reduction" (attack instant)
    g = np.empty_like(held)
    current = 1.0
    for index in range(len(held)):
        target = held[index]
        current = target if target < current else target + (current - target) * coefficient
        g[index] = current
    smooth = max(1, ahead // 2)
    g = np.minimum(np.convolve(np.pad(g, (smooth, smooth), mode='edge'), np.ones(smooth) / smooth,
                               mode='same')[smooth:-smooth], held)
    out = audio * g[:, None]
    peak = float(np.max(np.abs(out))) or 1.0
    if peak > ceiling:
        out *= ceiling / peak
    return out.astype(np.float32), -db(float(g.min()))


def glue(audio, threshold_db=-18.0, ratio=2.5, attack_s=0.01, release_s=0.15, makeup_db=0.0):
    """A gentle RMS compressor (feed-forward on the mono level), for the layers to sit as one sound."""
    level = np.sqrt(np.convolve(audio.mean(axis=1) ** 2, np.ones(seconds(0.005)) / seconds(0.005), mode='same'))
    level_db = 20 * np.log10(np.maximum(level, 1e-9))
    over = np.maximum(level_db - threshold_db, 0)
    reduction = over * (1 - 1 / ratio)
    att, rel = math.exp(-1 / (attack_s * RATE)), math.exp(-1 / (release_s * RATE))
    smoothed = np.empty_like(reduction)
    current = 0.0
    for index, value in enumerate(reduction):
        coefficient = att if value > current else rel
        current = value + (current - value) * coefficient
        smoothed[index] = current
    return (audio * (10 ** ((makeup_db - smoothed) / 20))[:, None]).astype(np.float32)


def soft_clip(audio, ceiling, knee_db=6.0):
    """A soft clipper: transparent below `knee_db` under the ceiling, then a tanh curve that never passes the
    ceiling. On short peaks (stacked transients) it shaves without the pumping a limiter's release gives a body."""
    knee = ceiling * gain(-knee_db)
    magnitude = np.abs(audio)
    over = magnitude > knee
    shaped = magnitude.copy()
    room = ceiling - knee
    shaped[over] = knee + room * np.tanh((magnitude[over] - knee) / room)
    return (np.sign(audio) * shaped).astype(np.float32)


def master(audio, lufs_target, ceiling_db=-1.0, max_limit_db=4.0, max_clip_db=5.0):
    """Peak-normalise, then lift until the loudest 400 ms (momentary loudness as played, LUFS) reaches the target.
    The stacked transient peaks go through a soft clipper first (at most max_clip_db of lift into it), then the
    look-ahead limiter holds the ceiling, never taking off more than max_limit_db: a heavy shot stays a shot, not a
    squashed block; if the target cannot be met within both, it is missed and the report says by how much.
    Returns the audio and a report: the lift, the part of it into the clipper, the share of samples in the
    clipper's knee, the limiter's deepest reduction (dB) and the loudness reached."""
    audio = normalize_peak(audio, ceiling_db)
    ceiling = gain(ceiling_db)

    def attempt(boost):
        clipped = soft_clip(audio * gain(min(boost, max_clip_db)), ceiling)
        out, reduction = limit(clipped * gain(max(0.0, boost - max_clip_db)), ceiling_db)
        return out, reduction, loudness(stereo(out))[0]

    out, reduction, level = attempt(0.0)
    if level >= lufs_target:
        return out * gain(lufs_target - level), {'boost_db': round(lufs_target - level, 1), 'clip_db': 0.0,
                                                  'knee_share': 0.0, 'limited_db': 0.0,
                                                  'lufs_max_m': round(lufs_target, 1)}
    low, high = 0.0, max_clip_db + max_limit_db + 6.0
    best = (out, reduction, level, 0.0)
    for _ in range(14):
        boost = (low + high) / 2
        out, reduction, level = attempt(boost)
        if reduction > max_limit_db or level > lufs_target + 0.05:
            high = boost
        else:
            low = boost
            best = (out, reduction, level, boost)
        if high - low < 0.05:
            break
    out, reduction, level, boost = best
    lifted = np.abs(audio) * gain(min(boost, max_clip_db))
    in_knee = float(np.mean(lifted.max(axis=1) > ceiling * gain(-6.0)))
    return out, {'boost_db': round(boost, 1), 'clip_db': round(min(boost, max_clip_db), 1),
                 'knee_share': round(in_knee, 4), 'limited_db': round(reduction, 1), 'lufs_max_m': round(level, 1)}


# --- Measurement ----------------------------------------------------------------------------------------------------
def moving_mean(values, size):
    """The mean of every full window of `size` samples (a running sum: fast for long windows)."""
    total = np.concatenate([[0.0], np.cumsum(values, dtype=np.float64)])
    return (total[size:] - total[:-size]) / size


def punch(audio):
    """The loudest 100 ms window's RMS (dBFS)."""
    m = audio.mean(axis=1)
    size = seconds(0.1)
    if len(m) <= size:
        return db(math.sqrt(float(np.mean(m ** 2))))
    return db(math.sqrt(float(moving_mean(m.astype(np.float64) ** 2, size).max())))


def k_weight(audio):
    """ITU-R BS.1770 K-weighting at 48 kHz (high shelf pre-filter, then the RLB high-pass)."""
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    return lfilter(b2, a2, lfilter(b1, a1, audio, axis=0), axis=0)


def loudness(audio):
    """Momentary-max loudness (400 ms windows, LUFS) and gated integrated loudness (LUFS), BS.1770 channel sum (a mono
    file counts as one channel, as a mono source played through two speakers would measure +3 dB)."""
    weighted = k_weight(audio.astype(np.float64))
    size, hop = seconds(0.4), seconds(0.1)
    if len(weighted) < size:
        weighted = np.concatenate([weighted, np.zeros((size - len(weighted), weighted.shape[1]))])
    power = np.sum([moving_mean(weighted[:, c] ** 2, size)[::hop] for c in range(weighted.shape[1])], axis=0)
    blocks = -0.691 + 10 * np.log10(np.maximum(power, 1e-12))
    momentary_max = float(blocks.max())
    gated = power[blocks > -70]
    if len(gated) == 0:
        return momentary_max, -70.0
    relative = -0.691 + 10 * math.log10(float(gated.mean())) - 10
    gated = power[blocks > max(-70, relative)]
    integrated = -0.691 + 10 * math.log10(float(gated.mean()))
    return momentary_max, integrated


BANDS = [('sub', 20, 60), ('low', 60, 200), ('lowmid', 200, 800), ('mid', 800, 3000), ('presence', 3000, 8000),
         ('high', 8000, 12000), ('air', 12000, 24000)]


def band_shares(audio):
    m = audio.mean(axis=1).astype(np.float64)
    spectrum = np.abs(np.fft.rfft(m)) ** 2
    freqs = np.fft.rfftfreq(len(m), 1.0 / RATE)
    total = float(spectrum[freqs >= 20].sum()) or 1e-12
    return {name: float(spectrum[(freqs >= lo) & (freqs < hi)].sum() / total) for name, lo, hi in BANDS}


def centroid(audio):
    m = audio.mean(axis=1).astype(np.float64)
    spectrum = np.abs(np.fft.rfft(m))
    freqs = np.fft.rfftfreq(len(m), 1.0 / RATE)
    return float(np.sum(freqs * spectrum) / max(float(np.sum(spectrum)), 1e-12))


def tonality(audio, low=150.0, high=6000.0):
    """The share of the energy in [low, high] Hz that sits in spectral peaks (bins more than 9 dB over the median of
    the 300 Hz around them), over 4096-sample frames weighted by their energy: noise reads near 0, a ringing harmonic
    core 0.5 and more, pure tones near 1."""
    from scipy.ndimage import median_filter
    m = audio.mean(axis=1).astype(np.float64)
    size = 4096
    if len(m) < size:
        m = np.pad(m, (0, size - len(m)))
    freqs = np.fft.rfftfreq(size, 1.0 / RATE)
    band = (freqs >= low) & (freqs <= high)
    window = np.hanning(size)
    tonal = total = 0.0
    for begin in range(0, len(m) - size + 1, size // 2):
        power = np.abs(np.fft.rfft(m[begin:begin + size] * window)) ** 2
        floor = median_filter(power, size=int(300 / (RATE / size)) | 1, mode='nearest')
        peaks = power > floor * 7.94
        tonal += float(power[band & peaks].sum())
        total += float(power[band].sum())
    return tonal / total if total > 0 else 0.0


FAMILY_CLASSES = (2, 4, 8, 9, 1)      # D E G# A C# (D Lydian's colour notes), as pitch classes from C


def key_share(audio, low=150.0, high=6000.0, cents=35.0):
    """The share of the spectral-peak energy in [low, high] Hz that lies within `cents` of the family's pitch classes
    (D E G# A C#): about 0.29 for unrelated material (5 of 12 classes, +-35 of 100 cents), higher for the family."""
    from scipy.ndimage import median_filter
    m = audio.mean(axis=1).astype(np.float64)
    size = 8192
    if len(m) < size:
        m = np.pad(m, (0, size - len(m)))
    freqs = np.fft.rfftfreq(size, 1.0 / RATE)
    band = (freqs >= low) & (freqs <= high)
    midi = 69 + 12 * np.log2(np.maximum(freqs, 1.0) / 440.0)
    deviation = np.abs(midi - np.round(midi)) * 100
    near = np.isin(np.round(midi).astype(int) % 12, FAMILY_CLASSES) & (deviation <= cents)
    window = np.hanning(size)
    inside = total = 0.0
    for begin in range(0, len(m) - size + 1, size // 2):
        power = np.abs(np.fft.rfft(m[begin:begin + size] * window)) ** 2
        floor = median_filter(power, size=int(300 / (RATE / size)) | 1, mode='nearest')
        peaks = band & (power > floor * 7.94)
        inside += float(power[peaks & near].sum())
        total += float(power[peaks].sum())
    return inside / total if total > 0 else 0.0


def attack_ms(audio):
    """Milliseconds from the first 5 ms window within 30 dB of the loudest to the first within 3 dB of it: how hard
    the sound hits (a few ms is a blow, hundreds a swell)."""
    env = envelope(audio, 0.005)
    top = float(env.max()) or 1e-9
    start = int(np.argmax(env > top * gain(-30)))
    reach = int(np.argmax(env > top * gain(-3)))
    return (reach - start) * 5


def tail(audio, drop_db=40.0):
    """Seconds from the loudest 10 ms window until the level stays more than drop_db below it."""
    env = envelope(audio, 0.01)
    top = int(np.argmax(env))
    floor = env[top] * gain(-drop_db)
    above = np.nonzero(env > floor)[0]
    return (int(above[-1]) - top) * 0.01 if len(above) else 0.0


def width(audio):
    """Side over mid energy (0 for mono)."""
    if audio.shape[1] < 2:
        return 0.0
    mid = (audio[:, 0] + audio[:, 1]) / 2
    side = (audio[:, 0] - audio[:, 1]) / 2
    return float(np.sum(side ** 2) / max(float(np.sum(mid ** 2)), 1e-12))


def measure(audio):
    peak = float(np.max(np.abs(audio))) or 1e-9
    env = envelope(audio, 0.01)
    active = env > env.max() * gain(-40)
    active_rms = math.sqrt(float(np.mean(env[active] ** 2))) if active.any() else 1e-9
    momentary, integrated = loudness(stereo(audio))     # as played: a mono clip goes to both sides
    shares = band_shares(audio)
    return {
        'seconds': round(len(audio) / RATE, 3),
        'channels': int(audio.shape[1]),
        'peak_db': round(db(peak), 1),
        'punch_db': round(punch(audio), 1),
        'lufs_max_m': round(momentary, 1),
        'lufs_i': round(integrated, 1),
        'crest_db': round(db(peak) - db(active_rms), 1),
        'low_share': round(shares['sub'] + shares['low'], 3),
        'sub_share': round(shares['sub'], 3),
        'bands': {k: round(v, 3) for k, v in shares.items()},
        'centroid_hz': int(centroid(audio)),
        'tonality': round(tonality(audio), 2),
        'key_share': round(key_share(audio), 2),
        'chime': round(tonality(audio, 1000.0, 8000.0), 2),
        'attack_ms': attack_ms(audio),
        'tail_s': round(tail(audio), 2),
        'width': round(width(audio), 3),
        'hit_s': round(peak_at(audio), 2),
    }
