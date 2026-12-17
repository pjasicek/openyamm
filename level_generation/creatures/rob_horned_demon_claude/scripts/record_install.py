"""Record the engine install in creature_3d_progress.json (temp file + rename)."""
import json
import os
from pathlib import Path
p = Path(__file__).resolve().parents[1] / 'creature_3d_progress.json'
d = json.loads(p.read_text())
d['install'] = {
    'installed_at': '2026-12-10',
    'approved_by': 'user via the Rise of Baa coordinator (r10)',
    'source': 'assets_source/engine/models/rob_horned_demon.glb',
    'source_sha256': '4f6c664341aa721cc82ffe24fb39566e9e60a197f52d96a85d59f97709279452',
    'runtime': 'assets_dev/engine/models/rob_horned_demon.glb',
    'runtime_sha256': 'c70ce2b86406183e43a5b3ddd876b6298fe616bfb6a3686e99b904720fdbbd01',
    'winding_inverted': 0,
    'validate_all_worlds': '1378 descriptors on 416 models, 0 refused',
    'binding_draft': 'level_generation/creatures/rise_of_baa/bindings_draft.yml (L3 horned_demon)',
    'recorded_by': 'rob_L3',
}
tmp = p.with_suffix('.json.tmp')
tmp.write_text(json.dumps(d, indent=1) + '\n')
os.replace(tmp, p)
print('RECORDED', p)
