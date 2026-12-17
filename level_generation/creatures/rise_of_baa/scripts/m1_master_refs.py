#!/usr/bin/env python3
"""Lane M1 (T2R, 2026-12-12): list which master images each Meshy job of a base project used, so the masters that
made the installed mesh (Smart Topology image_url) and its paint (retexture multiview_image_urls) can be told apart.

    python3 m1_master_refs.py <project dir> [<project dir> ...]
"""
import hashlib
import json
import sys
from pathlib import Path


def short(p: Path) -> str:
    if not p.exists():
        return "missing"
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def walk(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("image_url", "multiview_image_urls", "image_urls", "model_url") and v:
                out.append((k, v))
            else:
                walk(v, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, out)


for arg in sys.argv[1:]:
    proj = Path(arg)
    prog = proj / "creature_3d_progress.json"
    print(f"== {proj.name}")
    if not prog.exists():
        print("   no creature_3d_progress.json")
        continue
    data = json.loads(prog.read_text())
    jobs = data.get("meshy", {}).get("jobs", data.get("jobs", {}))
    items = jobs.items() if isinstance(jobs, dict) else enumerate(jobs)
    for name, job in items:
        if not isinstance(job, dict):
            continue
        req = job.get("request", {})
        refs = []
        walk(req, refs)
        kind = job.get("kind", "?")
        status = job.get("status", "?")
        when = job.get("submitted_at", "")[:16]
        line = []
        recorded = {i.get("path"): i.get("sha256", "")[:8] for i in job.get("inputs", []) if isinstance(i, dict)}
        for k, v in refs:
            vals = v if isinstance(v, list) else [v]
            for x in vals:
                if isinstance(x, str) and x.startswith("@file:"):
                    rel = x[6:]
                    now = short(proj / rel)
                    rec = recorded.get(rel, "")
                    flag = "" if not rec or rec == now else f" CHANGED(sent {rec})"
                    line.append(f"{rel}[{now}]{flag}")
        print(f"   {name} {kind} {status} {when}: {' '.join(line)}")
