"""the 14 directions of the hole tests (0 = front, 2 = his left, 4 = back; 8 to 10 from above, 11 to 13 from below) and the distance of the rays"""
import numpy as np
ST = .009
D = [np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]) for e, n in ((0, 8), (.7, 3), (-.7, 3)) for a in np.arange(n) * 2 * np.pi / n]
