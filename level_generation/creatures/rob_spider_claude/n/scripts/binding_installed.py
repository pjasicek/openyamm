"""Install (2026-12-11): the L3 spider block's header says the two models are installed. Only that block changes."""
from pathlib import Path

F = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/bindings_draft.yml')
s = F.read_text()
a = s.index('# >>> L3 spider'); b = s.index('# <<< L3 spider')
blk = s[a:b]
old = ("#     CANDIDATE, NOT INSTALLED: engine/models/rob_spider.glb (Wolf Spider) and rob_spider_widow.glb (Dread\n"
       "#     Spider, Black Widow: the V variant with Maestro's 1.8x abdomen and its own clips, same rig, strides and\n"
       "#     sockets) do not exist until the coordinator's word.\n")
new = ("#     INSTALLED 2026-12-11 (r5 approved, C's hair darkened): engine/models/rob_spider.glb (Wolf Spider) and\n"
       "#     rob_spider_widow.glb (Dread Spider, Black Widow: the V variant with Maestro's 1.8x abdomen and its own clips,\n"
       "#     same rig, strides and sockets).\n")
assert blk.count(old) == 1
F.write_text(s[:a] + blk.replace(old, new) + s[b:])
print('BINDING header installed')
