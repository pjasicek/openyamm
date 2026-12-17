#!/usr/bin/env python3
"""Lane M1 (T2R, 2026-12-12): prepare one tier's head-master job, as l1_head17_prep.py did for item 17: the body
master's head crop (3x, on grey) as <head dir>/raw/input_front_head.png and the brief <head dir>/BRIEF.md. The base
head views must already be in rise_of_baa/work_l1/head_bases/<base>/ (m1_head_bases.py).

    m1_head_prep.py <family> <sub|.> <set> <base> <x0,y0,x1,y1> "<tier label>" "<base shape>" "<look>"

<sub> "." is tier A (references_hd/head/), "tier_b" etc. go to references_hd/head/<sub>/.
"""
import sys
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")

BRIEF = """# Codex brief: head masters for {proj}, tier {label} (T2R lane M1, 2026-12-12)

Scope: image generation only. Write ONLY into `level_generation/creatures/{proj}/references_hd/{hs}/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/{base}/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
({shape}).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place. Keep the eyes, nose, mouth,
ears and hairline exactly where the base view has them (the paint lands on the mesh's sculpted features).

The head crop `raw/input_front_head.png` is framed differently (cut from the body master: its face sits lower and
larger in its square). Take only its colours and materials; never its feature positions or proportions. A cap,
turban or band edge that the look adds goes higher on the head, never pushing the face down. (2026-12-12: every
first-batch front drew the face 10-35 px low from that crop; Claude now registers each front to the base after the
run, m1_heads_finish.sh, but the edit should not need it.)

## The look (paint authority: this tier's selected body master and its head crop; Maestro `{set}` for identity)

{look}.

## Deliverables (1254 x 1254, true transparent background, unresized returns)

`01_front.png`, `02_back.png`, `03_left.png` (facing IMAGE LEFT), `04_right.png` (facing IMAGE RIGHT), each the edit
of the base view of the same name. Generate `01_front.png` first and use it as the paint authority for the other
three. At most one corrective regeneration per view; before selecting, compare each draft's alpha with the base view
(Claude's gate needs an alpha IoU of at least 0.95; Claude then conforms the alpha to the base). Keep each return's
own alpha unchanged (do NOT threshold, key, copy or rebuild alpha). Raw returns in `raw/`. Write
`generation_runs.json` (id, prompt, inputs with sha256, output, selected flag, reason, alpha IoU) and a contact sheet
`selected_views_review.png`.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's head reference image with the
face, hair and materials of a game unit, as a texture reference for that SAME 3D head. Keep every outline exactly;
only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows, transparent background, no
text, semi-realistic game materials with sharp fine detail.

Do NOT: change the outline; move the eyes, nose, mouth or ears; add hair, hats, collars or parts outside it; add a
body, shoulders or a background.
"""


def main() -> None:
    fam, sub, st, base, box, label, shape, look = sys.argv[1:9]
    proj = f"rob_{fam}_claude"
    hs = "head" if sub == "." else f"head/{sub}"
    h = C / proj / "references_hd" / hs
    (h / "raw").mkdir(parents=True, exist_ok=True)
    body = C / proj / "references_hd" / ("01_front.png" if sub == "." else f"{sub}/01_front.png")
    b = tuple(int(v) for v in box.split(","))
    im = Image.open(body).convert("RGBA").crop(b)
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    bg.save(h / "raw/input_front_head.png")
    (h / "BRIEF.md").write_text(BRIEF.format(proj=proj, hs=hs, base=base, shape=shape, set=st, label=label,
                                             look=look))
    print(h)


main()
