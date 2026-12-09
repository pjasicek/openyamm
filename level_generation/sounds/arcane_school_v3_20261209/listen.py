"""The v3 listen proxy additions (on top of audiolib.measure): what a take does over time, since nobody here hears it.

- `contour(audio)`: the level per 40 ms in dB under the loudest (a text sparkline of the envelope).
- `pitch_track(audio)`: the strongest spectral peak per 30 ms frame in 80-5000 Hz where the frame is loud, and the
  glide from the first to the last loud frame in semitones (a zap or a whine reads as a clear slope).
- `flatness(audio)`: mean spectral flatness over the loud frames (0 a pure tone, near 1 white noise).
- `crackle(audio)`: how spiky the 2.5-12 kHz band is (the kurtosis of its 1 ms envelope): steady hiss about 2-3,
  crackle and sparkle much higher.
- `phasiness(audio)`: the spread over time of the spectral notches (a moving comb or flanger makes the spectrum's
  shape change from frame to frame): the mean frame-to-frame change of the 300-8000 Hz log spectrum, in dB.
"""
import math

import numpy as np

import audiolib as al

BLOCKS = ' .:-=+*#%@'


def contour(audio, step_s=0.04, floor_db=-40.0):
    env = al.envelope(audio, step_s)
    top = float(env.max()) or 1e-9
    out = []
    for value in env:
        level = max(floor_db, al.db(value / top))
        out.append(BLOCKS[int(round((level - floor_db) / -floor_db * (len(BLOCKS) - 1)))])
    return ''.join(out)


def frames(audio, size=1440, hop=720):
    m = audio.mean(axis=1).astype(np.float64)
    if len(m) < size:
        m = np.pad(m, (0, size - len(m)))
    window = np.hanning(size)
    starts = range(0, len(m) - size + 1, hop)
    spectra = np.array([np.abs(np.fft.rfft(m[s:s + size] * window)) for s in starts])
    levels = np.array([math.sqrt(float(np.mean(m[s:s + size] ** 2))) for s in starts])
    return spectra, levels, np.fft.rfftfreq(size, 1.0 / al.RATE)


def loud_mask(levels, drop_db=20.0):
    return levels > (levels.max() or 1e-9) * al.gain(-drop_db)


def pitch_track(audio, low=80.0, high=5000.0):
    spectra, levels, freqs = frames(audio)
    band = (freqs >= low) & (freqs <= high)
    loud = loud_mask(levels)
    track = []
    for spectrum, is_loud in zip(spectra, loud):
        if is_loud:
            track.append(float(freqs[band][np.argmax(spectrum[band])]))
    if len(track) < 2:
        return track, 0.0
    head = float(np.median(track[:max(1, len(track) // 4)]))
    tail = float(np.median(track[-max(1, len(track) // 4):]))
    return track, 12 * math.log2(max(tail, 1.0) / max(head, 1.0))


def flatness(audio):
    spectra, levels, freqs = frames(audio)
    band = (freqs >= 100) & (freqs <= 12000)
    loud = loud_mask(levels)
    values = []
    for spectrum in spectra[loud]:
        power = spectrum[band] ** 2 + 1e-20
        values.append(float(np.exp(np.mean(np.log(power))) / np.mean(power)))
    return float(np.mean(values)) if values else 0.0


def crackle(audio):
    high = al.bandpass(al.mono(audio), 2500, 12000)[:, 0].astype(np.float64)
    size = al.seconds(0.001)
    count = len(high) // size
    if count < 8:
        return 0.0
    env = np.sqrt(np.mean(high[:count * size].reshape(count, size) ** 2, axis=1))
    loud = env > env.max() * al.gain(-30)
    env = env[loud]
    if len(env) < 8:
        return 0.0
    centred = env - env.mean()
    return float(np.mean(centred ** 4) / (np.mean(centred ** 2) ** 2 + 1e-20))


def phasiness(audio):
    spectra, levels, freqs = frames(audio, 2048, 512)
    band = (freqs >= 300) & (freqs <= 8000)
    loud = loud_mask(levels, 15.0)
    shaped = []
    for spectrum in spectra[loud]:
        log = 20 * np.log10(spectrum[band] + 1e-9)
        shaped.append(log - np.convolve(log, np.ones(31) / 31, mode='same'))     # the fine shape (notches)
    if len(shaped) < 2:
        return 0.0
    shaped = np.array(shaped)
    return float(np.mean(np.abs(np.diff(shaped, axis=0))))


def late_ticks(audio, after_s=0.08, jump_db=12.0):
    """Lone clicks: 2 ms frames of the 3 kHz-and-up band, later than after_s past the loudest moment, standing more
    than jump_db over the median of the 40 ms around them (a crackle that has thinned out to a single tick, or a
    layer cut off abruptly)."""
    high = al.highpass(al.mono(audio), 3000, 4)[:, 0].astype(np.float64)
    size = al.seconds(0.002)
    count = len(high) // size
    if count < 30:
        return 0
    env = 10 * np.log10(np.mean(high[:count * size].reshape(count, size) ** 2, axis=1) + 1e-14)
    start = int((al.peak_at(audio, 0.002) + after_s) / 0.002)
    ticks = 0
    for index in range(max(start, 10), count - 10):
        if env[index] > np.median(env[index - 10:index + 11]) + jump_db:
            ticks += 1
    return ticks


def describe(audio):
    m = al.measure(audio)
    track, glide = pitch_track(audio)
    m.update({'contour': contour(audio), 'glide_st': round(glide, 1), 'flatness': round(flatness(audio), 2),
              'crackle': round(crackle(audio), 1), 'phasiness': round(phasiness(audio), 1),
              'pitch_start_hz': int(track[0]) if track else 0, 'pitch_end_hz': int(track[-1]) if track else 0,
              'late_ticks': late_ticks(audio)})
    return m


def line(label, m):
    b = m['bands']
    return (f"{label:<30} {m['seconds']:4.2f}s lufs {m['lufs_max_m']:5.1f} crest {m['crest_db']:4.1f} "
            f"<200 {m['low_share']:.2f} lm {b['lowmid']:.2f} mid {b['mid']:.2f} pr {b['presence']:.2f} "
            f"hi {b['high'] + b['air']:.3f} cen {m['centroid_hz']:5d} ton {m['tonality']:.2f} "
            f"chime {m['chime']:.2f} flat {m['flatness']:.2f} crk {m['crackle']:5.1f} "
            f"glide {m['glide_st']:+5.1f} ({m['pitch_start_hz']}->{m['pitch_end_hz']}) att {m['attack_ms']:3d} "
            f"tail {m['tail_s']:.2f} ticks {m['late_ticks']} |{m['contour']}|")
