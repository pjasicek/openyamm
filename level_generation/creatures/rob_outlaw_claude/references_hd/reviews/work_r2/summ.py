#!/usr/bin/env python3
"""Print a compact summary of metrics_<T>.json (reviewer 2)."""
import json
from pathlib import Path

W = Path(__file__).resolve().parent
for t in "ABC":
    m = json.loads((W / f"metrics_{t}.json").read_text())
    print("== tier", t)
    for v, d in m["views"].items():
        a, h = d["alpha"], d["halo"]
        print(f" {v} iou {d['iou']} size {d['size']} bbox {a['bbox']} baseBbox {d['base_alpha']['bbox']}")
        print(f"   semi {a['semi_px']} semi_far {a['semi_far_px']} far {a['any_alpha_far_px']} border {a['border_alpha_max']}"
              f" comps {a['components']} small {a['small_components']} sec {a['largest_secondary']} holes"
              f" {a['interior_holes_px']} (base holes {d['base_alpha']['interior_holes_px']}) halo {h}")
        for b, s in d["bands"].items():
            print(f"   {b:15s} iou {s['iou']} out {s['out_px_max']}/{s['out_px_p99']} ({s['out_area']})"
                  f" in {s['in_px_max']}/{s['in_px_p99']} ({s['in_area']})")
