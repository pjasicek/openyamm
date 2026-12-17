#!/usr/bin/env python3
"""One line per family and tier of a corpse_check.py --json report (or two, before -> after):

    corpse_check_table.py <report.json> [<after.json>] [--family f ...]
Columns: torso/pelvis/lower-leg lowest, Death-end -> Dead jump, held props (lowest/highest/axis elevation), worn
props (gap), hollow (largest Dead - Standing back-face share), failure count."""
import json
import sys


def row(r):
    if 'error' in r:
        return r['error']
    legs = r.get('lower_leg_low') or {}
    held = ' '.join(f"{p['model'].replace('rob_', '')}:{p['low']}/{p['high']}/{p['axis_elev_deg']}d"
                    for p in r.get('props', []) if p.get('held') and 'low' in p)
    worn = ' '.join(f"{p['model'].replace('rob_', '')}:gap{p['gap_to_body']}"
                    for p in r.get('props', []) if not p.get('held') and 'low' in p)
    hv = r.get('hollow_pct') or {}
    hol = max((v['dead'] - v.get('standing', v['dead']) for v in hv.values()), default=0.0)
    return (f"torso {r['torso_low']} pelvis {r['pelvis_low']} legs {min(legs.values()) if legs else '-'} "
            f"rest {r['rests_on']} | death low {r['death_body_low']} | pop {r['pop_death_dead']}/{r['pop_in_dead']} | "
            f"held {held or '-'} | worn {worn or '-'} | hollow +{hol:.1f} | fails {len(r['fails'])}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    fams = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--family']
    args = [a for a in args if a not in fams]
    reps = [json.loads(open(a).read()) for a in args]
    for fam, tiers in reps[0].items():
        if fams and fam not in fams:
            continue
        for k, r in enumerate(tiers):
            print(f"{fam:16s} {str(r.get('skin') or r['descriptor'])[-22:]:22s} {row(r)}")
            if len(reps) > 1 and fam in reps[1] and k < len(reps[1][fam]):
                print(f"{'':16s} {'-> after':22s} {row(reps[1][fam][k])}")
            for f in r.get('fails', []):
                print(f"{'':20s}- {f}")


if __name__ == '__main__':
    main()
