from common import *
import hashlib
for side,body in [('before',BODY),('after',EXPORT)]:
    result=json.loads((ROOT/'review'/side/'body-gates/gates.json').read_text())
    assert result['assets'][0]['sha256']==hashlib.sha256(body.read_bytes()).hexdigest()
    assert result['assets'][1]['sha256']==hashlib.sha256(SWORD.read_bytes()).hexdigest()
    assert not result['error'] and len(result['gates'])>8000
