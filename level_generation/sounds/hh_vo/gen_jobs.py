"""Write jobs.yml for lane VO (the Lantern's voice, level_generation/projects/hesper_hive/lanes/VO). The lines come
from lanes/VO/tools/script.py; edit there, then run: python3 gen_jobs.py.

Each line is two jobs: `<clip>_take`, three TTS takes with the Lantern's voice (River, SAz9YHcvj6GT2YYXdXww,
eleven_multilingual_v2, stability 0.85, similarity 0.8, as lanes AU and V-AU), and `<clip>`, the installed clip: each
take treated with the 78 Hz ring modulation (mix 0.13) and the 170-6600 Hz band. The tool applies `ring` only on a
derived job, so the earlier Lantern clips (hh_slice1, hh_map2), whose tts jobs named it, never had it; every Lantern
clip is remade here with it.
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'projects/hesper_hive/lanes/VO/tools'))
import script  # noqa: E402

VOICE = {'voice_id': 'SAz9YHcvj6GT2YYXdXww', 'model': 'eleven_multilingual_v2',
         'voice_settings': {'stability': 0.85, 'similarity_boost': 0.8}}
TREATMENT = {'ring': {'hz': 78, 'mix': 0.13}, 'highpass_hz': 170, 'lowpass_hz': 6600}

jobs = []
for line in script.voiced():
    name = line['clip']
    jobs.append({'id': name + '_take', 'kind': 'tts', 'group': 'Lantern takes', 'prompt': script.tts_text(line),
                 'line': line['text'], 'variants': 3, **VOICE})
    jobs.append({'id': name, 'kind': 'derived', 'each': True, 'from': [name + '_take'], 'group': 'Lantern voice',
                 'line': line['text'], 'sound_id': line['id'], 'title': line['trigger'], **TREATMENT})

document = {'schema': 'openyamm.elevenlabs.jobs.v1', 'budget': 30000, 'defaults': {'variants': 1,
            'formats': ['mp3_44100_192', 'mp3_44100_128']}, 'jobs': jobs}
(HERE / 'jobs.yml').write_text('# Written by gen_jobs.py (lane VO); edit lanes/VO/tools/script.py.\n'
                               + yaml.safe_dump(document, sort_keys=False, width=120, allow_unicode=True))
print(f'{len(jobs) // 2} lines, {len(jobs)} jobs')
