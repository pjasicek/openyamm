#!/usr/bin/env python3
"""Lane L1, batch 3: write TIER_BRIEF.md for the N families' later tiers (an EDIT of tier A's selected masters:
the same body and outline, the tier's own paint; ORCHESTRATOR.md §4.1 "keep the tier-A body"). Run with
l1_n_tier.sh. Tier designs read from rise_of_baa/work_l1/b3/<family>.png (2026-12-10).

    l1_n_tiers_b3.py [family:sub ...]
"""
import sys
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")

TIERS = {
    ("witch", "tier_b"): ("Witch of Baa (776)", "xm1221", """- Skin: fair, as tier A; purple-violet eye shadow, dark lips.
- Hair: long wavy bright RED-ORANGE hair (same volume and outline as tier A's).
- Bodice: deep PURPLE armour plates with gold-edged swirling ornaments; the shoulder guards PURPLE with a round GREEN
  gem on each; a green gem at the waist clasp.
- Arms: long PURPLE gloves to above the elbow with gold bands at the wrist.
- Skirt: the two long panels deep NAVY-blue satin with faint lighter-blue wave/feather patterns and a thin gold hem
  line; their lining dark navy.
- Legs and boots: PURPLE leggings, purple high boots with small gold accents.
- No gold filigree lines on the body (tier A's), no red anywhere."""),
    ("spider", "tier_b"): ("Wolf Spider (734)", "xm1203", """- The whole spider glossy BLACK-charcoal: legs plain glossy black
  with no cream segments or bands; the cephalothorax dark grey-black with small dark eyes; the abdomen a smooth matte
  dark charcoal-grey, slightly lighter on top, with a small dull RED mark on its underside near the rear.
- No spots, no stripes, no hair."""),
    ("spider", "tier_c"): ("Black Widow Spider (735)", "xm1204", """- Legs glossy BLACK, no cream segments or bands; the
  cephalothorax black.
- The abdomen covered in dense SHAGGY grey-black HAIR (long, slightly frizzy, lighter grey at the tips), painted on
  the same abdomen outline (hair inside the outline only, a slightly ragged edge).
- No spots."""),
    ("fire_elemental", "tier_b"): ("Fire Elemental tier B", "xm1041", """- The skin MOLTEN: dark brown-black rock with WIDE
  glowing ORANGE-YELLOW molten veins and patches covering most of the body (like lava breaking through), brighter on
  the chest, arms and thighs.
- Hair: the same streaming hair outline, YELLOW-orange at the tips, deep orange at the roots.
- The crust cover (if tier A has one) painted as the same molten rock.
- No flames or glow outside the outline."""),
    ("fire_elemental", "tier_c"): ("Fire Elemental tier C", "xm1042", """- The skin smooth glossy DARK BLUE-indigo, like
  polished stone, with thin bright WHITE-VIOLET lightning cracks running over the body and limbs.
- Hair: the same streaming hair outline, deep indigo-violet fading to pale lavender at the tips.
- The crust cover (if tier A has one) painted as the same blue stone with lightning cracks.
- No flames, no glow outside the outline."""),
}

TEXT = """# Tier brief: {name} (`{set}`), `rob_{fam}` {sub}

An EDIT of tier A's selected masters in `references_hd/` (the same body, pose, proportions and outline; one mesh for
all tiers), with this tier's paint read from Maestro's `rise_of_baa/native/{set}/standing_views.png`. Follow
`references_hd/CODEX_BRIEF.md` for everything else (views, canvas, records, do-not list).

{mapping}

Keep every outline pixel of tier A's same-named master; repaint only. No weapon, no effects.
"""


def main() -> None:
    want = sys.argv[1:]
    for (fam, sub), (name, setid, mapping) in TIERS.items():
        if want and f"{fam}:{sub}" not in want:
            continue
        d = C / f"rob_{fam}_claude" / "references_hd" / sub
        (d / "raw").mkdir(parents=True, exist_ok=True)
        (d / "TIER_BRIEF.md").write_text(TEXT.format(name=name, set=setid, fam=fam, sub=sub, mapping=mapping))
        print(d / "TIER_BRIEF.md")


main()
