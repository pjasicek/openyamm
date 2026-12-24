"""installed_files.py: the files of this install: checksums, git state (ignored = needs git add -f), old textures no model names any more. Reads only."""
import json, os, re, struct, subprocess, hashlib
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); W = 'worlds/mm7/models/'; O = R / 'level_generation/creatures/mm7_m218_opus/work/before_install'
sha = lambda p: hashlib.sha256((R / p).read_bytes()).hexdigest()
def tex(p, base): b = Path(p).read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return {os.path.normpath(f'assets_dev/{W}' + i['uri']) for i in d.get('images', []) if 'uri' in i}
git = lambda *a: subprocess.run(['git', '-C', *map(str, a)], capture_output=True, text=True)
F = [f'{d}/{W}{m}.glb' for m in ('mm7_m218', 'mm7_m218_spear_opus', 'mm7_m218_spear') for d in ('assets_source', 'assets_dev')] + [f'assets_dev/{W}actors.yml']
def state(f):
    r, q = (R / 'assets_source', f[14:]) if f.startswith('assets_source/') else (R, f)
    ig = git(r, 'check-ignore', '-q', q).returncode == 0; tr = git(r, 'ls-files', '--error-unmatch', q).returncode == 0; return ('tracked' if tr else 'untracked') + (', IGNORED: git add -f' if ig and not tr else '') + ' ' + git(r, 'status', '--short', '--', q).stdout.strip()[:2]
for f in F: print(sha(f), oct((R / f).stat().st_mode)[-3:], f, '|', state(f))
new = tex(R / f'assets_dev/{W}mm7_m218.glb', 0) | tex(R / f'assets_dev/{W}mm7_m218_spear_opus.glb', 0); print(len(new), 'textures of the new models:', {s: sum(state(t) == s for t in new) for s in {state(t) for t in new}}, 'missing', [t for t in new if not (R / t).exists()])
old = {f for f in json.loads((O / 'list.json').read_text()) if '/textures/' in f}; used = set()
for g in (R / 'assets_dev').rglob('*.glb'):
    try: b = open(g, 'rb').read(20); n = struct.unpack('<I', b[12:16])[0]; j = open(g, 'rb'); j.seek(20); t = j.read(n).decode('utf8', 'ignore')
    except Exception: continue
    for f in old:
        if f.rsplit('/', 1)[1] in t: used.add(f)
print('old textures', len(old), 'still named by a model', len(used)); [print('  no longer named:', f, '|', state(f)) for f in sorted(old - used)]
