# Claude touch-up of Astra-built creatures (from 2026-12-26)

For every lead whose characters were built by Astra (Codex). The user, 26 December: Astra's batch is "1 or 2 tiers worse than claude's"; "let claude workers fix up anything and everything"; the fixes are written down "so its actionable"; "once codex finishes, claude to review all the work (including animations, mainly attack ones are problematic), texturing, modeling - and fix up everything it finds".
First use: lead F's five, rules [BATCH7_NOTES.md](BATCH7_NOTES.md) (paint route, limits, fix log format). This page is the general order of work.

## Order

1. **Codex finishes its running round first.** Do not stop or restart it. Start no new Astra round after that; what is still open goes on the Claude worker's list.
2. **Freeze the state:** copy `<P>/ready/` (or the last export) to `<P>/work/before_claude/`. Withdraw the lead's acceptances: they protect nothing.
3. **The lead looks before writing the task:** `opus_wave/compare_viewer.sh <model>` (about 10 s, needs `<P>/ready/<model>.glb` and the model in the viewer data) puts the candidate beside accepted Claude models: body, back, head, hand, side. Then sprite beside model from the side at equal height: neck, chest, belly, back, belt, hems. Then `claude_shared/texture_quality.py`, and a count of the painted pictures.
4. **Task per model** in `lead_messages/<model>.md`, section "Claude round": numbered faults, seen by the lead, with the place; what is good and stays unless the worker shows something better.
5. **One Claude subagent per character**, general-purpose, resumed for every round. He reviews everything himself first (modelling, texturing, animation), adds what the lead missed, then fixes. He may change mesh, UVs, paint, materials, weights and clips.
6. **Stops:** A (new shape in grey and changed clips, before UVs and paint) if either changes visibly; B (painted, far levels, game pictures, comparison, gates). The lead opens every picture and films every clip.
7. **Fix log** `<P>/CLAUDE_FIXES.md`, required, format in BATCH7_NOTES.md: fault, cause, fix with script and parameters, proof, rule, earlier check. The leads collect them in `ASTRA_FIXES.md`, one section per lead.
8. Nothing is installed or committed until the user says so.

## Modelling: what to look for

Neck swallowed by hump or collar; chest or belly like a shelf; parts poking out behind others; open cut edges between skin and garment; belts, plates and wraps that float; skirts and robes cut off straight or ending in spikes; hair as a slab or painted cap; faces without bone, lids, lips and brows; paper-thin cloth edges.

## Texturing: what to look for

- Paint sources: 3 to 8 sheets with several views were the main measured difference against Claude's 28 to 54 single-view pictures. Repaint with the full set (BATCH7_NOTES.md, "Paint").
- The same speckle on every material, cloudy skin, wax, detail lost in the grade, computed noise or strands instead of paint.
- Body atlas at least 68 %, head at least 65 %, fragments at most 3 %, stretch p90 at most 1.5; hidden linings small; far levels in textures of their own.

## Animation: attacks first

Passing gates is no proof: the user rejected attacks that every gate had passed. For each attack the worker

1. films the final GLB in the viewer: front, both three-quarters, both sides, and **from the victim's eye height straight ahead**, normal speed and one fifth; looks at every frame of the blow, not at a strip of eight;
2. compares it with `mm8_m456_opus/review/attack2/` (the approved example) and `mm8_m432_opus`, and with the sprite's attack frames;
3. answers in writing: does it read as a blow at the player within half a second? Is there a wind-up with the weapon back behind shoulder or head? Do the feet carry the weight, does the hip start it? Does the blade run on after the hit? Does the body recover without a jump or a slide?
4. measures: `attack_review/energy.py` (hips, chest, arm, tip peak one after the other, tip on the hit frame or one before), `attack_review/trace.py` adapted (weapon on the line to the victim well before the hit), `arm_in_body.py`, hand and forearm at least 8 cm from the head, knees over planted feet, hand and weapon mesh on every frame, `motion_trace/`;
5. **takes a new donor when the answer is weak** instead of adding keys to a bad clip: at least three candidates on the own body (MM9 or Legends of Might and Magic, local RPG set, Mixamo; `anim_library/donors/DONORS.md`), filmed side by side, donor and reason written down;
6. writes any change of length or hit moment into the report: rows, `sprite_attack_timing.yml` and tests may depend on it, and the user decides.

Then the same look at Hit, Death and corpse, Standing, Fidget and every gait: jumps between frames, sliding feet, stiff trunk, arms through the body, a sitting instead of a falling death, hovering corpse, cloth jitter.

Clip work comes before UVs and paint only where it needs new weights or mesh; else both can go on side by side.

## Machine

Your batch's heavy-job wrapper; at most three heavy workers per lead. Two leads share server, `heavy3.sh` and `codex_slot.sh`. Disk 98 % full: one reused film folder per project.
