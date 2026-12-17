#!/usr/bin/env python3
"""Copy a GLB keeping only the animations named in a role map, renamed to the role (for motion_audit against the
donor's own body). Roles with more than one source clip (the deaths) are left out.
Args: <in glb> <roles json> <out glb>"""
import json, struct, sys
src, roles_path, out = sys.argv[1:4]
raw = open(src, 'rb').read()
jl = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + jl]); rest = raw[20 + jl:]
want = {spec['clips'][0]: role for role, spec in json.load(open(roles_path))['roles'].items() if len(spec['clips']) == 1}
doc['animations'] = [dict(a, name=want[a['name']]) for a in doc.get('animations', []) if a.get('name') in want]
j = json.dumps(doc, separators=(',', ':')).encode()
j += b' ' * (-len(j) % 4)
body = struct.pack('<II', len(j), 0x4E4F534A) + j + rest
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(body)) + body)
print('RENAMED', out, [a['name'] for a in doc['animations']])
