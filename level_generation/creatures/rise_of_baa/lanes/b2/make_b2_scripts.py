"""Lane B2: copies of the L6 paint scripts (rise_of_baa/scripts/l6_{compose,regions,finalize,chart_level,skin_smooth}.py)
that read the project's locked layout from its texpass config (TEXPASS env, default texpass.json: the roc's and hydra's
locked layouts are not uv_rob1, the serpentfly wings have their own config) and keep one raster cache per layout
(work/raster<size>_<layout>.npz), and the AO from texpass.json "ao" (default textures/tp_ao_2k.png). Writes
lanes/b2/b2_<name>.py; the L6 originals stay untouched. Re-run after an L6 script changes.
Usage: make_b2_scripts.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / 'scripts'
INSERT = ("import os as _os, json as _json  # lane B2: layout, raster cache and AO from the texpass config\n"
          "_CFG = _json.load(open(HERE / _os.environ.get('TEXPASS', 'texpass.json')))\n"
          "LAYOUT = HERE / _CFG['layout']\n"
          "RTAG = '_' + LAYOUT.stem\n"
          "AO = HERE / _CFG.get('ao', 'textures/tp_ao_2k.png')\n"
          "PFX = _CFG.get('paint_prefix', 'rob')\n")
REPL = [
    ("    subprocess.run([sys.executable, str(GF),",
     "    from b2_touch import retouch\n    retouch(family, p, HERE, LAYOUT)\n"
     "    subprocess.run([sys.executable, str(GF),"),
    ("HERE / 'work' / 'uv_rob1.npz'", 'LAYOUT'),
    ("f'raster{S}.npz'", "f'raster{S}{RTAG}.npz'"),
    ("f'raster{size}.npz'", "f'raster{size}{RTAG}.npz'"),
    ("f'raster{img.shape[0]}.npz'", "f'raster{img.shape[0]}{RTAG}.npz'"),
    ("T / 'tp_ao_2k.png'", 'AO'),
]
for name in ('compose', 'regions', 'finalize', 'chart_level', 'skin_smooth'):
    text = (SRC / f'l6_{name}.py').read_text()
    lines = text.split('\n')
    at = next(i for i, l in enumerate(lines) if l.startswith('HERE = '))
    lines.insert(at + 1, INSERT.rstrip('\n'))
    text = '\n'.join(lines)
    for a, b in REPL:
        text = text.replace(a, b)
    text = text.replace('CREATURES = Path(__file__).resolve().parents[2]',
                        "CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')")
    left = [s for s in ('uv_rob1.npz', "raster{S}.npz", 'tp_ao_2k.png') if s in text.split('"""', 2)[-1]]
    out = HERE / f'b2_{name}.py'
    out.write_text(text)
    print(out.name, 'unreplaced:', left)
