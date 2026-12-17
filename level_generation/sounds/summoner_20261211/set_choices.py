"""Writes the picks made against the automatic score (choice: and listening: in picks.yml; both survive `process`),
from the spectrogram sheet review/spectra.png. Rerun `tools/run_elevenlabs.sh process` after it.

python3 -I level_generation/sounds/summoner_20261211/set_choices.py
"""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CHOICES = {
    "summon_empower_cast": ("v2.wav", "v1 is one bare thump and v3 two; v2 is the full rising surge the spell wants"),
    "summon_swap_cast": ("v1.wav", "v3 is a 0.4 s burst; v1 has the crossing whoosh and a short tail"),
    "feeding_frenzy": ("v1.wav", "v2 and v3 are seven bare heartbeat thumps; v1 has the snarl over the surge"),
}


def main():
    path = HERE / "picks.yml"
    picks = yaml.safe_load(path.read_text())
    lines = path.read_text().split("\n")
    for job, (choice, note) in CHOICES.items():
        if job not in picks:
            raise SystemExit(f"unknown job {job}")
        start = lines.index(f"{job}:")
        # Drop an earlier choice or note of this job, then put ours under the job's line.
        end = start + 1
        while end < len(lines) and (lines[end].startswith("  ") or not lines[end]):
            end += 1
        block = [line for line in lines[start + 1:end]
                 if not line.startswith("  choice:") and not line.startswith("  listening:")]
        lines[start + 1:end] = [f"  choice: {choice}", f"  listening: '{note}'"] + block
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text("\n".join(lines))
    temporary.replace(path)
    print("choices written")


if __name__ == "__main__":
    main()
