#!/usr/bin/env python3
"""Lane L1, 2026-12-11: record Claude's finishing of the Executioner head masters in head/generation_runs.json
(key "claude_finish": what was done per view, sha256 of each final master and of its source return) and rebuild
head/selected_views_review.png from the finished masters (order 01, 00, 03, 02, 04, over grey). Codex's review sheets,
built from the returns before the finish, move to head/raw/codex_review/.

    l1_exec_head_record.py
"""
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head")
ORDER = ["01_front", "00_three_quarter", "03_left", "02_back", "04_right"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


steps = {
    "01_front": "raw h_01_front_2 scaled 1254->1024; thin-plate warp onto the input render (29 measured feature pairs: "
                "eyes, nose, nostrils, mouth, lower lip, goatee, hairline, horn ends, horn tips, ear tips and ear "
                "edges; 281 outline pairs); alpha conformed to the input render",
    "00_three_quarter": "raw h_00_three_quarter_1 scaled 1254->1024; warp (8 feature pairs: eyes, glabella, nostril, "
                        "mouth, horn ends; outline and horn-edge pairs); alpha conformed (the goatee below the jaw cut "
                        "is cut away)",
    "04_right": "raw h_04_right_2 scaled 1254->1024; per-axis scale and shift fitted by alpha IoU (face drawn about "
                "50 px high), then warp (20 feature pairs: eye, brow, bridge, nose, nostril, lips, mouth, ear, horn "
                "end; outline and horn-edge pairs); horn end over the brow repainted with the master's own horn "
                "texture where the render is horn (l1_horn_fix.py, 2688 px); alpha conformed",
    "03_left": "mirror of the finished 04_right (the input renders 03 and 04 are mirrors to 9 px), alpha conformed to "
               "03's render; Codex's own 03 (h_03_left_2, warped and horn-fixed) kept as "
               "raw/warp_debug/03_left_codex_warped_final.png: its horn was thinner and needed far more repaint",
    "02_back": "raw h_02_back_2 scaled 1254->1024; per-axis scale and shift fitted by alpha IoU, then warp (outline and "
               "horn-edge pairs); alpha conformed; the hole in the mouth piece is the render's own",
}
sources = {"01_front": "raw/h_01_front_2.png", "00_three_quarter": "raw/h_00_three_quarter_1.png",
           "04_right": "raw/h_04_right_2.png", "03_left": "04_right.png", "02_back": "raw/h_02_back_2.png"}

rec_path = R / "generation_runs.json"
rec = json.loads(rec_path.read_text())
rec["claude_finish"] = {
    "by": "Claude lane L1, 2026-12-11",
    "why": "Codex's returns were 1254 px and their features sat off the render's geometry (front face about 40 px "
           "high, profiles about 50 px); the brief fixes the outline and layout to the input renders",
    "tools": "level_generation/creatures/rise_of_baa/scripts/: l1_exec_head_prewarp.sh, l1_exec_head_warp.sh "
             "(l1_exec_head_warp.py, l1_horn_fix.py, l1_exec_head_finish.sh: conform_to_base.py, zero_clear_rgb.py, "
             "alpha_holes.py, l1_interior_alpha.py, gate_sheet.py), l1_exec_head_03_mirror.sh, l1_part_overlap.py",
    "checks": "outline IoU 1.000 against every input render; RGB 0 under alpha 0; interior alpha 255; the only holes "
              "are the renders' own (00: 24 px, 03/04: 7 px, 02: the mouth piece's 164 px); 04 vs 03 mirrored and "
              "02 vs 01 mirrored differ exactly as the renders do (9 px, 14468 px)",
    "views": {v: {"steps": steps[v], "source": sources[v], "source_sha256": sha(R / sources[v]),
                  "final": f"{v}.png", "final_sha256": sha(R / f"{v}.png")} for v in ORDER},
    "review_sheet": "selected_views_review.png rebuilt from the finished masters; Codex's sheets of the unfinished "
                    "returns are in raw/codex_review/",
}
rec_path.write_text(json.dumps(rec, indent=2) + "\n")
print(f"{rec_path}: claude_finish written")

keep = R / "raw/codex_review"
keep.mkdir(parents=True, exist_ok=True)
for p in sorted(R.glob("selected_views_review*.png")):
    shutil.move(str(p), str(keep / p.name))
    print(f"moved {p.name} -> raw/codex_review/")

tile = 480
sheet = Image.new("RGB", (tile * len(ORDER), tile + 28), (128, 128, 128))
d = ImageDraw.Draw(sheet)
for i, v in enumerate(ORDER):
    im = Image.open(R / f"{v}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    sheet.paste(bg.convert("RGB").resize((tile, tile), Image.LANCZOS), (i * tile, 28))
    d.text((i * tile + 8, 8), v, fill=(255, 255, 255))
sheet.save(R / "selected_views_review.png")
print(f"{R / 'selected_views_review.png'} {sheet.size}")
