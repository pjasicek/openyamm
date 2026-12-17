"""Record the engine install of rob_spider and rob_spider_widow in creature_3d_progress.json (temp file + rename).
Usage: record_install.py "<validation summary>" """
import json
import os
import sys
from pathlib import Path

p = Path(__file__).resolve().parents[2] / 'creature_3d_progress.json'
d = json.loads(p.read_text())
d['install'] = {
    'installed_at': '2026-12-11',
    'approved_by': 'user via the Rise of Baa coordinator (r5, tier C hair darkened)',
    'models': {
        'rob_spider': {
            'source': 'assets_source/engine/models/rob_spider.glb',
            'source_sha256': '25846757f8620354e7325380f57f313956c3fb230c58d2882b99991ab0ab6ae1',
            'runtime': 'assets_dev/engine/models/rob_spider.glb',
            'runtime_sha256': '37b3fccf54cdae387f1ef5f6a6863970325a9db7a329935dff0951377677d811',
            'skins': ['spider_a'],
        },
        'rob_spider_widow': {
            'source': 'assets_source/engine/models/rob_spider_widow.glb',
            'source_sha256': '200be1dd569c1abd80a3518c0d8e16c2dd99dc0ff90fb15c1116f3c4b64f71d7',
            'runtime': 'assets_dev/engine/models/rob_spider_widow.glb',
            'runtime_sha256': '621affc53c4496ee9477e6a781b3c96909a7d560be5d7db065e237d1b6fd9b0b',
            'skins': ['spider_b', 'spider_c'],
        },
    },
    'winding_inverted': 0,
    'validate_all_worlds': sys.argv[1],
    'binding_draft': 'level_generation/creatures/rise_of_baa/bindings_draft.yml (L3 spider)',
    'composite_row': 'spider (rob_spider_claude/work/row.json)',
    'recorded_by': 'rob_L3',
}
tmp = p.with_suffix('.json.tmp')
tmp.write_text(json.dumps(d, indent=1) + '\n')
os.replace(tmp, p)
print('RECORDED', p)
