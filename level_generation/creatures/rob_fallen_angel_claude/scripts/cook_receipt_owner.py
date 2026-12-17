"""Which receipt entries of a cook cache (assets_source/.cook-cache/models/<profile>.json) mention the given texture
hashes, and which hashes the given model's receipt lists. Usage: cook_receipt_owner.py <receipt json> <model substring>
<hash> ..."""
import json
import sys

data = json.load(open(sys.argv[1]))
model = sys.argv[2]
hashes = sys.argv[3:]


def walk(node, path):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, path + [str(k)])
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, path + [str(i)])
    else:
        yield path, node


for path, value in walk(data, []):
    text = str(value)
    joined = '/'.join(path)
    if any(h in text or h in joined for h in hashes):
        print('HASH', joined[:160], text[:120])
    elif model in joined or model in text:
        print('MODEL', joined[:160], text[:120])
