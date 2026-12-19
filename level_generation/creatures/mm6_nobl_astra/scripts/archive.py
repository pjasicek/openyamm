from pathlib import Path
import shutil

project=Path(__file__).resolve().parents[1]
review=project/'review'
saved=review/'before_1b'
work=project/'work'
if not saved.exists():
    shutil.copytree(project/'scripts',work/'before_1b'/'scripts')
    for f in work.glob('*.blend'):
        shutil.copy2(f,work/'before_1b'/f.name)
    saved.mkdir()
    for f in [*review.glob('*.png'),review/'gate.json']:
        f.rename(saved/f.name)
assert (saved/'gate.json').is_file()
