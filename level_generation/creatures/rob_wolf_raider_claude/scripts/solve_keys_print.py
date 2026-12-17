"""Print the swing keys and the clip numbers from a rider_clips_solve.py log (AttackMelee line).
Usage: python3 solve_keys_print.py <log>"""
import json
import sys

for line in open(sys.argv[1]):
    if line.startswith('CLIP'):
        d = json.loads(line.split(' ', 2)[2])
        for k in d.get('swing_keys', []):
            print('KEY', k)
        print('LEGS', d.get('legs'))
        print({k: v for k, v in d.items() if k not in ('swing_keys', 'legs', 'gate_rolls_deg')})
    elif 'Error' in line or 'Traceback' in line:
        print(line.rstrip())
