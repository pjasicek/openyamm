"""Print a Rise of Baa native set's info.json without its per-frame list (frame counts only)."""
import json
import sys

for path in sys.argv[1:]:
    with open(path) as f:
        info = json.load(f)
    frames = info.pop("frames", {})
    print(path)
    print(json.dumps(info, indent=1))
    print("frame counts:", {k: len(v) for k, v in frames.items()})
