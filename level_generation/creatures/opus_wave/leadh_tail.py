"""Print the last part of a worker transcript: texts, tool calls (cut), short results. usage: tail_agent.py file n"""
import json
import os
import sys

path, count = sys.argv[1], int(sys.argv[2])
with open(path, 'rb') as f:
    size = os.fstat(f.fileno()).st_size
    f.seek(max(0, size - 60_000_000))
    lines = f.read().split(b'\n')[1:]
out = []
for line in lines:
    try:
        row = json.loads(line)
    except ValueError:
        continue
    message = row.get('message') or {}
    content = message.get('content')
    if isinstance(content, str):
        out.append((row.get('type'), 'TEXT', content[:2500]))
        continue
    for c in content or []:
        kind = c.get('type')
        if kind == 'text':
            out.append((row['type'], 'TEXT', c['text'][:3000]))
        elif kind == 'tool_use':
            out.append((row['type'], 'CALL', json.dumps(c['input'])[:500]))
        elif kind == 'tool_result':
            r = c.get('content')
            if isinstance(r, list):
                r = ' '.join(x.get('text', '[image]') for x in r)
            out.append((row['type'], 'RESULT', str(r)[:500]))
for who, kind, text in out[-count:]:
    print(f'[{who} {kind}] {text}\n')
