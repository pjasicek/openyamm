#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 17, for L6): prepare the per-tier head master jobs of the Servant, Devotee,
Prophet, Recruit and Crossbowman, as item 15 (l1_head15_*).

1. The base head views in the four directions, in rise_of_baa/work_l1/head_bases/<base>/ as 01_front, 02_back,
   03_left (faces IMAGE LEFT), 04_right: copies of the base project's references_head views; where the base has one
   profile only, the other side is that profile mirrored (the head mesh is near symmetric; the paint follows the
   mirrored outline).
2. Per tier: the body master's head crop (3x, on grey) as raw/input_front_head.png, and the brief head/BRIEF.md.

    l1_head17_prep.py
"""

from pathlib import Path

from PIL import Image, ImageOps

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
HB = C / "rise_of_baa/work_l1/head_bases"

# base: {view: (source file, mirrored)}
BASE_VIEWS = {
    "mm7_m274_claude": {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),  # profile faces left
                        "03_left": ("02_profile.png", False), "04_right": ("02_profile.png", True)},
    "mm6_sor1_codex": {"01_front": ("00_front.png", False), "02_back": ("03_back_fix.png", False),
                       "03_left": ("02_profile_fix.png", False), "04_right": ("04_right.png", False)},
    "mm7_m174_claude": {"01_front": ("01_front.png", False), "02_back": ("03_back.png", False),
                        "03_left": ("02_profile.png", False), "04_right": ("02_profile.png", True)},
    "mm7_m226_claude": {"01_front": ("00_front.png", False), "02_back": ("03_back.png", False),
                        "03_left": ("02_profile.png", True), "04_right": ("02_profile.png", False)},
    "mm7_m154_claude": {"01_front": ("00_front.png", False), "02_back": ("03_back.png", False),
                        "03_left": ("02_profile.png", True), "04_right": ("02_profile.png", False)},
}

BASE_SHAPE = {
    "mm7_m274_claude": "a man's head with a long beard falling in braids over the chest (front and profile); the back "
                       "view shows a tall red hood or collar rising behind the head with dark hair below it",
    "mm6_sor1_codex": "a man's head with short receding hair, a moustache and a short pointed beard, inside a tall "
                      "stand-up collar that rises behind the neck",
    "mm7_m174_claude": "a head wearing a golden face mask with a crown of wavy sun rays around it; the back shows a "
                       "metal skull cap with dark hair below. The rays are cut off the mesh in production (the "
                       "Prophet's halo is a separate part): paint them plain flat mid-grey, nothing there is used",
    "mm7_m226_claude": "a young man's head with hair swept back into a long ponytail and a scarf wrapped round the neck",
    "mm7_m154_claude": "a head in a round steel helmet with a top spike and two curved horns, over a mail coif that "
                       "frames the face and falls over the neck",
}

JOBS = [
    # family, sub, set, base, crop box, tier label and look
    ("servant", ".", "xm1094", "mm7_m274_claude", (380, 120, 650, 360),
     "A, Servant of Baa",
     "a middle-aged man with reddish-brown hair and a full long BROWN beard (paint the base's braided beard as his "
     "full beard, same outline), stern brown eyes; the tall RED cloth hood/collar of his body master behind the head "
     "(deep crimson cloth with soft folds); any hair below it brown"),
    ("devotee", ".", "xm1019", "mm6_sor1_codex", (380, 10, 650, 270),
     "A, Devotee of Baa",
     "a BALD dark-skinned man (deep brown skin), calm composed expression, CLEAN-SHAVEN: the base's hair is his bald "
     "scalp and the base's moustache and beard are his bare lip and chin, same outline; dark brown eyes; the tall "
     "stand-up collar TURQUOISE-TEAL silk with a fine pattern and a gold rim, as his body master"),
    ("prophet", ".", "xm1021", "mm7_m174_claude", (400, 170, 620, 360),
     "A, Prophet of Baa",
     "a handsome YOUNG man, clean-shaven, warm light skin, open eyes, calm; CURLY AUBURN hair covering the skull cap "
     "and the back of the head; a GOLD LAUREL wreath across the brow and round the head (leaves as his body master). "
     "The golden face mask becomes his real face (skin, not metal). The sun rays: plain flat mid-grey"),
    ("recruit", ".", "xm1059", "mm7_m226_claude", (380, 10, 650, 250),
     "A, Recruit of Baa",
     "a man with BLOND hair swept back into the ponytail, a short blond beard and stubble, light skin, blue-grey eyes; "
     "the neck wrap BROWN LEATHER (soft worn leather wound round the neck) instead of the base's green scarf"),
    ("recruit", "tier_b", "xm1058", "mm7_m226_claude", (380, 10, 650, 250),
     "B, Footman of Baa",
     "a man with DARK BROWN hair swept back into the ponytail, dark stubble (no full beard), light skin, brown eyes; "
     "the neck wrap BROWN LEATHER instead of the base's green scarf"),
    ("recruit", "tier_c", "xm1060", "mm7_m226_claude", (380, 10, 650, 250),
     "C, Militia of Baa",
     "a man in a riveted STEEL nasal helmet (a rounded cap with a nose guard and riveted bands) painted over the "
     "base's hair inside the hair outline, a short full DARK BEARD, light skin; the ponytail dark brown hair; the neck "
     "wrap BROWN LEATHER instead of the base's green scarf"),
    ("crossbowman", ".", "xm1004", "mm7_m154_claude", (400, 0, 650, 260),
     "A, Crossbowman of Baa",
     "the helmet polished STEEL with its spike and horns; the coif WHITE linen cloth (soft folds) instead of mail; the "
     "face as his body master (short-haired man, the skin tone of the body master's face, brown eyes)"),
    ("crossbowman", "tier_b", "xm1005", "mm7_m154_claude", (400, 0, 650, 260),
     "B, Veteran Crossbowman",
     "the helmet bright STEEL with its spike and horns; the coif fine STEEL MAIL; the face as his body master"),
    ("crossbowman", "tier_c", "xm1006", "mm7_m154_claude", (400, 0, 650, 260),
     "C, Marksman of Baa",
     "the helmet darker blued STEEL with its spike and horns; the coif STEEL MAIL; the face as his body master "
     "(dark-skinned man)"),
]

BRIEF = """# Codex brief: head masters for {proj}, tier {label} (item 17, 2026-12-11)

