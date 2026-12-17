"""Expand the YAML anchors of the "L3 spider" block in rise_of_baa/bindings_draft.yml into plain repeated keys (no other
block uses anchors; installers may re-dump the file)."""
from pathlib import Path

F = Path(__file__).resolve().parents[3] / 'rise_of_baa' / 'bindings_draft.yml'
s = F.read_text()
start = s.index('# >>> L3 spider'); end = s.index('# <<< L3 spider')
block = s[start:end]
lines = block.split('\n')


def section(key):
    i = next(k for k, l in enumerate(lines) if l.startswith(f'  {key}: &'))
    j = i + 1
    while lines[j].startswith('    '):
        j += 1
    return f'  {key}:', lines[i + 1:j]


ah, abody = section('animation')
ch, cbody = section('clips')
block = block.replace('  animation: &rob_spider_animation', '  animation:').replace('  clips: &rob_spider_clips', '  clips:')
block = block.replace('  animation: *rob_spider_animation', '\n'.join([ah] + abody))
block = block.replace('  clips: *rob_spider_clips', '\n'.join([ch] + cbody))
F.write_text(s[:start] + block + s[end:])
print('EXPANDED', block.count('animation:'), 'animation blocks;', '&' in block or '*rob' in block)
