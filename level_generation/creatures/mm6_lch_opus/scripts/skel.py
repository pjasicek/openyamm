"""The lich's joints in the A-pose (metres, facing -Y, x > 0 = his left). Shared by every step."""
import numpy as np
J = {k: np.array(v, float) for k, v in {
    'pelvis': (0, .020, 1.040), 'spine': (0, .022, 1.150), 'spine1': (0, .030, 1.300), 'neck': (0, .038, 1.480), 'head': (0, .012, 1.640),
    'clav': (.030, .010, 1.480), 'shoulder': (.185, .018, 1.478), 'elbow': (.362, .030, 1.224), 'wrist': (.508, -.022, .994), 'palm': (.557, -.048, .905),
    'hip': (.100, .012, .972), 'knee': (.116, -.002, .536), 'ankle': (.126, .026, .090), 'toe': (.134, -.105, .024)}.items()}
SKULL = (np.array([0, .004, 1.688]), 1.07)      # ear-hole height on the midline, scale of the sculpted skull
CROWN_TILT = -6
def m(p): return np.asarray(p, float) * [-1, 1, 1]
