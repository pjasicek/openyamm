"""clean_list.py <project folder> <list.txt>: lists (deletes nothing) the single game frames of the reduction films, <label>_<view>.png where a sheet or film.json shows the label, and the model copies in film/<run>/mount/.
Sheets, notes, configs, logs and everything outside work/reduce/film stay out of the list. Delete with clean_do.py after reading the list."""
import json, re, sys, collections; from pathlib import Path
P = Path(sys.argv[1]).resolve(); F = P / 'work/reduce/film'; out, kept, by = [], [], collections.Counter()
for r in sorted(x for x in F.iterdir() if x.is_dir()):
    names = {f.stem for f in r.glob('*.png')}; tour = (r / 'tour.yml').read_text() if (r / 'tour.yml').exists() else ''; shot = {m.strip().strip('\'"') for m in re.findall(r'capture: *(.+)', tour)}
    for f in sorted(r.rglob('*')):
        if f.is_symlink() or not f.is_file(): continue
        k = 'mount' if f.relative_to(r).parts[0] == 'mount' else 'frame' if f.parent == r and f.suffix == '.png' and f.stem in shot else None
        if k: out.append(f); by[r.name, k] += f.stat().st_size
        else: kept.append(f)
Path(sys.argv[2]).write_text('\n'.join(map(str, out)) + '\n'); print(len(out), 'files', round(sum(by.values()) / 1e9, 2), 'GB to delete;', len(kept), 'kept')
for (r, k), v in by.items(): print(f'  {r:6s} {k} {v / 1e6:.0f} MB')
print('KEPT pictures:', *sorted(str(f.relative_to(F)) for f in kept if f.suffix == '.png'))
