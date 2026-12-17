# Archpriest copy of rob_winged_priest_claude/scripts/ladder_step.py
"""Print the accepted step of a lod_repair_claude repair.py result.json; exit 1 when no step was accepted."""
import json, sys

r = json.load(open(sys.argv[1]))
if not r.get('accepted'):
    sys.exit(f'no accepted LOD step: {r.get("chosen")}')
print(r['chosen'])
