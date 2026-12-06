#!/bin/bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
python3 - <<'PY'
import hashlib,json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
key=Ed25519PrivateKey.generate()
pub=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
Path('review/pilot-public.pem').write_bytes(pub)
files=[*Path('review').rglob('*'),*Path('export').glob('*'),*Path('scripts').glob('*'),
    *Path('work/before_rework').rglob('*'),Path('work/SPIDER.abc'),Path('work/SPIDER2.abc'),Path('work/baseline.json'),
    Path('work/mm6_spi1_motion.blend'),Path('creature_3d_progress.json'),Path('BRIEF.md'),*Path('work/stage/cooked').rglob('*'),Path('README.md')]
def digest(f):
    with open(f,'rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
manifest={str(f):digest(f) for f in sorted(files) if f.is_file() and f.name not in ['evidence-sha256.json','evidence.sig'] and '__pycache__' not in f.parts}
Path('review/evidence-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
Path('review/evidence.sig').write_bytes(key.sign(Path('review/evidence-sha256.json').read_bytes()))
PY
openssl pkeyutl -verify -pubin -inkey review/pilot-public.pem -rawin -in review/evidence-sha256.json -sigfile review/evidence.sig
python3 - <<'PYVERIFY'
import json, hashlib
from pathlib import Path
files=json.loads(Path('review/evidence-sha256.json').read_text())
for path,expected in files.items():
    with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected,path
print(f'{len(files)} SHA-256 digests verified')
PYVERIFY
