"""rob_cerberus review viewer (review/viewer/) from export/rob_cerberus.glb with the Rise of Baa family viewer builder
(rise_of_baa/scripts/rob_review_viewer.py: one GLB per skin, ramps baked by the engine rule), given this family's row
in memory: viewer/families.json (the composite page's data) is left to the orchestrator.
Usage: viewer_cerb.py [--candidate]   (default: the installed engine copy; --candidate: export/rob_cerberus.glb)"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
import rob_review_viewer as RRV  # noqa: E402

row = {
    'id': 'cerberus', 'name': 'Hell Hound and Cerberus', 'dir': 'rob_cerberus_claude', 'stem': 'rob_cerberus',
    'base': 'worlds/hesper/models/hh_cerberus.glb (Hesper cerberus; the retextured copy is the engine install)',
    'installed': '--candidate' not in sys.argv, 'default_clip': 'Standing',  # installed 2026-12-11
    'tiers': [{'skin': 'rob_cerberus_a', 'label': 'Hell Hound / Cerberus (682-684), R retexture'}],
}
RRV.build(row)
print('VIEWER', HERE / 'review' / 'viewer')
