"""Lead: point the six mage rows (3 MM6, 3 Xeen) at the Astra model's values. Line edits inside those rows only;
the file is replaced by a new inode (assets_dev files are hard-linked into play roots)."""
import os, re, shutil, sys, tempfile
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')) + '/'
ROWS = {'assets_dev/worlds/mm6/models/actors.yml': ['PeasantM2 A', 'PeasantM2 B', 'PeasantM2 C'],
        'assets_dev/worlds/xeen/models/actors.yml': ['Xeen Madman A', 'Xeen Madman C', 'Xeen Madman D']}
EDITS = [('scale: 105.8', 'scale: 99.944016'), ('stride_length: 1.364', 'stride_length: 1.304'),
         ('run_stride_length: 1.87', 'run_stride_length: 1.869'), ('impact: 0.979', 'impact: 0.98'),
         ('fidget: Standing', 'fidget: Fidget')]
for rel, names in ROWS.items():
    path = REPO + rel; text = open(path).read(); lines = text.split('\n')
    for name in names:
        start = lines.index(f'- descriptor: {name}')
        end = next(i for i in range(start + 1, len(lines) + 1) if i == len(lines) or re.match(r'\S', lines[i]))
        block = lines[start:end]; assert any('mm6_pmn2.glb' in l for l in block), name
        for old, new in EDITS:
            pattern = re.compile(r'(?<![\w.])' + re.escape(old) + r'(?![\w.])')
            hits = [i for i, l in enumerate(block) if pattern.search(l) and not l.lstrip().startswith('#')]
            assert len(hits) == 1, (name, old, hits)
            block[hits[0]] = pattern.sub(new, block[hits[0]])
        for i, l in enumerate(block):
            if 'The staff comes down from overhead 0.979 s into Attack/Cast' in l:
                block[i] = '    # The staff sweeps from the brow to the target and points at it 0.98 s into Attack/Cast;'
        lines[start:end] = block
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path)); os.close(fd)
    open(tmp, 'w').write('\n'.join(lines)); shutil.copymode(path, tmp)
    assert open(path).read() == text, 'changed meanwhile'
    os.replace(tmp, path); print('bound', rel, names)
