#!/usr/bin/env python3
"""Lane L1 batch 4: one line per generated sound job of rise_of_baa/audio/picks.yml: the picked variant's metrics and
the scores of all variants (to read before accepting the automatic picks).

    l1_sound_picks.py
"""
import yaml

P = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audio/picks.yml"
d = yaml.safe_load(open(P))
for job, v in d.items():
    vs = v.get("variants") or []
    if len(vs) < 2:
        continue
    pick = next((x for x in vs if x["file"] == v["picked"]), vs[0])
    scores = " ".join(f"{x['file'][:-4]}={x.get('score', 0):.0f}" for x in vs)
    print(f"{job:26s} {v['picked']:7s} {pick['seconds']:.2f}s punch {pick.get('punch_db', 0):6.1f} "
          f"boost {pick.get('boost_db', 0):4.1f} lim {pick.get('limited_db', 0):4.1f} low {pick.get('low_share', 0):.2f} "
          f"hits {pick.get('hits')} c {pick.get('centroid_hz')} sil {pick.get('silence')} | {scores}")
