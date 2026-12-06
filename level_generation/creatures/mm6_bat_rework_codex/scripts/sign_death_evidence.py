"""Sign the final local checksum manifest; retain only the public verification key."""
from common import P,REPO,sha
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import json
review=P/'review';r=review/'death_revision';checks=r/'SHA256SUMS'
index=json.loads((review/'evidence-sha256.json').read_text())
for part,digest in index['production_verified'].items():assert sha(REPO/part)==digest
files={str((REPO/name).relative_to(P)):h for name,h in index['files'].items() if (REPO/name).is_relative_to(P)}
for f in [review/'evidence-sha256.json',P/'work/worker-result.md',r/'pre-install-README.md',P/'scripts/fit.py',P/'scripts/compare-viewer.base.html',P/'scripts/death_measure.py']:
    files[str(f.relative_to(P))]=sha(f)
for file in [checks,checks.with_suffix('.sig'),r/'evidence-public.pem']:files.pop(str(file.relative_to(P)),None)
for name,h in files.items():assert sha(P/name)==h,name
checks.write_text(''.join(f'{h}  {name}\n' for name,h in sorted(files.items())))
key=Ed25519PrivateKey.generate()
pub=key.public_key()
(r/'evidence-public.pem').write_bytes(pub.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
signature=key.sign(checks.read_bytes())
checks.with_suffix('.sig').write_bytes(signature)
pub.verify(signature,checks.read_bytes())
print(len(files),'project files verified and signed')
