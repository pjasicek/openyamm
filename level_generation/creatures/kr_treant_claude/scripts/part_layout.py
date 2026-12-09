"""UV layout of one rigid part of this body (kr_shared/part_layout.py). Run through
`kr_shared/bl.sh <project> part_layout.py <smart topology glb> <layout> '<rotation 3x3 json or null>' '<options json>'`;
never re-run a layout a paint used."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import part_layout  # noqa: E402

st_glb, layout, rotation, options = sys.argv[sys.argv.index('--') + 1:][:4]
part_layout.main(PROJECT, PROJECT / st_glb, layout, json.loads(rotation), json.loads(options))
