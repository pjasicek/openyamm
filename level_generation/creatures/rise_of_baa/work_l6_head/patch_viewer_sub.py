"""One-off edit of l6_head_dryrun_viewer.py: optional work subdir (head_dryrun or head_review)."""
from pathlib import Path
p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/l6_head_dryrun_viewer.py')
t = p.read_text()
for a, b in [
    ("Usage: l6_head_dryrun_viewer.py <family>\"\"\"",
     "A second argument names another work subdir (head_review: the real head paints, l6_head_dryrun.sh L6_HEAD_MODE=meshy).\n"
     "Usage: l6_head_dryrun_viewer.py <family> [head_dryrun|head_review]\"\"\""),
    ("family = sys.argv[1]\n", "family = sys.argv[1]\nsub = sys.argv[2] if len(sys.argv) > 2 else 'head_dryrun'\n"),
    ("dir=f'rob_{family}_claude/work/head_dryrun'", "dir=f'rob_{family}_claude/work/{sub}'"),
    ("row['name'] + ' (head set dry run, stand-in head paint)'",
     "row['name'] + (' (head set dry run, stand-in head paint)' if sub == 'head_dryrun' else ' (head set review build)')"),
]:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t)
print('patched')
