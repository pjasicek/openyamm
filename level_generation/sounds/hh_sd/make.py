"""Lane SD: the installed Corrupted Drone attack from the picked take (lanes/SD.md).

hh_drone_zap v1 (the charge crackle 0-0.22 s, the discharge at 0.24-0.32 s, where the drone's bolt leaves the
muzzle at 0.29 s, a glitchy second crackle at 0.40-0.48 s) is cut in its silent gap at 0.80 s with a 15 ms fade: after
the gap the take fires a second, unwanted burst. Run after `tools/run_elevenlabs.sh process jobs.yml`.
"""
from pathlib import Path
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'out/hh_drone_zap/v1.wav'
TARGET = HERE / 'out/hh_drone_attack_final/hh_drone_attack.wav'
CUT_SECONDS = 0.80
FADE_SECONDS = 0.015


def main():
    with wave.open(str(SOURCE)) as source:
        rate = source.getframerate()
        channels = source.getnchannels()
        audio = np.frombuffer(source.readframes(source.getnframes()), dtype=np.int16).reshape(-1, channels)
    audio = audio[:int(CUT_SECONDS * rate)].astype(np.float32)
    fade = int(FADE_SECONDS * rate)
    audio[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    temporary = TARGET.with_suffix('.tmp')
    with wave.open(str(temporary), 'wb') as target:
        target.setnchannels(channels)
        target.setsampwidth(2)
        target.setframerate(rate)
        target.writeframes(np.round(audio).astype(np.int16).tobytes())
    temporary.replace(TARGET)
    print(f'{TARGET.relative_to(HERE)}: {len(audio) / rate:.2f} s from {SOURCE.relative_to(HERE)}')


if __name__ == '__main__':
    main()