Scope: image generation only. Write ONLY into `level_generation/creatures/{proj}/references_hd/{hs}/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/{base}/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
`{base}` ({shape}).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place.

## The look (paint authority: this tier's accepted body master and its head crop; Maestro `{set}` for identity)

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

Do NOT: change the outline; add hair, hats, collars or parts outside it; add a body, shoulders or a background.
"""


def main() -> None:
    for base, views in BASE_VIEWS.items():
        d = HB / base
        d.mkdir(parents=True, exist_ok=True)
        for v, (src, mirror) in views.items():
            im = Image.open(C / base / "references_head" / src)
            (ImageOps.mirror(im) if mirror else im).save(d / f"{v}.png")
    for fam, sub, st, base, box, label, look in JOBS:
        proj = f"rob_{fam}_claude"
        hs = "head" if sub == "." else f"head/{sub}"
        h = C / proj / "references_hd" / hs
        (h / "raw").mkdir(parents=True, exist_ok=True)
        body = C / proj / "references_hd" / ("01_front.png" if sub == "." else f"{sub}/01_front.png")
        im = Image.open(body).convert("RGBA").crop(box)
        im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.save(h / "raw/input_front_head.png")
        (h / "BRIEF.md").write_text(BRIEF.format(proj=proj, hs=hs, base=base, shape=BASE_SHAPE[base], set=st,
                                                 label=label, look=look))
        print(h)


main()
