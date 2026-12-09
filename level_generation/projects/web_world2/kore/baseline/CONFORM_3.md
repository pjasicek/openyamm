# Kore baseline: conform to rulings K-15 to K-30 (2026-12-04)

A second panel of five deciders ruled on every open question and converged; the rulings are K-15 to K-30 in
`../DECISIONS.md`, with the votes in `../decisions/CONVERGE_2_VOTES.md`. Read them first. Each lane conforms its own
files, in order: lane W, then lane C, then lane S. Same rules as always (write only in your own lane folder; no git
commands of any kind, no builds, no game runs, no paid services, no scratch files outside your lane folder).

## Lane W

- **K-15.** In `breakables.yml` mark which deck breakables are structures (outdoor destructibles once W-9 is done)
  and which stay rows (hung hives, seed pods, sensor posts). Rewrite W-9 in `ENGINE_WORK.md` to the ruled scope:
  the indoor contract, outdoor trigger volumes freed with an event output, the bake reading the scene's
  destructibles, thin panels casting no baked shadow, done before slice 2 as its own lane.
- **K-16.** The Limb is seen on the main way from the dock to the glass. Adjust the Rind's rooms if it is not.
- **K-19.** Write the fallback into the drop ambushes' spaces and add the small engine allowance (placing a walker
  in the air) to `ENGINE_WORK.md`.
- **K-20.** W-7 in (before slice 3); W-10 is the `dormant` key only; S-10's death point on Lastleaf placed.
- **K-25.** The shared mark: say what the fault tag is (size, where it sits on a wall, a slab, a pane, a hedge
  panel), add it to every breakable in `breakables.yml`, and make the checker refuse an unmarked one.
- **K-26.** Rename the Docking Cradle and the Cradle of the Lamp everywhere in your files, and tell the other
  lanes the new names in your reply.
- **K-27.** Specify slice 0: the two proof maps, room by room, with what each proof must show and its fallback.
- Regenerate, and add a "Rulings K-15 to K-30" section to `CHANGES.md` and `REVIEW.md`.

## Lane C

- **K-15.** Rows: keep rows only for what stays a row; mark the rows that stand in for structures as retiring with
  W-9. Protect the rows that stay from map-wide spells by row data (check what Armageddon's damage is and whether a
  resistance or flag does it), and list them for MAW's completion exclusion.
- **K-19, K-24.** Each drop ambush names its fallback form (the room's hidden group moved under the breaking slab,
  never a summon). Say what each ambush kind, the free three seconds, the flood and breath do in turn-based mode.
- **K-20.** E-1 and E-3 are in: remove their fallbacks from the fights that use them, keep the fallbacks only as
  notes.
- **K-23.** Two wings stands; note that a second pair can be added later as a model change.
- **K-29.** Add MAW's formulas to `tools/derive.py` for both planets and report the gap per stage.
- **K-30.** Every deck trigger of yours goes through one "is a party near" helper; name it and list its callers.
- Use lane W's new names (K-26). Regenerate, and add a "Rulings K-15 to K-30" section to `CHANGES.md` and
  `REVIEW.md`.

## Lane S

- **K-20.** S-4 in (a title and a picture on the choice box: say what each of Kore's boxes shows); S-8 in, with the
  four herbs capped at the best existing reagent's power and a MAW row each; S-10 in; S-12 out: only ripe Cradles
  are pinned (rewrite the pin rules and any text or mock-up state that shows a pin for a planted Cradle).
- **K-22.** The way home on Hesper too: what moves into the shared library, the words on both planets, and the
  refusal where the ruleset refuses Town Portal.
- **K-25, K-26.** Reword the Lantern's breaking rule to the fault tag, and every line that says Docking Cradle or
  Cradle of the Lamp to lane W's new names.
- **K-27, K-28.** The build order with slice 0 and the W-9 lane; a short budget request for the user with Hesper's
  actual spend beside an estimate for Kore by lane.
- Add a "Rulings K-15 to K-30" section to `CHANGES.md`, `ENGINE_WORK.md` and `REVIEW.md`, ending with anything that
  still disagrees across the lanes. Rebuild the mock-up if a text or state shown in it changed.

Reply with at most 200 words: what you changed, and what the next lane must know.
