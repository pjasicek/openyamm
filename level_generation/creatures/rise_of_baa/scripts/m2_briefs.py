#!/usr/bin/env python3
"""Lane M2 (T2R masters): write references_hd/CODEX_BRIEF.md and references_hd/TIERS.md for the beast families of
m2_families.py (R route: Codex edits of the base's own masters, repaint only, Maestro's design).

    m2_briefs.py [family ...]      (default: all)
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m2_families import FAMILIES  # noqa: E402

REPO = Path("/home/pjasicek/github/OpenYAMM")
C = REPO / "level_generation/creatures"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


TEMPLATE = """# Codex brief: HD repaint masters for the {title} (`rob_{fam}`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_{fam}_claude/references_hd/`{subs}. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/{world}/models/{stem}.glb`, sha256 `{gsha}`. It equals
  `level_generation/creatures/{export}` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/{masters}/` `00_three_quarter.png` … `04_right.png` (sha256 {msha}).
  {masters_note}
- The base masters show: {base_desc}.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas ({canvas}), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
{tier_rows}

{tiers_md}

## Runs

- **RUN 1 (per mastered tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`.
  Stop after it, with the records.
- **RUN 2 (per mastered tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`,
  each an edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 (after at most one uniform scale and offset); pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1: 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**); 2. the
tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view sheet,
left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the empty
area (palette index 0) is background. **Colours, patterns, markings and materials authority** (not shape: his
creature has another pose and sometimes other parts).

RUN 2: 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png` (paint
authority); 6. the tier's `standing_views.png`.

## Deliverables per mastered tier (transparent background, {canvas}, unresized returns)

`00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: the same views as the base
masters of the same names, each facing exactly the way its base master faces. Also `generation_runs.json` in the tier
folder (id, prompt, inputs with sha256, output path, selected flag, reason, alpha IoU against the base, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's reference image so that its
skin, fur, feathers or scales take the colours, patterns and materials of an existing game monster (the supplied
original low-resolution sprites), as a texture reference for that SAME 3D model. Keep every outline of the base
image exactly: same body, same pose, same proportions, same head, wings, legs, claws and tail shapes. Only the
surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark
vignette, no coloured glow, no rim light), semi-realistic game materials with sharp fine detail.

{mappings}

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; {canvas}; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
"""


def write(fam: str) -> None:
    f = FAMILIES[fam]
    ref = C / f"rob_{fam}_claude/references_hd"
    ref.mkdir(parents=True, exist_ok=True)
    gsha = sha(REPO / f"assets_source/worlds/{f['world']}/models/{f['stem']}.glb")
    esha = sha(C / f["export"])
    assert gsha == esha, (fam, gsha, esha)
    mdir = C / f["masters"]
    msha = ", ".join(f"{v[:2]} `{sha(mdir / v)[:8]}`" for v in VIEWS)
    rows = []
    for t, m, s, sub in f["tiers"]:
        where = "ramps on tier A's paint" if sub is None else f"`references_hd/{'' if sub == '.' else sub + '/'}`"
        rows.append(f"| {t} | {m} | `{s}` | {where} |")
    subs = "".join(f" (and its `{sub}/`)" for _, _, _, sub in f["tiers"] if sub not in (None, "."))
    maps = []
    for t, m, s, sub in f["tiers"]:
        if sub is None:
            continue
        maps.append(f"Mapping for tier {t}, {m} (`{s}`), folder `references_hd/{'' if sub == '.' else sub + '/'}`:\n\n"
                    f"{f['mapping'][t]}")
    text = TEMPLATE.format(title=f["title"], fam=fam, subs=subs, world=f["world"], stem=f["stem"], gsha=gsha,
                           export=f["export"], masters=f["masters"], msha=msha, masters_note=f["masters_note"],
                           base_desc=f["base_desc"], canvas=f["canvas"], tier_rows="\n".join(rows),
                           tiers_md=f["tiers_md"], mappings="\n\n".join(maps))
    (ref / "CODEX_BRIEF.md").write_text(text)
    (ref / "TIERS.md").write_text(
        f"# rob_{fam} tiers for the T2R repaint (lane M2, 2026-12-12)\n\n"
        f"Read from each tier's `standing_views.png` stacked over the base masters "
        f"(`rise_of_baa/work_m2/family/{fam}*.png`). Rule (ORCHESTRATOR.md §4.1, CLAUDE_CREATURE_TEXTURES.md): tiers "
        f"that differ only in colour become ramps on tier A's paint; a tier that differs in pattern or markings gets "
        f"its own masters and its own paint on the same mesh.\n\n{f['tiers_md']}\n\n"
        f"Head set: none (beast; no face that needs a 1K head set).\n")
    for _, _, _, sub in f["tiers"]:
        if sub is not None:
            (ref / sub / "raw").mkdir(parents=True, exist_ok=True)
    print(f"rob_{fam}: base {gsha[:8]} = {f['export']}; masters {f['masters']}; "
          f"mastered {[t for t, _, _, s in f['tiers'] if s is not None]}")


for fam in sys.argv[1:] or FAMILIES:
    write(fam)
