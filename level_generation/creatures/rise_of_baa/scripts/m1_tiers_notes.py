"""Lane M1 (2026-12-12): append the review touch-up notes to each family's TIERS.md (once; re-runs skip a file that
already has the section)."""
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
HEAD = ("Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; "
        "Codex drew them low from the body crop). ")
TAIL = ("Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in "
        "`raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by "
        "`m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).")
NOTES = {
    "rob_corrupted_angel_claude/references_hd/TIERS.md": HEAD + "Front 9 px low, now 3 px.",
    "rob_titan_claude/references_hd/TIERS.md": HEAD + "A 6 px and B 16 px low, now 1 px; C 5 px, kept. "
        "C 03_left: the pink smear on the kilt edge recoloured to the kilt blue. " + TAIL,
    "rob_ghoul_claude/references_hd/TIERS.md": HEAD + "A/B/C 13/17/13 px low, now 1 px. "
        "Heads B and C: teeth pale cream (#e4dabb) in front and side views, as their body masters and Maestro. "
        + TAIL,
    "rob_harpy_claude/references_hd/TIERS.md": "Fronts were within 3 px; not registered. "
        "C: the strip skirt is cut back to the base loincloth (front V) and the belt; the thigh tops are repainted "
        "as olive feathers from the base's own feather shading (region from tier B's feather paint), all five "
        "views. C 02_back: the smudged top primary tips repainted from the base shading in the wing's olive. "
        "B 00: the cup spike past the cup edge refilled with skin. " + TAIL,
    "rob_djinn_claude/references_hd/TIERS.md": HEAD + "B 35 px and C 30 px low (the cap and turban had pushed the "
        "faces down): registered, which raises the cap and turban edge; now 2 and 3 px. A (female face on the "
        "bearded base) has no measurable mouth on the base; eyes and nose within 5 px, lips on the base lip line by "
        "eye. A's beard mesh: B1's geometry ruling (side-view smear not repainted). B: the wide forearm cuff dark "
        "bronze in all five views. " + TAIL,
    "rob_storm_elemental_claude/references_hd/TIERS.md": "A 01_front: the face paint moved up 8 px onto the base's "
        "features (now 0 px). " + TAIL,
    "rob_skeleton_claude/references_hd/TIERS.md": HEAD + "A 8 px and C 7 px (high), now 2 and 0 px; B 5 px, kept.",
    "rob_zombie_claude/references_hd/tier_a/TIERS.md": HEAD + "A: the edge match is unreliable (open mouth painted "
        "on closed lips, white eyes over irises), so A's left eye (16 px left) and nose (15 px high) were moved by "
        "hand-measured local moves (`LOCAL` in m1_landmarks.py); now eyes within 2/5 px of the base pupils, "
        "nostrils on the base's, the open mouth centred on the base lip line. B: eyes and nose 0-1 px; the open "
        "mouth's centre 2 px from the lip line.",
}

for rel, text in NOTES.items():
    p = C / rel
    t = p.read_text()
    if "## Review touch-ups (2026-12-12)" in t:
        continue
    p.write_text(t.rstrip("\n") + "\n\n## Review touch-ups (2026-12-12)\n\n" + text + "\n")
    print(p)
