#!/usr/bin/env python3
"""Floor audit (claude_shared/floor/floor_audit.audit) of a GLB with the creature project's binding block
(../xeen_beholderbat_claude/integration/actors.yml). Copy of the project's floor_check.py with the GLB as an argument.
Usage: floor_check.py <glb>"""
import sys, json
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared' / 'floor'))
import floor_audit as F  # noqa: E402
actors = yaml.safe_load((ROOT.parent / 'xeen_beholderbat_claude' / 'integration/actors.yml').read_text())['actors']
for a in actors:
    a['model'] = str(Path(sys.argv[1]).resolve())
print(json.dumps(F.audit('xeen', None, 2.5, 0.01, actors), indent=1))
