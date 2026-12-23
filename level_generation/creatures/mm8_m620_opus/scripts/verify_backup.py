"""verify_backup.py: every backup file against its recorded sum, and which originals differ from the backup now."""
import hashlib, json
from pathlib import Path
B = Path(__file__).resolve().parents[1] / 'work/before_install'; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); d = json.loads((B / 'sha256.json').read_text())
bad = [k for k, v in d.items() if sha(B / k) != v['sha256']]; now = [k for k, v in d.items() if not Path(v['original']).exists() or sha(Path(v['original'])) != v['sha256']]
print('backup files', len(d), 'damaged', bad, '| live files that differ from the backup:', now)
