"""One-off edit of l6_head_dryrun.sh: neck seam close-ups per tier (l6_neck_shots.py)."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_head_dryrun.sh')
t = p.read_text()
a = '''python3 "$S/shots_sheet.py" "$P/review/head_dryrun_sheet.png"'''
assert t.count(a) == 1
t = t.replace(a, '''for m in $models; do
    python3 "$S/l6_neck_shots.py" "$D/review/viewer" "$m" "$D/shots" | grep NECK || echo "neck shots $m failed"
done
''' + a)
p.write_text(t)
print('patched')
