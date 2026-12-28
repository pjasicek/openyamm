# Final review by three fresh reviewers, then the reduction (user, 2026-12-26)

The user: "for every model which is considered "done", spawn 3 reviewers to re-check it for overall quality (headshot, attack trajectory (weapon), overalll....) and fix findings ... also like e.g. limbs thickness etc. .... then once everything is DONE DONE, REALLY DONE, reduce tris mainly in lod1-lod3."

## When

After the lead has accepted the painted LOD0 (STOP B). "Done" by worker and lead is the entry ticket, not the result.

## Three reviewers per model, new Claude subagents, at the same time

They get the model, the sprite sheets and this page. They do **not** get the lead's or the worker's opinion, and they do not see each other's lists. They change nothing in the model. Each writes `<P>/review/final/reviewer_<n>.md`: numbered findings with severity (high / medium / low), view, clip and frame, picture path, what the sprite or an accepted model shows instead. "Nothing found" needs the pictures that prove it.

1. **Head and body shape.** Headshot at one metre: front, both three-quarters, both profiles, back, from above and below, every look. Is it a person or creature of the right age, sex and mood; eyes, lids, brows, nose, mouth, ears, jaw, neck, hair, beard. Hands and fingers, feet. **Thickness of the limbs:** neck, shoulder, upper arm, forearm, wrist, waist, hip, thigh, knee, calf, ankle, from front and side at equal height, measured in pixels against the sprite and against anatomy; left against right; also bent, in the clips. Limit: more than 10 % off the sprite is a finding, unless the sprite itself is impossible.
2. **Attack and motion.** The path of the weapon frame by frame: tip and hand drawn as a line from the front, the side, above and the victim's eye. Is it one smooth arc (or a steady aim) towards the victim, with wind-up, hit and follow-through; no kink, stop, detour through body or head, no flip of the wrist, no weapon turning in the hand. Hips, feet, weight, recovery. Then every other clip: gaits, Hit, Fidget, Death, corpse, cloth, beard and hair, joints that pinch or balloon.
3. **Overall impression.** Beside accepted models in the viewer and beside the installed one in the game, by day and in a dungeon, at 2, 5, 10 and 20 m, every look. Materials recognisable without colour, paint quality, seams, holes, gaps, clothing edges, metal, colours against the palettes. Would a player take it for the same quality as the best accepted models? What gives it away?

## Fixing

The lead opens the pictures of every finding, merges the three lists, throws out only what is provably wrong (reason written down) and sends the rest to the model's Claude worker. All high and medium findings are fixed, low ones where they cost little. Then **the same three reviewers look again** at the fixed model, for their findings and for anything the fix broke. It is finished when no high or medium finding is left. After three passes the lead shows the user what remains.

## Only then: the reduction

LOD1 to LOD3 are built last, from the finished LOD0, once per model. Far levels made earlier are throw-away previews; no effort goes into them before.
- Limits: `REDUCTION_BATCH4.md` (LOD1 3,400 to 4,000, LOD2 1,350 to 1,600, LOD3 700 to 900, shadows 1,200 / 1,000 / 600 / 350). These are ceilings: go on reducing until the switch is visible at the real distance, then take one step back. LOD0 only where it looks the same.
- Own UVs in real charts and own small textures; `reduction_uv_audit.py`; outline, face, weapon and limb thickness kept; all clips; holes; switches filmed in motion in the game.
- Reviewer 3 looks once more at the levels and the switches.
