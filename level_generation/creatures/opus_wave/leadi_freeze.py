#!/usr/bin/env python3
"""leadi_freeze.py <model> <round>: copies <P>/ready/ (files only) to <P>/review/panel<round>/candidate/, writes sha256.txt there and TASK.md.
Text per character: opus_wave/leadi_tasks/<model>.md. Refuses to overwrite a frozen candidate. Light, no wrapper."""
import hashlib
import shutil
import sys
from pathlib import Path

W = Path(__file__).resolve().parent
model, n = sys.argv[1], int(sys.argv[2])
P = W.parent / f'{model}_opus'
panel = P / f'review/panel{n}'
cand = panel / 'candidate'
if cand.exists():
    sys.exit(f'exists already: {cand}')
files = sorted(f for f in (P / 'ready').iterdir() if f.is_file() and f.suffix in ('.glb', '.patch', '.yml'))
assert any(f.name == f'{model}.glb' for f in files), 'no body GLB in ready/'
cand.mkdir(parents=True)
lines = []
for f in files:
    shutil.copy2(f, cand / f.name)  # a real copy: the worker goes on in ready/
    lines.append(f'{hashlib.sha256((cand / f.name).read_bytes()).hexdigest()}  {f.name}')
(cand / 'sha256.txt').write_text('\n'.join(lines) + '\n')
text = (W / f'leadi_tasks/{model}.md').read_text()
(panel / 'TASK.md').write_text(f"""# Review task: `{model}`, round {n}

Candidate (frozen, change nothing): `{cand}/`: {', '.join('`' + f.name + '`' for f in files)}.
Heavy jobs (Blender, films, anything over a minute of CPU): only through `{W}/wave_heavy.sh i 6 <command>`, one at a time for each reviewer.
Film tool: `{W}/leadf_film.py` (first lines tell how). Python with numpy, trimesh and pygltflib: `{W.parent}/claude_shared/gltf_venv/bin/python`.
Viewer: `{W}/viewer/index.html?set=leadi` through a local web server on the repository root; ready pictures beside accepted models: `{P}/review/claude/compare_*.png`.

{text}
## What the user said about this kind of model

- "I really want quality." The attack animation, the path and rotation of the weapon, and irregular cloth movement are what the reviewers should look at most.
- Earlier attacks passed every numeric gate and the user still rejected them on sight ("ultra weak").
- Faces and bodies must be the original sprite's character. Skin like wax or clay, thin or swollen limbs, and smudged paint were rejected.
- The game sees most monsters at 2 to 20 m, from a standing person's eyes, by day and in dark dungeons.

Limits that hold and are no finding by themselves: at most 12,000 triangles for the body; far levels (LOD1 to LOD3) are not built yet.
""")
print('frozen', cand, len(files), 'files')
