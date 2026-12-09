"""Moves the painted designs (procedural and meshy) through every step whose inputs are ready, each Blender stage in
one batch (scripts/stage_batch.py in lane P's gate, one heavy slot): prep + repack, paint brief, Codex paint + mask
(hhitem.py codex, 8 at once through the shared Codex slots), registration, bake, textured review renders
(review/final/<d>_*.png). Finished steps are skipped; a rebuilt source sets its old paintings aside (as pipeline.py).

    python3 -I scripts/run_route.py [--no-paint] [--until prep|paint|bake] [<design> ...]   (no designs: all painted)"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
SCRIPTS = os.path.join(HERE, 'scripts')
GATE = os.path.join(REPO, 'level_generation', 'props', 'kr_structures_claude', 'tools', 'p_heavy.sh')
BLENDER = [GATE, '16', '/snap/bin/blender', '--background', '--factory-startup', '--python']


def path(*parts):
    return os.path.join(HERE, *parts)


def source(design):
    if DESIGNS[design].get('geometry') == 'procedural':
        return path('work', 'procedural', f'{design}.glb')
    return path('meshy', 'meshy', f"{design}_st_{DESIGNS[design].get('meshy_version', 'v1')}", 'model_urls_glb.glb')


def newest_raw(design):
    folder = path('codex_tex', design)
    raws = [os.path.join(folder, n) for n in os.listdir(folder)
            if n.startswith(('paint_mask_raw_v', 'paint_raw_v'))] if os.path.isdir(folder) else []
    return max(raws, key=os.path.getmtime) if raws else None


def needs_prep(design):
    guide = path('codex_tex', design, 'guide_top.png')
    if os.path.exists(guide) and os.path.getmtime(guide) >= os.path.getmtime(source(design)):
        return False
    folder = path('codex_tex', design)
    stale = [n for n in os.listdir(folder) if n.startswith(('paint_mask_raw_v', 'paint_raw_v'))] \
        if os.path.isdir(folder) else []
    if stale:
        os.makedirs(os.path.join(folder, 'superseded'), exist_ok=True)
        for name in stale:
            os.replace(os.path.join(folder, name), os.path.join(folder, 'superseded', name))
    return True


GROUP = 6   # designs a Blender run: the gate passes between lane P's sub-workers between groups (main worker, 14:35)


def blender(stage, designs):
    for start in range(0, len(designs), GROUP):
        group = designs[start:start + GROUP]
        result = subprocess.run(BLENDER + [os.path.join(SCRIPTS, 'stage_batch.py'), '--', stage] + group,
                                capture_output=True, text=True)
        for line in result.stdout.splitlines():
            if line.startswith(('STAGE', 'REPACK', 'REST', 'BAKE', 'REGISTER')) or 'Error' in line:
                print(line, flush=True)


def main():
    args = sys.argv[1:]
    until = args[args.index('--until') + 1] if '--until' in args else 'bake'
    names = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--until')]
    designs = names or [d for d, e in DESIGNS.items() if e['route'] in ('procedural', 'meshy')]
    ready = [d for d in designs if os.path.exists(source(d))]
    print('READY', len(ready), 'of', len(designs), flush=True)
    blender('prep', [d for d in ready if needs_prep(d)])
    for d in ready:
        if os.path.exists(path('codex_tex', d, 'guide_top.png')) and \
                not os.path.exists(path('codex_tex', d, 'CODEX_BRIEF_paint.md')):
            subprocess.run([sys.executable, '-I', os.path.join(SCRIPTS, 'hhitem.py'), 'paint-brief', d],
                           capture_output=True, text=True)
    if until == 'prep':
        return
    briefs = [path('codex_tex', d, 'CODEX_BRIEF_paint.md') for d in ready
              if os.path.exists(path('codex_tex', d, 'CODEX_BRIEF_paint.md')) and not newest_raw(d)]
    if '--no-paint' not in args and briefs:
        subprocess.run([sys.executable, '-I', os.path.join(SCRIPTS, 'hhitem.py'), 'codex'] + briefs)
    if until == 'paint':
        return
    to_bake = []
    for d in ready:
        raw = newest_raw(d)
        export = path('work', 'codex_tex', f'{d}_export.glb')
        if raw and not (os.path.exists(export) and os.path.getmtime(export) >= os.path.getmtime(raw)):
            registered = path('codex_tex', d, 'registration.json')
            if not (os.path.exists(registered) and os.path.getmtime(registered) >= os.path.getmtime(raw)):
                out = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'register_views.py'), d],
                                     capture_output=True, text=True).stdout.strip().splitlines()
                print('REGISTER', d, out[-1] if out else '', flush=True)
            to_bake.append(d)
    blender('bake', to_bake)
    exports = [path('work', 'codex_tex', f'{d}_export.glb') for d in to_bake
               if os.path.exists(path('work', 'codex_tex', f'{d}_export.glb'))]
    # stage_batch.py renders each baked design's review views (review/final_raw/<d>_*.png) in the bake run itself.
    print('BAKED', len(exports), flush=True)


if __name__ == '__main__':
    main()
