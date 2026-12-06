"""Reject any action whose worst frame exceeds the native batch region allowance, including death."""
import json,sys
report=json.load(open(sys.argv[1]))['clips']
fly=report['Fly']['deform']
for name,role in report.items():
    excess={k:round(score['bad_pct']-fly[k]['bad_pct'],1) for k,score in role['deform'].items()}
    print(name,excess,flush=True)
    assert max(excess.values())<=12,(name,excess)
