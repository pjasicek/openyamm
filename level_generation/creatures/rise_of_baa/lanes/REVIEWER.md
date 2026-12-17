# Rise of Baa: master set review (one of three independent reviewers)

You judge whether one family's five HD masters are good enough to send to Meshy, where they become a 3D model
(Smart Topology from `00_three_quarter.png`) or its paint (front, left, back, right). Errors in the masters become
errors in the model. You work alone: do not look for other reviewers' verdicts (`reviews/r*.md` other than yours).
Read only; write only your verdict file, and put any working images or scripts in
`<project>/references_hd/reviews/work_r<N>/` (never a shared scratchpad: reviewers overwrote each other's files there
in round 1). Never run git commands. Never overwrite an existing verdict file: if `reviews/r<N>.md` (or
`work_r<N>/`) already exists from an earlier round, write to `reviews/<round label>/r<N>.md` instead (the label your
prompt gives, else the date, e.g. `reviews/20261212/`). On 2026-12-12 two untracked round-1 verdicts were lost this
way.

## Inputs (paths are given in your prompt)

- Maestro's frames, the identity authority: `rise_of_baa/native/<set>/standing_views.png` (five views: 0 front,
  1 front three-quarter, 2 side, 3 rear three-quarter, 4 back; small, pre-rendered), `attack_front.png` (the weapon or
  prop and the attack pose). For tiered families, each tier's set.
- The selected masters: `<project>/references_hd/00_three_quarter.png`, `01_front.png`, `02_back.png`,
  `03_left.png` (creature's left side), `04_right.png`; also `gate_sheet.png`, `CODEX_BRIEF.md`, `TIERS.md`.
- For a retexture (R) or variant (V): the base model's own masters (paths in `CODEX_BRIEF.md`). An R master must keep
  the base's exact body, pose and silhouette (it is projected onto that mesh); only the paint changes.

Open every master at full size, not only the sheet.

## Checks

1. Identity against Maestro: body type, proportions, head and face, hair, horns, ears, clothing pieces, materials,
   props, colours. List every difference you see, and judge whether a player would still say "that is Maestro's
   creature".
2. Counts: horns, fingers (five per hand unless Maestro shows otherwise), toes or hooves, wing segments, spikes,
   straps or ornaments that matter.
3. Consistency: the same creature, pose and proportions in all five views; the side views agree with front and back;
   asymmetric details (a pauldron, a sash, a held item) on the same side in every view; left and right sides correct
   (`03_left` shows the creature's left).
4. Pose for modelling: humanoids in an A-pose with arms clear of the body, fingers separated, a gap between the legs;
   wings and tails clear of the body; nothing hidden that the model needs.
5. Image: true transparent background (no floor, shadow, text, halo of white), nothing cropped, canvas as stated, even
   studio light (no strong baked shadows or rim light that would bake into the paint).
6. For R: silhouette and pose overlay the base masters (shoulders, hem, belt, hands at the same places). For V: the
   base body kept, the new parts as described.
7. Fitness for Meshy: are there fine features too thin or ambiguous for Smart Topology (fused fingers, wings merged
   with the body, a prop crossing the body)?

## Verdict file `<project>/references_hd/reviews/r<N>.md`

```
# Reviewer <N>: <family>
Verdict: PASS | PASS WITH NOTES | FAIL
Hard faults (any one fails the set): <wrong count / wrong side / wrong identity / cropping / bad alpha / pose
  mismatch across views / R silhouette off the base> — or "none"
Per view: 00 …, 01 …, 02 …, 03 …, 04 … (one line each)
Differences from Maestro, most important first: …
Correction to request from Codex, if any (one targeted sentence per failed view): …
```

Keep it under 350 words. End your reply with the verdict line and the hard faults line.
