"""Several scripts one after another in one Blender (one queue slot): seq.py script.py args + script.py args + ...  A failure is reported, the rest goes on."""
import sys, time, traceback
from pathlib import Path
A = sys.argv[sys.argv.index('--') + 1:]; jobs = [[]]
for x in A: jobs.append([]) if x == '+' else jobs[-1].append(x)
bad = 0; H = Path(__file__).resolve().parent
for j in jobs:
    t = time.time(); sys.argv = ['blender', '--', *j[1:]]; f = str(H / j[0])
    try: exec(compile(open(f).read(), f, 'exec'), {'__file__': f, '__name__': '__main__'})
    except Exception: traceback.print_exc(file=sys.stdout); bad = 1
    print(f'-- {" ".join(j)[:90]}: {time.time() - t:.0f} s', flush=True)
sys.exit(bad)
