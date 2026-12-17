"""Reviewer 3: list band misfits (p95 >= threshold px) from every *_fit.json under the given work dirs."""
import glob
import json
import sys

threshold = float(sys.argv[1])
for work in sys.argv[2:]:
    for path in sorted(glob.glob(f'{work}/*_fit.json')):
        rep = json.load(open(path))
        tag = path.split('/references_hd/')[0].split('/')[-1] + ' ' + path.split('/')[-1][:-9]
        for view, info in rep.items():
            for band, b in info.get('bands', {}).items():
                if b['extra_p95'] >= threshold or b['missing_p95'] >= threshold:
                    print(f"{tag:40s} {view:22s} {band:12s} extra {b['extra_px']:6d} p95 {b['extra_p95']:5.1f} "
                          f"max {b['extra_max']:5.1f} | missing {b['missing_px']:6d} p95 {b['missing_p95']:5.1f} "
                          f"max {b['missing_max']:5.1f}")
