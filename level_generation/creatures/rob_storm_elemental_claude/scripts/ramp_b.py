"""Fit B's pale Tempest ramps to A's paint. Run before t2r_b1_build.sh with paints "a c" and skins a a c."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

project = Path(__file__).resolve().parents[1]
textures = project / "textures"
sys.path.insert(0, str(project.parent / "claude_shared"))
import region_variants as rv

subprocess.run([sys.executable, project.parent / "rise_of_baa/scripts/l6_regions.py",
                "storm_elemental", "a"], check=True)
cfg = json.loads((textures / "rob_a_ramps.json").read_text())
cfg["tier"] = "b"
img = rv.load_srgb(textures / "rob_a_raw_graded.png")
mask = Image.open(textures / "rob_a_region_mask.png")
lum = rv.luminance(img)
for channel, (ramp, mid) in enumerate(zip(cfg["ramps"], [[128, 216, 222], [98, 210, 218]])):
    # Anchor the middle tones to the T palette at the median painted luminance of each region.
    median = np.median(lum[np.asarray(mask.getchannel(channel).resize((2048, 2048), Image.Resampling.BILINEAR)) > 127])
    low, high = ramp["range"]
    assert low < median < high, (channel, low, median, high)
    mids = rv.srgb_to_linear(np.array(mid) / 255)
    white = rv.srgb_to_linear(np.array([228, 255, 255]) / 255)
    stops = np.linspace(low, high, len(ramp["colors"]))
    colors = np.array([np.interp(stops, [0, median, high], [0, m, w]) for m, w in zip(mids, white)])
    ramp["colors"] = colors.T.round(6).tolist()
    print("B", channel, "luminance", low, median, high)
del cfg["report"]
(textures / "rob_b_ramps.json").write_text(json.dumps(cfg, indent=1, allow_nan=False) + "\n")
