"""Set a top-level key of creature_3d_progress.json from a JSON value (run under creature_workspace.py run)."""
import json, sys, pathlib
p = pathlib.Path(sys.argv[1]); key = sys.argv[2]; val = json.loads(pathlib.Path(sys.argv[3]).read_text()) if sys.argv[3].endswith('.json') else json.loads(sys.argv[3])
d = json.loads(p.read_text()); d[key] = val; p.write_text(json.dumps(d, indent=2) + "\n")
print("set", key)
