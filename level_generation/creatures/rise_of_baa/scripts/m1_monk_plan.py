"""Lane M1 (2026-12-12): writes the monk tier C head touch-ups into m1_touchups.json: the hood repainted row by row
with the C body master's hood colours (ramp_match: gold-ochre crown shading to crimson, as the body); the gold
piping and the opening (face, blindfold, crimson lining) left as painted."""
import json
from pathlib import Path

P = Path(__file__).with_name("m1_touchups.json")
H = "rob_monk_claude/references_hd/head/tier_c/"
B = "rob_monk_claude/references_hd/tier_c/"
REF_BOX = {"01_front": [300, 0, 730, 330], "02_back": [300, 0, 730, 330], "03_left": [360, 0, 680, 330],
           "04_right": [380, 0, 700, 330]}
# where the gold piping runs (the opening's edge); elsewhere gold-yellow is damask on the crown and is repainted
PIPING = {"01_front": [[400, 400, 860, 1130]], "03_left": [[0, 280, 640, 1254]], "04_right": [[614, 280, 1254, 1254]]}
# the clean-ups all round-2 reviewers listed (orchestrator, 2026-12-12): the nostrils raised 4 px, near-black slivers on
# the inner flap faces and hem refilled with the neighbouring crimson, 1-2 px specks on the crown removed
DARK = {"v": [0, 0.12]}
CROWN = [[150, 100, 1100, 460]]
CLEANUP = {
    "01_front": [{"op": "shift", "fixed": [0, 4], "band": [585, 675, 570, 605], "taper": 15}],
    "02_back": [{"op": "fill_rule", "rule": DARK, "boxes": [[780, 760, 940, 900], [400, 860, 520, 960]]}],
    "03_left": [{"op": "despeckle", "boxes": CROWN, "max_px": 40},
                {"op": "fill_rule", "rule": {"h": [340, 33], "s": [0.45, 1]}, "boxes": [[408, 274, 436, 298], [886, 189, 914, 217]],
                 "grow": 3}],   # two red dots on the crown
    "04_right": [{"op": "fill_rule", "rule": DARK, "boxes": [[200, 840, 430, 1000]]},
                 {"op": "despeckle", "boxes": CROWN, "max_px": 40}],
}
plan = json.loads(P.read_text())
for view, box in REF_BOX.items():
    e = {"op": "ramp_match", "ref": B + view + ".png", "ref_box": box,
         # s >= 0.68: the cloth, not the skin or beard; and any blue-violet cast (the back flap tips)
         "rule": [{"h": [330, 50], "s": [0.68, 1], "v": [0.08, 1]}, {"h": [200, 330], "s": [0.12, 1], "v": [0.08, 1]}],
         "exclude_rule": {"h": [36, 80], "s": [0.3, 1], "v": [0.3, 1]}, "exclude_grow": 4,
         "scale": 3.4, "spread": 0.8,
         # the damask Codex painted goes (reviews heads_20261212: the body hood is plain cloth with a faint swirl);
         # the folds stay and the body front hood's own grain is laid on
         "flatten": 8, "weave": [482, 42, 552, 86], "weave_gain": 1.0}
    if view in PIPING:
        e["exclude_rule_boxes"] = PIPING[view]
        if view != "01_front":
            e["exclude_rule_edge"] = 25   # the side views' piping runs along the front edge of the silhouette
    else:
        del e["exclude_rule"]
    if view == "01_front":
        # the opening (face, blindfold, crimson lining) stays as painted: rows between the piping's outer edges
        e["exclude_between"] = {"h": [36, 80], "s": [0.3, 1], "v": [0.3, 1]}
        e["exclude_between_rows"] = [420, 1128, 30, 450]
    plan[H + view + ".png"] = [e] + CLEANUP.get(view, [])
P.write_text(json.dumps(plan, indent=1))
print("monk C ramp_match and clean-ups planned")
