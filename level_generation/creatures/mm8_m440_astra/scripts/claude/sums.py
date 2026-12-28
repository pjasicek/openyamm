"""ready/sha256.txt from the files in ready/"""
import hashlib
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'ready'; L = [f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}' for p in sorted(R.glob('*')) if p.is_file() and p.name != 'sha256.txt']; (R / 'sha256.txt').write_text('\n'.join(L) + '\n'); print('\n'.join(L))
