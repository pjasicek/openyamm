#!/usr/bin/env python3
"""Lane KX: the installed charge is take v1 (a sustained low hum, the only take that holds to the blast) with a swell:
its level rises 12 dB over the charge so it reads as building (the takes asked for a rise did not rise). Run after
`tools/run_elevenlabs.sh process level_generation/sounds/hh_kx/jobs.yml`; it rewrites out/hh_detonate_charge/hh_detonate_charge.wav."""
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
source = HERE / 'out/hh_detonate_charge/v1.wav'
target = HERE / 'out/hh_detonate_charge/hh_detonate_charge.wav'
with wave.open(str(source)) as w:
    params = w.getparams()
    samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
rate = params.framerate * params.nchannels
t = np.arange(len(samples)) / rate
gain_db = np.interp(t, [0.0, 2.7], [-12.0, 0.0])
out = samples * 10 ** (gain_db / 20)
peak = np.max(np.abs(out))
out *= (32767 * 10 ** (-1 / 20)) / max(peak, 1.0)     # peak at -1 dBFS, as the tool's limiter holds it
with wave.open(str(target), 'wb') as w:
    w.setparams(params)
    w.writeframes(out.astype(np.int16).tobytes())
print('wrote', target)
