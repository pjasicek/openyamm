#!/usr/bin/env python3
"""The example's own music and ambient sounds, synthesised from nothing (no recording, no sample of anyone's): own
work of the OpenYAMM project, free to reuse like the rest of the example.

    python3 make_audio.py [--mod <mod folder>]

Writes into the mod (default ../mods/bloodmoon_isle):

    assets/music/bloodmoon_isle_moonrise.mp3   the isle's track (music 100011 in tables/music.yml; the isle's
                                                map_stats music, studio/isle/project.yml): about 70 s in D minor, a
                                                drone, a slow pad over Dm - Bb - Gm - A and a sparse bell melody,
                                                with a reverb tail; MP3 128 kbit/s, 44.1 kHz stereo
    assets/audio/bloodmoon_isle_surf.wav        shore waves, a 12 s loop (the isle's ambient sounds,
                                                studio/isle/sketch.yml)
    assets/audio/bloodmoon_isle_moon_hum.wav    a low hum with a slow beat, a 6 s loop (the ossuary's ambient sound,
                                                studio/house/objects.yml, and the altar on Evenmorn, maps/out09.yml)

The clips are 16-bit PCM, 22050 Hz, mono, as the game's own; each loop ends where it starts. The same seed gives
the same files. Needs python3 with NumPy and SciPy, and ffmpeg with libmp3lame for the MP3.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from scipy import signal

CLIP_RATE = 22050
MUSIC_RATE = 44100
SEED = 7001


def write_wav(path, samples, rate, channels=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(np.round(samples * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as file:
        file.setnchannels(channels)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes(pcm.tobytes())


def normalise(samples, peak):
    return samples * (peak / max(np.max(np.abs(samples)), 1e-9))


def loop_crossfade(samples, fade):
    """A clip whose end runs into its start: the last `fade` samples are faded under the first ones."""
    body = samples[:-fade].copy()
    ramp = np.linspace(0.0, 1.0, fade)
    body[:fade] = body[:fade] * ramp + samples[-fade:] * (1.0 - ramp)
    return body


def lowpass(samples, cutoff, rate, order=2):
    sos = signal.butter(order, cutoff, "lowpass", fs=rate, output="sos")
    return signal.sosfilt(sos, samples)


def bandpass(samples, low, high, rate, order=2):
    sos = signal.butter(order, [low, high], "bandpass", fs=rate, output="sos")
    return signal.sosfilt(sos, samples)


def surf(rng):
    """Two waves in 12 s: each swells, breaks (a burst of brighter noise) and draws back hissing over the sand."""
    seconds, fade = 14.0, 2.0
    count = int(seconds * CLIP_RATE)
    time = np.arange(count) / CLIP_RATE
    noise = rng.standard_normal(count)
    body = lowpass(noise, 700, CLIP_RATE, 3)
    crash = bandpass(noise, 900, 5000, CLIP_RATE)
    hiss = bandpass(rng.standard_normal(count), 3000, 9000, CLIP_RATE)
    envelope = np.zeros(count)
    breaks = np.zeros(count)
    drawback = np.zeros(count)
    for start in (0.4, 6.4, 12.4):
        local = time - start
        swell = np.where(local > 0, np.exp(-((local - 1.6) / 1.1) ** 2), 0)
        burst = np.where(local > 1.5, np.exp(-(local - 1.5) / 0.6), 0) * (local < 5.5)
        back = np.where(local > 2.6, np.exp(-((local - 3.8) / 1.0) ** 2), 0)
        envelope += swell
        breaks += burst
        drawback += back
    mixed = 0.18 * body + 0.55 * body * envelope + 0.35 * crash * breaks + 0.12 * hiss * drawback
    clip = loop_crossfade(mixed, int(fade * CLIP_RATE))
    return normalise(clip, 0.7)


def moon_hum(rng):
    """A low hum (55 Hz and its harmonics) beating at 0.5 Hz against a slightly sharper twin, over a faint breath of
    filtered air. Every partial completes whole cycles in 6 s, so the loop has no seam."""
    seconds = 6.0
    count = int(seconds * CLIP_RATE)
    time = np.arange(count) / CLIP_RATE
    hum = np.zeros(count)
    for frequency, level in ((55.0, 1.0), (55.5, 0.8), (110.0, 0.45), (165.0, 0.22), (220.5, 0.1), (330.0, 0.05)):
        hum += level * np.sin(2 * np.pi * frequency * time)
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * time / seconds)
    fade = CLIP_RATE // 2
    air = loop_crossfade(lowpass(rng.standard_normal(count + fade + 4096), 300, CLIP_RATE)[4096:], fade)
    clip = hum * swell + 0.6 * air
    return normalise(clip, 0.6)


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((names[pitch] + 12 * (octave + 1) - 69) / 12)


def adsr(count, rate, attack, release):
    envelope = np.ones(count)
    attack_count, release_count = int(attack * rate), int(release * rate)
    envelope[:attack_count] = np.linspace(0, 1, attack_count)
    envelope[count - release_count:] *= np.linspace(1, 0, release_count)
    return envelope


def moonrise(rng):
    """The isle's track: 8 bars of 8 s (Dm - Bb - Gm - A twice), then a 6 s tail."""
    bar, bars, tail = 8.0, 8, 6.0
    count = int((bar * bars + tail) * MUSIC_RATE)
    time = np.arange(count) / MUSIC_RATE
    left, right = np.zeros(count), np.zeros(count)

    # The drone: D2 and A2, gently detuned left and right.
    drone_l = np.sin(2 * np.pi * note("D2") * time) + 0.5 * np.sin(2 * np.pi * note("A2") * 1.001 * time)
    drone_r = np.sin(2 * np.pi * note("D2") * 1.002 * time) + 0.5 * np.sin(2 * np.pi * note("A2") * time)
    fade = np.clip(time / 4.0, 0, 1) * np.clip((count / MUSIC_RATE - time) / 6.0, 0, 1)
    left += 0.06 * drone_l * fade
    right += 0.06 * drone_r * fade

    # The pad: each chord a swell of soft saws, low-passed.
    chords = [("D3", "F3", "A3", "D4"), ("Bb2", "F3", "Bb3", "D4"), ("G2", "D3", "G3", "Bb3"), ("A2", "E3", "A3", "C#4")]
    for index in range(bars):
        start = int(index * bar * MUSIC_RATE)
        length = int((bar + 1.5) * MUSIC_RATE)
        length = min(length, count - start)
        local = np.arange(length) / MUSIC_RATE
        chord = np.zeros(length)
        for pitch in chords[index % 4]:
            frequency = note(pitch)
            for detune in (0.997, 1.003):
                chord += signal.sawtooth(2 * np.pi * frequency * detune * local)
        chord = lowpass(chord, 900, MUSIC_RATE) * adsr(length, MUSIC_RATE, 2.5, 2.0)
        left[start:start + length] += 0.05 * chord
        right[start:start + length] += 0.05 * np.roll(chord, 300)

    # The melody: a bell (two-operator FM) on the D minor pentatonic, one or two notes a bar, from the third bar.
    scale = ["D4", "F4", "G4", "A4", "C5", "D5", "F5"]
    phrase = [(2, 0.0, "A4"), (2, 4.0, "G4"), (3, 0.0, "F4"), (3, 2.0, "D4"), (4, 0.0, "D5"), (4, 3.0, "C5"),
              (4, 5.0, "A4"), (5, 0.0, "F5"), (5, 4.0, "D5"), (6, 0.0, "C5"), (6, 2.0, "A4"), (6, 4.0, "G4"),
              (7, 0.0, "A4"), (7, 3.0, "D4")]
    assert all(pitch in scale for _, _, pitch in phrase)
    for bar_index, offset, pitch in phrase:
        start = int((bar_index * bar + offset + rng.uniform(-0.03, 0.03)) * MUSIC_RATE)
        length = min(int(4.5 * MUSIC_RATE), count - start)
        local = np.arange(length) / MUSIC_RATE
        frequency = note(pitch)
        modulator = 2.4 * np.exp(-local * 2.5) * np.sin(2 * np.pi * frequency * 3.5 * local)
        bell = np.sin(2 * np.pi * frequency * local + modulator) * np.exp(-local * 1.1)
        bell *= adsr(length, MUSIC_RATE, 0.005, 0.3)
        pan = rng.uniform(0.3, 0.7)
        left[start:start + length] += 0.32 * bell * (1 - pan)
        right[start:start + length] += 0.32 * bell * pan

    # A hall: convolution with two decaying noise tails (different per side, for width).
    reverb_count = int(3.5 * MUSIC_RATE)
    decay = np.exp(-np.arange(reverb_count) / MUSIC_RATE * 2.2)
    for channel in (left, right):
        impulse = lowpass(rng.standard_normal(reverb_count), 4000, MUSIC_RATE) * decay
        impulse /= np.sqrt(np.sum(impulse ** 2))
        wet = signal.fftconvolve(channel, impulse)[:count]
        channel[:] = 0.7 * channel + 0.45 * wet

    stereo = np.stack([left, right], axis=1)
    return normalise(stereo, 0.89)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mod", type=Path, default=Path(__file__).resolve().parent.parent / "mods/bloodmoon_isle")
    args = parser.parse_args()
    rng = np.random.default_rng(SEED)
    audio = args.mod / "assets" / "audio"
    write_wav(audio / "bloodmoon_isle_surf.wav", surf(rng), CLIP_RATE)
    write_wav(audio / "bloodmoon_isle_moon_hum.wav", moon_hum(rng), CLIP_RATE)
    music = args.mod / "assets" / "music" / "bloodmoon_isle_moonrise.mp3"
    music.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bloodmoon-music-") as scratch:
        source = Path(scratch) / "moonrise.wav"
        write_wav(source, moonrise(rng).reshape(-1), MUSIC_RATE, channels=2)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source), "-c:a", "libmp3lame",
                        "-b:a", "128k", "-ar", str(MUSIC_RATE), "-map_metadata", "-1", "-id3v2_version", "0",
                        "-write_xing", "1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(music)], check=True)
    for path in (audio / "bloodmoon_isle_surf.wav", audio / "bloodmoon_isle_moon_hum.wav", music):
        path.chmod(0o644)
        print(f"wrote {path} ({path.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    main()
