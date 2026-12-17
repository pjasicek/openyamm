"""List an ABC model's animations (name, length s), optionally filtered by words. Usage: abc_clips.py <abc> [word ...]"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools' / 'mm9_import_discovery'))
import convert_abc_model  # noqa: E402

m = convert_abc_model.read_abc(Path(sys.argv[1]))
words = [w.lower() for w in sys.argv[2:]]
anims = getattr(m, 'animations', None) or getattr(m, 'anims', [])
print(Path(sys.argv[1]).name, len(anims), 'animations')
for a in anims:
    name = getattr(a, 'name', str(a))
    keys = getattr(a, 'keyframes', None) or getattr(a, 'keys', None) or []
    length = (getattr(keys[-1], 'time', 0) / 1000.0) if keys else getattr(a, 'length', 0)
    if not words or any(w in name.lower() for w in words):
        print(f'  {name:40} {length:.2f}s')
