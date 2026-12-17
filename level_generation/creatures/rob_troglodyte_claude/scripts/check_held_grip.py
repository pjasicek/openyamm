"""Check the grip up to the drop on frame seven at 30 Hz in both death clips."""

import json
import sys
from pathlib import Path

clips = json.loads(Path(sys.argv[1]).read_text())["clips"]
assert len(clips) == 18 and set(clips) >= {"Death", "Death2", "Dead"}
held = []
for name, clip in clips.items():
    if name == "Dead":
        continue
    for frame in clip["frames"]:
        if name in ("Death", "Death2") and frame["t"] > 7 / 30:
            continue
        assert not frame["fails"] and not frame.get("prop_hidden"), (name, frame)
        held.append(frame["front_cover_pct"])
assert len(held) == 1091
print(f"{len(held)} held grip samples passed. Minimum front cover {min(held)}%.")
