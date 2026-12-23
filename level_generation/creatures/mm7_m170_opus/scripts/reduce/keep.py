"""keep.py save <kept_xxx.py> <config.json> <choice> ... | keep.py restore <kept_xxx.py>
Level 1 and the far levels are built from triangle lists that rd.py chose (work/reduce/rd, not in git, and a new run may choose others). save writes the config, the choices (L1_4130, S0_2500 ...), exactly the triangle lists they use, seen.npy and raster.c
into one Python file, which git keeps; restore puts them back where build_rd.py, build_shadow.py and make_*.sh read them. Lists already there are kept, differing ones stop the run."""
import base64, io, json, runpy, subprocess, sys, zlib
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; mode, kept = sys.argv[1], Path(sys.argv[2]); pack = lambda b: base64.b85encode(zlib.compress(b, 9)).decode(); unpack = lambda s: zlib.decompress(base64.b85decode(s))
def npz(d): f = io.BytesIO(); np.savez_compressed(f, **d); return f.getvalue()
if mode == 'save':
    conf = Path(sys.argv[3]); cfg = json.loads(conf.read_text()); rd = Path(cfg['project']) / 'work/reduce/rd'; C = {n: json.loads((rd / f'{n}.json').read_text()) for n in sys.argv[4:]}; near = {f'{x}|{k}' for n, c in C.items() if n.startswith('L1') for x, k in c.items()}; far = {f'{x}|{k}' for n, c in C.items() if not n.startswith('L1') for x, k in c.items()}; Z = {}
    for f, want in (('ladders', far), ('ladders_uv', near), ('ladders_uv_ids', near)): z = np.load(rd / f'{f}.npz'); Z[f] = {k: z[k] for k in z.files if k in want}
    if (rd / 'turned.npz').exists() and cfg.get('turned'): z = np.load(rd / 'turned.npz'); Z['turned'] = {k: z[k] for k in z.files if k in far}
    data = dict(CONFIG_NAME=conf.name, CONFIG=cfg, CHOICES=C, LISTS={f: pack(npz(z)) for f, z in Z.items()}, SEEN=pack((rd / 'seen.npy').read_bytes()), RASTER=(H / 'raster.c').read_text())
    kept.write_text('"""Written by keep.py: what the rebuild of the reduced levels needs. Do not edit."""\n' + '\n'.join(f'{k} = {v!r}' for k, v in data.items()) + '\n'); print(kept, kept.stat().st_size // 1024, 'KB', {f: len(z) for f, z in Z.items()})
else:
    d = runpy.run_path(str(kept)); rd = Path(d['CONFIG']['project']) / 'work/reduce/rd'; rd.mkdir(parents=True, exist_ok=True); conf = H / d['CONFIG_NAME']
    def put(p, b):
        if p.exists() and p.read_bytes() != b: print('differs, left as it is:', p)
        else: p.write_bytes(b)
    if not conf.exists(): conf.write_text(json.dumps(d['CONFIG'], indent=1))
    for n, c in d['CHOICES'].items(): put(rd / f'{n}.json', json.dumps(c).encode())
    for f, s in d['LISTS'].items():
        z = dict(np.load(io.BytesIO(unpack(s)))); p = rd / f'{f}.npz'; old = dict(np.load(p)) if p.exists() else {}; bad = [k for k in z if k in old and not np.array_equal(old[k], z[k])]
        if bad: sys.exit(f'{p}: other lists for {bad[:5]}')
        if set(z) - set(old): np.savez(p, **{**old, **z})
    put(rd / 'seen.npy', unpack(d['SEEN'])); put(H / 'raster.c', d['RASTER'].encode())
    if not (H / 'raster.so').exists(): subprocess.run(['gcc', '-O3', '-march=x86-64-v3', '-shared', '-fPIC', '-o', H / 'raster.so', H / 'raster.c', '-lm'], check=True)
    print('restored', kept.name)
