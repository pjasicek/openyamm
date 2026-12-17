#!/usr/bin/env bash
# The flail's chain into the body: after build_candidate.sh (and, for the final, after the LOD repair's swap and
# fix_variant_maps), graft the chain and ball (flail_graft.py) and key them per clip (flail_keys.py), then the viewer
# with the handle (base/rob_brute_goblin_flail.glb) as the Sword attachment.
# Usage: scripts/flail_build.sh   (reads and rewrites export/rob_brute_goblin.glb; keeps the chainless body in work/)
set -euo pipefail
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$P"
if python3 -c "import json,struct,sys;f=open('export/rob_brute_goblin.glb','rb');f.read(12);n=struct.unpack('<I',f.read(4))[0];f.read(4);sys.exit(0 if 'Flail_1' in f.read(n).decode() else 1)"; then
    echo "export already has the chain: grafting work/body_chainless.glb again"
else
    cp export/rob_brute_goblin.glb work/body_chainless.glb
fi
python3 scripts/flail_graft.py work/body_chainless.glb work/prop/flail_chain.glb work/prop/flail_chain_tex.png work/flail_grafted.glb | tail -1
python3 scripts/flail_keys.py work/flail_grafted.glb export/rob_brute_goblin.glb review/flail_keys.json | tail -12
PROPS=$(python3 -c "import json;print(' '.join(f'{t}={p}' for t,p in json.load(open('rob.json'))['viewer_props'].items()))")
python3 scripts/viewer_rob.py export/rob_brute_goblin.glb $PROPS | tail -1
sha256sum export/rob_brute_goblin.glb
