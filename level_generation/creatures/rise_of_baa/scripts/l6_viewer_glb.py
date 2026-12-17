#!/usr/bin/env python3
"""Lane L6 grip fixes: a review-viewer-style GLB for the grip gate without baking a tier skin: the body GLB copied as
is, with the held prop merged rigid on its socket joint by rob_review_viewer.attach_prop (the same merge the project
viewer uses, so grip_sheet.py sees the same vertices; only the materials differ).
Usage: l6_viewer_glb.py <body glb> <prop glb> <socket joint> <out glb>"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rob_review_viewer import attach_prop  # noqa: E402

body, prop, joint, out = sys.argv[1:5]
shutil.copyfile(body, out)
attach_prop(Path(out), Path(prop), joint)
print('VIEWER GLB', out)
