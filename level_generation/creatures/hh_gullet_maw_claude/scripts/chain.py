"""Run several project Blender scripts in one Blender process (one heavy slot), each with its own arguments.
Args: <script.py> [args...] ::: <script.py> [args...] ..."""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
jobs, cur = [], []
for a in argv + [':::']:
    if a == ':::':
        if cur:
            jobs.append(cur)
        cur = []
    else:
        cur.append(a)
for script, *args in jobs:
    print('OUT chain step', script, args, flush=True)
    sys.argv = [sys.argv[0], '--'] + args
    path = os.path.join(here, script)
    exec(compile(open(path).read(), path, 'exec'), {'__name__': '__main__', '__file__': path})
