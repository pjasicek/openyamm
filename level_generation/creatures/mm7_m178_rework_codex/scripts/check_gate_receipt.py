from common import *
j=json.loads((ROOT/'review/after/body-gates/gates.json').read_text())
assert not j['error'] and j['assets'][0]['sha256']==sha(EXPORT) and j['status'] in ('PASS','FAIL')
