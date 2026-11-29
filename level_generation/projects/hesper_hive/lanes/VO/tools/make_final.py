#!/usr/bin/env python3
"""Lane VO: write lanes/VO/FINAL_SCRIPT.md from tools/script.py and the picked takes
(level_generation/sounds/hh_vo/out/takes.json, written by pick.py)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
REPO = LANE.parents[4]
sys.path.insert(0, str(HERE))
import script  # noqa: E402

takes = json.loads((REPO / 'level_generation/sounds/hh_vo/out/takes.json').read_text())


def cell(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')


rows = []
for line in script.LINES:
    clip = line.get('clip')
    if line.get('cut'):
        voiced, clip_cell, length = 'cut', '-', ''
    elif clip:
        picked = takes.get(clip, {})
        seconds = next((t['seconds'] for t in picked.get('takes', []) if t['file'] == picked.get('choice')), '')
        voiced, clip_cell, length = 'yes', f"`{clip}` ({line['id']}), take {picked.get('choice', '?')}", f'{seconds} s'
    else:
        voiced, clip_cell, length = 'no (text)', '-', ''
    rows.append(f"| {cell(line['trigger'])} | {cell(line['text'])} | {voiced} | {clip_cell} | {length} | "
                f"{cell(line.get('note', ''))} |")

voiced = script.voiced()
text = f"""# The Lantern's final script (lane VO, 2026-11-28)

The line for every trigger, as agreed by the three writers: round 2's `agreed` lines (`tally.json`), round 3's lines
with two or three votes (`tally3.json`; `counter.pod_half` cut 3/3), and for the one three-way split,
`directive.matriarch`, the orchestrator's choice ("I did not expect to say that"). Where round 2 and round 3 both
had a trigger (`arrival.return_cleansed`), round 3's 3/3 line holds. The writers' set notes are applied: the text on
screen is exactly the spoken words (the TTS job spells the Ward numerals out; implant names and the relay's stat are
their own line after the spoken one), no line counts wards, Lord Xith's death is in the court line, each dungeon's
line plays after the map's own arrival text, and the Swollen is in D07.

{len(voiced)} voiced lines. Voice: ElevenLabs River (`SAz9YHcvj6GT2YYXdXww`), `eleven_multilingual_v2`, stability
0.85, similarity 0.8; three takes each; each take treated with the 78 Hz ring modulation (mix 0.13) and the 170-6600 Hz
band (`level_generation/sounds/hh_vo/`: `gen_jobs.py`, `jobs.yml`, `pick.py`, `picks.yml`, `install.yml`). Delivery
notes are applied through the words' punctuation, `<break>` pauses in the TTS text where a note asks for a beat
(`tools/script.py` `prompt`), and the pick: of the takes Whisper reads right and that fit 7 s, the driest (the least
pitch movement) among the unhurried ones.

Source of the texts in the game: `world/source/directives.yml` (Directives, kills, `lantern.voice`, `lantern.enter`,
the Web of Worlds greeting); `build_world.py` refuses a text that differs from what its clip says.

| Trigger | Final text | Voiced | Clip (sound id), take | Length | Delivery note |
| --- | --- | --- | --- | --- | --- |
""" + '\n'.join(rows) + '\n'
PRODUCTION = (LANE / 'PRODUCTION.txt').read_text() if (LANE / 'PRODUCTION.txt').exists() else ''
if PRODUCTION:
    text += '\n' + PRODUCTION
(LANE / 'FINAL_SCRIPT.md').write_text(text)
print(f'{len(rows)} rows, {len(voiced)} voiced')
