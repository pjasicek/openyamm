"""V-P: run one stage script for several props in ONE Blender process (MAP2_PLAN.md "Two slots per lane").
Each job is the script's own argument list; jobs are separated by '::'. A failing job is reported and the batch goes on.
Usage: blender -b --factory-startup --python batch.py -- <script.py> <args...> [:: <args...>]..."""
import runpy
import sys
import traceback

args = sys.argv[sys.argv.index('--') + 1:]
script, rest = args[0], args[1:]
jobs, job = [], []
for a in rest + ['::']:
    if a == '::':
        if job:
            jobs.append(job)
        job = []
    else:
        job.append(a)
failed = 0
for job in jobs:
    sys.argv = ['blender', '--', *job]
    try:
        runpy.run_path(script, run_name='__main__')
        status = 'OK'
    except SystemExit as exc:
        status = 'OK' if exc.code in (0, None) else f'EXIT {exc.code}'
    except Exception:
        traceback.print_exc()
        status = 'FAILED'
    failed += status != 'OK'
    print('BATCH_JOB', script.rsplit('/', 1)[-1], ' '.join(job), status, flush=True)
print('BATCH_DONE', len(jobs), 'failed', failed, flush=True)
