"""Review r1: zoom a region of a master (on grey) by an integer factor."""
import sys
from PIL import Image

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
OUT = ROOT + "/reviews/work_r1"
kind, view, box, factor, tag = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
box = tuple(int(v) for v in box.split(","))
im = Image.open(f"{ROOT}/{kind}/{view}.png").convert("RGBA")
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.convert("RGB").crop(box)
c = c.resize((c.width * factor, c.height * factor), Image.NEAREST)
c.save(f"{OUT}/zoom_{tag}.png")
print(c.size)
