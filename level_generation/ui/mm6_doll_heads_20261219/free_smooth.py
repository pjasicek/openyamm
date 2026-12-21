"""Smooth the outline of a free (not yet mask-fitted) doll: conform.py smooth-poses with the free version's body
point, whose body carries extra rows on top (girlb: 24 rows, body y -35 instead of -47).

    python free_smooth.py <character row> <layer dir> <out dir> --body-point X,Y
"""
import sys

import conform

args = sys.argv[1:]
i = args.index('--body-point')
point = tuple(int(v) for v in args[i + 1].split(','))
del args[i:i + 2]
conform.original_points = lambda row: point
conform.smooth_poses(int(args[0]), args[1], args[2])
