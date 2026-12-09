"""kr_rtveil after `key --floor 40`: the lace came back pink from the magenta (strands (193, 170, 161) against the
board's cream (143, 128, 113) ratios). One channel gain on the colour (alpha kept), solved so the strands' mean has the
reference's r/g and g/b with green unchanged; then the master's tiers are rewritten by kr_tex's save_master."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore/art/tools')
import kr_tex  # noqa: E402

ART = '/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore/art/textures/'
a = np.asarray(Image.open(ART + 'finished/kr_rtveil.png'), float)
ref = np.asarray(Image.open(ART + 'pics/rt_veil.png').convert('RGB'), float).reshape(-1, 3).mean(0)
strands = a[..., 3] > 200
mean = a[..., :3][strands].mean(0)
gain = np.array([ref[0] / ref[1] * mean[1] / mean[0], 1.0, mean[1] / (ref[1] / ref[2]) / mean[2]])
a[..., :3] = np.clip(a[..., :3] * gain, 0, 255)
print('gain', gain.round(3), 'strands before', mean.round(), 'after', a[..., :3][strands].mean(0).round())
kr_tex.save_master('kr_rtveil', np.rint(a).astype(np.uint8))
