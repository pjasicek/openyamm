"""Joints of the staff lich in the rest pose (metres, facing -Y, x > 0 = his left), measured on the native bitmaps (1 px = 8.558 mm)."""
import numpy as np
PX = 1.703 / 199
J = {k: np.array(v, float) for k, v in {
    'pelvis': (0, .014, .935), 'spine': (0, .016, 1.020), 'spine1': (0, .018, 1.130), 'neck': (0, .026, 1.330), 'head': (0, .016, 1.425),
    'clav': (.030, .012, 1.318), 'shoulder': (.222, .004, 1.258), 'elbow': (.310, .040, 1.056), 'wrist': (.372, -.024, .881), 'palm': (.386, -.062, .795),
    'hip': (.088, .014, .905), 'knee': (.098, -.004, .470), 'ankle': (.103, .024, .078), 'toe': (.108, -.092, .022)}.items()}
SK = np.array([0, 0, 1.470])            # origin of the skull space (ear height)
SKN = (60, 10)                          # columns and rows of the game mesh of the skirt
CRES = 23.0                             # turn of the staff head about the shaft in staff space (degrees), so that in the stand the crescents show their full width
STAFF = np.array([.4665, -.2413])       # where the shaft stands in the native standing pose
