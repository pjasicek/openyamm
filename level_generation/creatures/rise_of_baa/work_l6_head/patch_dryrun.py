"""One-off edit of l6_head_dryrun.sh: model chosen by ?model=<id> (review.js), greps that may match nothing kept
from stopping the script, and the seam's skin Lab per tier printed from the compose reports."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_head_dryrun.sh')
t = p.read_text()
rep = [
    ('grep -E "HEAD SET|projected|transferred|head paint|WROTE|^[0-9a-f]{64}" "$D/build.log" | cut -c1-200\n',
     'grep -E "HEAD SET|projected|transferred|head paint|WROTE|^[0-9a-f]{64}" "$D/build.log" | cut -c1-200 || true\n'),
    ('| grep -E "^mesh|Head" | cut -c1-220\n', '| grep -E "^mesh|Head" | cut -c1-220 || true\n'),
    ('''        "$URL#$(python3 -c "import json, urllib.parse; mf = json.load(open('$D/review/viewer/manifest.json')); m = [x for x in mf['models'] if x['id'] == '$m'][0]; print(urllib.parse.quote(json.dumps({'clip': mf['default_clip'], 'model_sha256': m['sha256']})))")" \\
''', '''        "$URL?model=$m" \\
'''),
]
for a, b in rep:
    assert a in t, a
    t = t.replace(a, b)
t = t.replace('''for t in $HT; do
    python3 "$S/l6_head_standin.py" "$f" "$t" | tail -1
    bash "$S/l6_head_paint.sh" "$f" "$t" "work/head_standin_$t" standin_head
done
''', '''for t in $HT; do
    python3 "$S/l6_head_standin.py" "$f" "$t" | tail -1
    bash "$S/l6_head_paint.sh" "$f" "$t" "work/head_standin_$t" standin_head
    python3 -c "import json; s = json.load(open('$T/standin_head_${t}_compose.json'))['seam']; print('SEAM $f $t', s.get('mode'), 'pairs', s.get('skin_pairs'), 'before', s['lab_before'], 'after', s['lab_after'], 'shift/gain', s.get('lab_shift', s.get('gain')))"
done
''')
p.write_text(t)
print('patched')
