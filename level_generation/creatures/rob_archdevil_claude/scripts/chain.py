"""Run several of this folder's Blender step scripts in one Blender session (one heavy-slot wait instead of many).
Args: -- <script.py> <args...> :: <script.py> <args...> :: ...   (each script opens its own file first)"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index('--') + 1:]
steps, cur = [], []
for x in a:
    if x == '::':
        steps.append(cur); cur = []
    else:
        cur.append(x)
if cur: steps.append(cur)
for st in steps:
    path = os.path.join(here, st[0])
    sys.argv = ['blender', '--'] + st[1:]
    print('CHAIN step', st[0])
    exec(compile(open(path).read(), path, 'exec'), {'__name__': '__main__', '__file__': path})
print('CHAIN done', len(steps))
