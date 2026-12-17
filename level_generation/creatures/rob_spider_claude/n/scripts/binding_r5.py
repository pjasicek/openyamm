"""r5: Dread Spider and Black Widow move to engine/models/rob_spider_widow.glb (the V variant with Maestro's large
abdomen and its own clips); the block's header says so. Only the L3 spider block of bindings_draft.yml changes."""
from pathlib import Path

F = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/bindings_draft.yml')
s = F.read_text()
a = s.index('# >>> L3 spider'); b = s.index('# <<< L3 spider')
blk = s[a:b]
old_hdr = ("#     CANDIDATE, NOT INSTALLED: engine/models/rob_spider.glb does not exist until the coordinator's word.\n")
new_hdr = ("#     CANDIDATE, NOT INSTALLED: engine/models/rob_spider.glb (Wolf Spider) and rob_spider_widow.glb (Dread\n"
           "#     Spider, Black Widow: the V variant with Maestro's 1.8x abdomen and its own clips, same rig, strides and\n"
           "#     sockets) do not exist until the coordinator's word.\n")
assert blk.count(old_hdr) == 1
blk = blk.replace(old_hdr, new_hdr)
for name in ('Dread Spider', 'Black Widow'):
    i = blk.index(f'- descriptor: {name}\n')
    j = blk.index('  model: engine/models/rob_spider.glb\n', i)
    blk = blk[:j] + '  model: engine/models/rob_spider_widow.glb\n' + blk[j + len('  model: engine/models/rob_spider.glb\n'):]
F.write_text(s[:a] + blk + s[b:])
print('BINDING', blk.count('rob_spider_widow.glb'), 'widow models')
