"""clean_do.py <project folder> <list.txt>: deletes exactly the files of a list made by clean_list.py, after checking that every line is a plain file inside <project>/work/reduce/film; then the mount folders that are empty."""
import os, sys; from pathlib import Path
P = Path(sys.argv[1]).resolve(); F = P / 'work/reduce/film'; L = [Path(x) for x in Path(sys.argv[2]).read_text().splitlines() if x]; assert P.name.endswith('_opus') and L
for f in L: assert f.is_absolute() and '..' not in f.parts and F in f.parents and f.resolve() == f and f.is_file() and not f.is_symlink(), f
n = sum(f.stat().st_size for f in L)
for f in L: f.unlink()
for r in F.iterdir():
    if (r / 'mount').is_dir():
        for d, _, _ in os.walk(r / 'mount', topdown=False):
            if not os.listdir(d): os.rmdir(d)
print('deleted', len(L), 'files', round(n / 1e9, 2), 'GB')
