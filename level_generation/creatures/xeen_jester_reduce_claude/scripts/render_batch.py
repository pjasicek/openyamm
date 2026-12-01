"""Several review_render.py runs in one Blender process (one heavy-slot wait): a JSON list of jobs
[{"argv": [<body glb>, <out prefix>, <skin>, <hood>, clip:frames...], "env": {"VIEWS": ..., "RES": ...}}, ...];
each job starts from an empty scene (review_render.py resets the factory settings). Args: -- <jobs.json>"""
import json, os, sys
jobs = json.load(open(sys.argv[sys.argv.index('--') + 1]))
script = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('RENDER_SCRIPT', 'review_render.py'))
code = compile(open(script).read(), script, 'exec')
for job in jobs:
    os.environ.update(job.get('env', {}))
    sys.argv = ['blender', '--'] + job['argv']
    exec(code, {'__name__': '__main__', '__file__': script})
print('BATCH', len(jobs))
