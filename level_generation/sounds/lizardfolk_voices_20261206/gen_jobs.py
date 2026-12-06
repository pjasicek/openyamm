#!/usr/bin/env python3
"""Write jobs.yml for the Lizardfolk voices from script.py (and the saved voices in picks.yml).

    python3 level_generation/sounds/lizardfolk_voices_20261206/gen_jobs.py

The four voice designs are always written. A voice's lines (a tts job of the takes and a derived job, the installed
clip) are written once its design has a saved voice (`create-voice`, picks.yml `voice_id`).
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import script  # noqa: E402

# Light treatment: the designed voice carries the character; the men a slightly larger throat.
TREATMENT = {
    'male': {'shift': {'pitch': 0, 'formant': -1}, 'highpass_hz': 80},
    'female': {'highpass_hz': 100},
}

# Lines the two Whisper models misread as other words (not a tag, homophone or spelling), retaken while the voice is
# saved; the take both models read is chosen in picks.yml (`choice`).
TAKES = {'lz_lzm2_5033_take': 2, 'lz_lzf1_5030_take': 2, 'lz_lzf2_5016_take': 2, 'lz_lzf2_5025_take': 3,
         'lz_lzf2_5039_take': 3, 'lz_lzf2_5063_take': 2}



def main():
    picks_path = HERE / 'picks.yml'
    picks = yaml.safe_load(picks_path.read_text()) if picks_path.exists() else {}
    picks = picks or {}
    jobs = []

    for voice in script.VOICES:
        jobs.append({
            'id': f"vd_{voice['key']}",
            'group': 'Voices: designs',
            'kind': 'voice_design',
            'title': f"{voice['name']}: the voice design",
            'use': 'Voice Design previews (three); the chosen one is saved as the voice',
            'voice_name': f"OpenYAMM {voice['name']}",
            'model': 'eleven_ttv_v3',
            'variants': 1,
            'text': script.DESIGN_TEXT,
            'prompt': voice['prompt'],
        })

    for voice in script.VOICES:
        voice_id = (picks.get(f"vd_{voice['key']}") or {}).get('voice_id')

        if not voice_id:
            continue

        for slot in sorted(script.LINES):
            sound_type, prompt, grunt = script.line(slot)
            spoken = ' '.join(part for part in prompt.replace(']', '[').split('[')[::2]).strip()
            take_id = f"lz_{voice['key']}_{slot}_take"
            jobs.append({
                'id': take_id,
                'group': f"{voice['name']}: takes",
                'kind': 'tts',
                'use': f'{sound_type} (slot {slot}), untreated',
                'line': spoken,
                'voice_id': voice_id,
                'model': 'eleven_v3',
                'formats': ['wav_48000', 'mp3_44100_192'],
                'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8},
                'variants': TAKES.get(take_id, 1),
                'prompt': prompt,
            })
            derived = {
                'id': f"lz_{voice['key']}_{slot}",
                'group': f"{voice['name']}: lines",
                'kind': 'derived',
                'each': True,
                'from': [take_id],
                'use': f"{sound_type} (slot {slot}): sound {script.sound_id(voice, slot)}",
                'line': spoken,
                'loudness_db': -10,
            }
            derived.update(TREATMENT[voice['sex']])
            if grunt:
                derived['grunt'] = True
            jobs.append(derived)

    document = {
        'schema': 'openyamm.elevenlabs.jobs.v1',
        'budget': 8000,
        'defaults': {'variants': 1, 'formats': ['wav_48000', 'mp3_44100_192']},
        'jobs': jobs,
    }
    header = '# Written by gen_jobs.py from script.py; edit those.\n'
    (HERE / 'jobs.yml').write_text(header + yaml.safe_dump(document, sort_keys=False, allow_unicode=True, width=120))
    print(f'{len(jobs)} jobs')


if __name__ == '__main__':
    main()
